from typing import TypedDict, Optional, List
from dataclasses import dataclass, field


@dataclass
class Speaker:
    """Represents a speaker identified during diarization."""
    id: str           # "SPEAKER_00", "SPEAKER_01" etc.
    name: str         # Resolved name or fallback label
    segments: List[dict] = field(default_factory=list)


class MeetScribeState(TypedDict, total=False):
    """LangGraph state schema for the MeetScribe pipeline."""
    # Inputs
    meet_url: str
    session_id: str
    user_id: str

    # Bot state
    bot_status: str           # "idle" | "joining" | "recording" | "processing" | "done" | "error"
    error_message: Optional[str]

    # Artifacts
    audio_file_path: Optional[str]
    raw_transcript_path: Optional[str]

    # Processed
    transcript_segments: List[dict]   # [{start, end, speaker, text}]
    speakers: List[dict]
    speaker_names: dict               # {"SPEAKER_00": "Alice", ...}

    # Summary
    summary: Optional[dict]           # structured output from Gemini
    gcs_audio_url: Optional[str]
    gcs_transcript_url: Optional[str]
    firestore_doc_id: Optional[str]

    # Internal (non-serializable, used during runtime)
    _browser_context: Optional[object]
    _page: Optional[object]
    _ffmpeg_proc: Optional[object]
