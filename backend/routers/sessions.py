"""Sessions API router — list and retrieve past meeting sessions."""
import logging
from fastapi import APIRouter, HTTPException

from services.auth import verify_firebase_token
from services.firestore import get_user_sessions, get_session

logger = logging.getLogger(__name__)
router = APIRouter(tags=["sessions"])


@router.get("/")
async def list_sessions(authorization: str = ""):
    """List all sessions for the authenticated user."""
    user = await verify_firebase_token(authorization)
    sessions = await get_user_sessions(user["uid"])

    # Serialize datetime objects for JSON response
    for s in sessions:
        if "created_at" in s and hasattr(s["created_at"], "isoformat"):
            s["created_at"] = s["created_at"].isoformat()

    return {"sessions": sessions}


@router.get("/{session_id}")
async def get_session_detail(session_id: str, authorization: str = ""):
    """Get full details of a specific session."""
    user = await verify_firebase_token(authorization)
    session = await get_session(session_id)

    if not session:
        raise HTTPException(404, "Session not found")

    if session.get("user_id") != user["uid"]:
        raise HTTPException(403, "Access denied")

    # Serialize datetime
    if "created_at" in session and hasattr(session["created_at"], "isoformat"):
        session["created_at"] = session["created_at"].isoformat()

    return session
