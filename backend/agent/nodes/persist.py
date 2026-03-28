"""Persist and notify nodes — save to Firestore and signal completion."""
import logging
from services.firestore import save_session
from services.storage import upload_transcript

logger = logging.getLogger(__name__)


async def save_to_firestore(state: dict) -> dict:
    """Save the session data (summary, transcript URL, audio URL) to Firestore."""
    try:
        session_id = state["session_id"]
        user_id = state["user_id"]
        summary = state.get("summary", {})
        transcript_segments = state.get("transcript_segments", [])

        # Upload transcript JSON to GCS
        gcs_transcript_url = ""
        if transcript_segments:
            gcs_transcript_url = await upload_transcript(transcript_segments, session_id)
            logger.info(f"Transcript uploaded: {gcs_transcript_url}")

        gcs_audio_url = state.get("gcs_audio_url", "")

        # Save session to Firestore
        doc_id = await save_session(
            session_id=session_id,
            user_id=user_id,
            summary=summary,
            transcript_url=gcs_transcript_url,
            audio_url=gcs_audio_url,
        )

        logger.info(f"Session saved to Firestore: {doc_id}")
        return {
            **state,
            "firestore_doc_id": doc_id,
            "gcs_transcript_url": gcs_transcript_url,
        }

    except Exception as e:
        logger.exception("Firestore save error")
        return {**state, "error_message": f"Save error: {str(e)}", "bot_status": "error"}


async def notify_complete(state: dict) -> dict:
    """Mark the session as done. SSE stream picks this up from the shared status dict."""
    logger.info(f"Pipeline complete for session {state['session_id']}")
    return {**state, "bot_status": "done"}
