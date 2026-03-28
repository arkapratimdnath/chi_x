"""Whisper STT node — transcribes audio to text segments with timestamps."""
import logging
import os

logger = logging.getLogger(__name__)

# Lazy-load model to avoid startup cost
_model = None
WHISPER_MODEL_SIZE = os.environ.get("WHISPER_MODEL_SIZE", "base")


def _get_model():
    global _model
    if _model is None:
        import whisper
        logger.info(f"Loading Whisper model: {WHISPER_MODEL_SIZE}")
        _model = whisper.load_model(WHISPER_MODEL_SIZE)
        logger.info("Whisper model loaded")
    return _model


async def transcribe(state: dict) -> dict:
    """Run Whisper STT on the captured audio file."""
    try:
        audio_path = state.get("audio_file_path")
        if not audio_path:
            return {**state, "error_message": "No audio file path for transcription", "bot_status": "error"}

        if not os.path.exists(audio_path):
            return {**state, "error_message": f"Audio file not found: {audio_path}", "bot_status": "error"}

        model = _get_model()

        logger.info(f"Transcribing: {audio_path}")
        result = model.transcribe(
            audio_path,
            language="en",
            word_timestamps=True,
            verbose=False,
        )

        # Build segment list with timestamps
        segments = [
            {
                "start": round(seg["start"], 2),
                "end": round(seg["end"], 2),
                "text": seg["text"].strip(),
                "speaker": "UNKNOWN",  # Filled in by diarize node
            }
            for seg in result.get("segments", [])
            if seg["text"].strip()  # Skip empty segments
        ]

        logger.info(f"Transcription complete — {len(segments)} segments")
        return {**state, "transcript_segments": segments}

    except Exception as e:
        logger.exception("Transcription error")
        return {**state, "error_message": f"Transcription error: {str(e)}", "bot_status": "error"}
