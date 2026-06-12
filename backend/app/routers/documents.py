import logging
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os
import uuid

from app.config import get_settings
from app.models.document import Document
from app.services.document_parser import DocumentParser
from app.services.chunker import TextChunker
from app.services.embedding import embed_batch_sync
from app.services.vector_store import VectorStore

logger = logging.getLogger(__name__)

router = APIRouter()
settings = get_settings()

engine = create_engine(settings.DATABASE_URL)
Session = sessionmaker(bind=engine)


def ensure_upload_dir() -> None:
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)


def process_document(doc_id: uuid.UUID, file_path: str):
    session = Session()
    try:
        parser = DocumentParser()
        parse_result = parser.parse(file_path)

        doc = session.query(Document).filter(Document.id == doc_id).first()
        if doc:
            doc.content_preview = parse_result["content"][:500]
            doc.metadata_json = {
                "type": parse_result["type"],
                "word_count": parse_result["word_count"],
                "page_count": parse_result.get("page_count", 1)
            }
            session.commit()

        chunker = TextChunker(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP
        )
        chunks = chunker.split_text(parse_result["content"])

        texts = [chunk["content"] for chunk in chunks]
        embeddings = embed_batch_sync(texts)

        vector_store = VectorStore()
        vector_store.store_chunks(doc_id, chunks, embeddings)

        doc = session.query(Document).filter(Document.id == doc_id).first()
        if doc:
            doc.status = "ready"
            session.commit()

    except Exception as e:
        logger.error(f"Document processing error for {doc_id}: {e}", exc_info=True)
        doc = session.query(Document).filter(Document.id == doc_id).first()
        if doc:
            doc.status = "error"
            doc.metadata_json = {"error": str(e)}
            session.commit()
    finally:
        session.close()


@router.post("/documents/upload")
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...)
):
    content = await file.read()
    file_size = len(content)

    if file_size > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(status_code=413, detail="Dosya cok buyuk (max 50MB)")

    doc_id = uuid.uuid4()
    file_ext = os.path.splitext(file.filename)[1]
    unique_filename = f"{doc_id}{file_ext}"
    ensure_upload_dir()
    file_path = os.path.join(settings.UPLOAD_DIR, unique_filename)

    with open(file_path, "wb") as f:
        f.write(content)

    session = Session()
    try:
        doc = Document(
            id=doc_id,
            filename=unique_filename,
            original_name=file.filename,
            file_size=file_size,
            mime_type=file.content_type or "application/octet-stream",
            status="processing"
        )
        session.add(doc)
        session.commit()

        background_tasks.add_task(process_document, doc_id, file_path)

        return {
            "id": str(doc_id),
            "filename": file.filename,
            "status": "processing",
            "message": "Dokuman isleniyor, lutfen bekleyin."
        }
    finally:
        session.close()


@router.get("/documents")
async def list_documents():
    session = Session()
    try:
        docs = session.query(Document).order_by(Document.created_at.desc()).all()

        vector_store = VectorStore()
        items = []
        for doc in docs:
            chunk_count = vector_store.get_chunk_count(doc.id)
            items.append({
                "id": str(doc.id),
                "filename": doc.filename,
                "original_name": doc.original_name,
                "file_size": doc.file_size,
                "mime_type": doc.mime_type,
                "status": doc.status,
                "created_at": doc.created_at.isoformat() if doc.created_at else None,
                "chunk_count": chunk_count
            })

        return {"items": items, "total": len(items)}
    finally:
        session.close()


@router.delete("/documents/{doc_id}")
async def delete_document(doc_id: str):
    session = Session()
    try:
        doc = session.query(Document).filter(Document.id == uuid.UUID(doc_id)).first()
        if not doc:
            raise HTTPException(status_code=404, detail="Dokuman bulunamadi")

        file_path = os.path.join(settings.UPLOAD_DIR, doc.filename)
        if os.path.exists(file_path):
            os.remove(file_path)

        vector_store = VectorStore()
        vector_store.delete_document_chunks(uuid.UUID(doc_id))

        session.delete(doc)
        session.commit()

        return {"message": "Dokuman silindi"}
    finally:
        session.close()
