"""Speaker diarization node — pyannote.audio 3.x pipeline."""
import logging
import os

logger = logging.getLogger(__name__)

# Lazy-load pipeline
_pipeline = None


def _get_pipeline():
    global _pipeline
    if _pipeline is None:
        import torch
        from pyannote.audio import Pipeline

        hf_token = os.environ.get("HUGGINGFACE_TOKEN", "")
        if not hf_token:
            raise RuntimeError("HUGGINGFACE_TOKEN environment variable is required for diarization")

        logger.info("Loading pyannote speaker diarization pipeline")
        _pipeline = Pipeline.from_pretrained(
            "pyannote/speaker-diarization-3.1",
            use_auth_token=hf_token,
        )

        if torch.cuda.is_available():
            _pipeline = _pipeline.to(torch.device("cuda"))
            logger.info("Diarization pipeline moved to CUDA")
        else:
            logger.info("Diarization pipeline running on CPU")

    return _pipeline


async def diarize(state: dict) -> dict:
    """Run speaker diarization on the audio and assign speaker labels to transcript segments."""
    try:
        audio_path = state.get("audio_file_path")
        if not audio_path:
            return {**state, "error_message": "No audio file for diarization", "bot_status": "error"}

        pipeline = _get_pipeline()

        logger.info(f"Running diarization on: {audio_path}")
        diarization = pipeline(audio_path)

        # Build speaker turn list
        speaker_turns = [
            {
                "start": turn.start,
                "end": turn.end,
                "speaker": speaker,
            }
            for turn, _, speaker in diarization.itertracks(yield_label=True)
        ]

        logger.info(f"Diarization complete — {len(speaker_turns)} speaker turns")

        # Assign speakers to transcript segments via midpoint overlap
        segments = state.get("transcript_segments", [])
        for seg in segments:
            seg_mid = (seg["start"] + seg["end"]) / 2.0
            best_match = None
            best_score = float("inf")

            for turn in speaker_turns:
                if turn["start"] <= seg_mid <= turn["end"]:
                    # Direct overlap — best possible match
                    best_match = turn
                    break
                else:
                    # Fallback: nearest turn by midpoint distance
                    dist = min(abs(turn["start"] - seg_mid), abs(turn["end"] - seg_mid))
                    if dist < best_score:
                        best_score = dist
                        best_match = turn

            if best_match:
                seg["speaker"] = best_match["speaker"]

        # Build unique speakers list
        unique_speakers = list({s["speaker"] for s in segments if s["speaker"] != "UNKNOWN"})
        speakers = [{"id": s, "name": s} for s in sorted(unique_speakers)]

        logger.info(f"Identified {len(speakers)} unique speakers")
        return {
            **state,
            "transcript_segments": segments,
            "speakers": speakers,
        }

    except Exception as e:
        logger.exception("Diarization error")
        return {**state, "error_message": f"Diarization error: {str(e)}", "bot_status": "error"}
