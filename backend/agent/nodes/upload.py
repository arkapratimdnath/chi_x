"""Upload raw audio to GCP Cloud Storage."""
import logging
from services.storage import upload_audio, upload_transcript

logger = logging.getLogger(__name__)


async def upload_raw_audio(state: dict) -> dict:
    """Upload the recorded audio file to GCS."""
    try:
        audio_path = state.get("audio_file_path")
        session_id = state["session_id"]

        if not audio_path:
            return {**state, "error_message": "No audio file to upload", "bot_status": "error"}

        gcs_url = await upload_audio(audio_path, session_id)
        logger.info(f"Audio uploaded to GCS: {gcs_url}")

        return {**state, "gcs_audio_url": gcs_url}

    except Exception as e:
        logger.exception("Upload error")
        return {**state, "error_message": f"Upload error: {str(e)}", "bot_status": "error"}
