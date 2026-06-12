import json
import logging
from fastapi import APIRouter, HTTPException
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from typing import List, Optional
import uuid

from app.config import get_settings
from app.models.document import ChatSession, ChatMessage
from app.services.rag_pipeline import RAGPipelineSync
from app.services.llm_client import generate_title_sync

logger = logging.getLogger(__name__)

router = APIRouter()
settings = get_settings()

engine = create_engine(settings.DATABASE_URL)
Session = sessionmaker(bind=engine)


@router.post("/chat")
async def chat(request: dict):
    session = Session()
    try:
        chat_session = None
        session_id = request.get("session_id")
        if session_id:
            chat_session = session.query(ChatSession).filter(
                ChatSession.id == uuid.UUID(session_id)
            ).first()

        if not chat_session:
            doc_ids = request.get("document_ids", [])
            chat_session = ChatSession(
                id=uuid.uuid4(),
                title=None,
                document_ids=[str(d) for d in doc_ids] if doc_ids else []
            )
            session.add(chat_session)
            session.commit()

        if request.get("document_ids") is not None:
            chat_session.document_ids = [str(d) for d in request.get("document_ids", [])]

        history_messages = session.query(ChatMessage).filter(
            ChatMessage.session_id == chat_session.id
        ).order_by(ChatMessage.created_at).all()

        history = [{"role": msg.role, "content": msg.content}
                   for msg in history_messages[-10:]]

        doc_ids = request.get("document_ids")
        if doc_ids:
            doc_ids = [uuid.UUID(d) for d in doc_ids]
        else:
            doc_ids = [uuid.UUID(d) for d in chat_session.document_ids]

        rag = RAGPipelineSync()
        result = rag.query(
            question=request["message"],
            document_ids=doc_ids,
            history=history
        )

        user_msg = ChatMessage(
            id=uuid.uuid4(),
            session_id=chat_session.id,
            role="user",
            content=request["message"]
        )
        session.add(user_msg)

        assistant_msg = ChatMessage(
            id=uuid.uuid4(),
            session_id=chat_session.id,
            role="assistant",
            content=result["message"],
            sources=result["sources"]
        )
        session.add(assistant_msg)

        if not chat_session.title:
            title = generate_title_sync(request["message"])
            chat_session.title = title

        session.commit()

        return {
            "message": result["message"],
            "session_id": str(chat_session.id),
            "sources": result["sources"],
            "processing_time": result["processing_time"]
        }

    except Exception as e:
        logger.error(f"Chat error: {e}", exc_info=True)
        session.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        session.close()


@router.get("/chat/sessions")
async def list_sessions():
    session = Session()
    try:
        sessions = session.query(ChatSession).order_by(ChatSession.updated_at.desc()).all()

        result = []
        for s in sessions:
            msg_count = session.query(ChatMessage).filter(
                ChatMessage.session_id == s.id
            ).count()

            result.append({
                "id": str(s.id),
                "title": s.title,
                "document_ids": s.document_ids,
                "created_at": s.created_at.isoformat() if s.created_at else None,
                "updated_at": s.updated_at.isoformat() if s.updated_at else None,
                "message_count": msg_count
            })

        return result
    finally:
        session.close()


@router.get("/chat/sessions/{session_id}/messages")
async def get_session_messages(session_id: str):
    session = Session()
    try:
        messages = session.query(ChatMessage).filter(
            ChatMessage.session_id == uuid.UUID(session_id)
        ).order_by(ChatMessage.created_at).all()

        return [
            {
                "id": str(m.id),
                "role": m.role,
                "content": m.content,
                "sources": m.sources if m.sources else [],
                "created_at": m.created_at.isoformat() if m.created_at else None
            }
            for m in messages
        ]
    finally:
        session.close()