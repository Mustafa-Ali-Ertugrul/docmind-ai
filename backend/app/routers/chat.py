from fastapi import APIRouter, HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from typing import List, Optional
import uuid

from app.config import get_settings
from app.models.document import ChatSession, ChatMessage
from app.services.rag_pipeline import RAGPipeline
from app.services.llm_client import LLMClient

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
                ChatSession.id == session_id
            ).first()
        
        if not chat_session:
            chat_session = ChatSession(
                id=uuid.uuid4(),
                title=None,
                document_ids=[str(d) for d in request.get("document_ids", [])]
            )
            session.add(chat_session)
            session.commit()
        
        history_messages = session.query(ChatMessage).filter(
            ChatMessage.session_id == chat_session.id
        ).order_by(ChatMessage.created_at).all()
        
        history = [{"role": msg.role, "content": msg.content}
            for msg in history_messages[-10:]]
        
        rag = RAGPipeline()
        doc_ids = request.get("document_ids")
        if doc_ids:
            doc_ids = [uuid.UUID(d) for d in doc_ids]
        else:
            doc_ids = [uuid.UUID(d) for d in chat_session.document_ids]
        
        result = await rag.query(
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
            llm = LLMClient()
            title = await llm.generate_title(request["message"])
            chat_session.title = title
        
        session.commit()
        
        return {
            "message": result["message"],
            "session_id": chat_session.id,
            "sources": result["sources"],
            "processing_time": result["processing_time"]
        }
        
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
                "id": s.id,
                "title": s.title,
                "document_ids": [uuid.UUID(d) for d in s.document_ids],
                "created_at": s.created_at,
                "updated_at": s.updated_at,
                "message_count": msg_count
            })
        
        return result
    finally:
        session.close()