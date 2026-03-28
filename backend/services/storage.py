"""GCP Cloud Storage service — upload audio and transcript files."""
import json
import logging
import os

logger = logging.getLogger(__name__)

BUCKET_NAME = os.environ.get("GCS_BUCKET_NAME", "meetscribe-storage")

_client = None


def _get_client():
    global _client
    if _client is None:
        from google.cloud import storage
        _client = storage.Client()
    return _client


async def upload_audio(local_path: str, session_id: str) -> str:
    """Upload an audio file to GCS and return the public URL."""
    try:
        client = _get_client()
        bucket = client.bucket(BUCKET_NAME)
        blob = bucket.blob(f"audio/{session_id}.wav")
        blob.upload_from_filename(local_path)
        blob.make_public()
        url = blob.public_url
        logger.info(f"Audio uploaded: {url}")
        return url
    except Exception as e:
        logger.exception("Audio upload failed")
        raise


async def upload_transcript(transcript: list, session_id: str) -> str:
    """Upload transcript JSON to GCS and return the public URL."""
    try:
        client = _get_client()
        bucket = client.bucket(BUCKET_NAME)
        blob = bucket.blob(f"transcripts/{session_id}.json")
        blob.upload_from_string(
            json.dumps(transcript, indent=2),
            content_type="application/json",
        )
        blob.make_public()
        url = blob.public_url
        logger.info(f"Transcript uploaded: {url}")
        return url
    except Exception as e:
        logger.exception("Transcript upload failed")
        raise
