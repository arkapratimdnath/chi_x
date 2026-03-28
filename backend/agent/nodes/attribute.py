"""Speaker attribution node — heuristic name mapping from introductions."""
import re
import logging

logger = logging.getLogger(__name__)

# Patterns to detect self-introductions
INTRO_PATTERNS = [
    r"(?:hi|hey|hello)?\s*(?:i'm|i am|this is|my name is)\s+([A-Z][a-z]+)",
    r"^([A-Z][a-z]+)\s+(?:here|speaking)",
    r"(?:it's|its)\s+([A-Z][a-z]+)\s+(?:here|speaking)",
]


async def attribute_speakers(state: dict) -> dict:
    """
    Heuristic speaker attribution: uses intro phrases like 'Hi I'm Alice'
    or 'This is Rahul' to map diarization labels to real names.
    Falls back to SPEAKER_00, SPEAKER_01 labels.
    """
    try:
        segments = state.get("transcript_segments", [])
        speaker_names = {}

        # Only scan the first 40 segments for introductions
        scan_limit = min(40, len(segments))
        for seg in segments[:scan_limit]:
            speaker_id = seg.get("speaker", "UNKNOWN")
            if speaker_id == "UNKNOWN" or speaker_id in speaker_names:
                continue

            for pattern in INTRO_PATTERNS:
                match = re.search(pattern, seg["text"], re.IGNORECASE)
                if match:
                    name = match.group(1).capitalize()
                    # Validate it's a reasonable name (not a common word)
                    if len(name) >= 2 and name.lower() not in {"the", "this", "that", "and", "but", "its"}:
                        speaker_names[speaker_id] = name
                        logger.info(f"Attributed {speaker_id} → {name}")
                        break

        # Apply friendly names to all segments
        for seg in segments:
            speaker_id = seg.get("speaker", "UNKNOWN")
            seg["speaker_name"] = speaker_names.get(speaker_id, speaker_id)

        logger.info(f"Speaker attribution: {len(speaker_names)} names resolved out of {len(set(s.get('speaker') for s in segments))} speakers")

        return {
            **state,
            "speaker_names": speaker_names,
            "transcript_segments": segments,
        }

    except Exception as e:
        logger.exception("Speaker attribution error")
        return {**state, "error_message": f"Attribution error: {str(e)}", "bot_status": "error"}
