"""Firestore service — CRUD operations for sessions and users."""
import datetime
import logging
import os

logger = logging.getLogger(__name__)

_db = None


def _get_db():
    global _db
    if _db is None:
        from google.cloud import firestore
        _db = firestore.Client()
    return _db


async def save_session(
    session_id: str,
    user_id: str,
    summary: dict,
    transcript_url: str,
    audio_url: str,
) -> str:
    """Save a completed session to Firestore."""
    db = _get_db()
    doc_ref = db.collection("sessions").document(session_id)
    doc_ref.set({
        "user_id": user_id,
        "created_at": datetime.datetime.utcnow(),
        "summary": summary,
        "transcript_url": transcript_url,
        "audio_url": audio_url,
        "status": "complete",
    })
    logger.info(f"Session {session_id} saved to Firestore")
    return session_id


async def get_session(session_id: str) -> dict:
    """Get a single session by ID."""
    db = _get_db()
    doc = db.collection("sessions").document(session_id).get()
    if doc.exists:
        return {"id": doc.id, **doc.to_dict()}
    return None


async def get_user_sessions(user_id: str) -> list:
    """Get all sessions for a user, ordered by creation date descending."""
    db = _get_db()
    from google.cloud import firestore
    docs = (
        db.collection("sessions")
        .where("user_id", "==", user_id)
        .order_by("created_at", direction=firestore.Query.DESCENDING)
        .limit(50)
        .stream()
    )
    return [{"id": doc.id, **doc.to_dict()} for doc in docs]
