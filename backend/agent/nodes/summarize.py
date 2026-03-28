"""Gemini 1.5 Pro summarization node — produces structured JSON meeting summary."""
import json
import logging
import os

logger = logging.getLogger(__name__)

SUMMARY_PROMPT = """
You are an expert meeting analyst. Given the following meeting transcript with speaker labels,
produce a structured JSON summary. Respond ONLY with valid JSON — no markdown, no preamble, no code fences.

Transcript:
{transcript}

Required JSON structure:
{{
  "title": "Short meeting title (inferred from content)",
  "duration_minutes": 0,
  "participants": ["Name1", "Name2"],
  "tldr": "2-3 sentence executive summary",
  "key_decisions": [
    {{"decision": "...", "made_by": "Name", "context": "..."}}
  ],
  "action_items": [
    {{"task": "...", "owner": "Name or 'Unassigned'", "due": "date if mentioned or null"}}
  ],
  "open_questions": ["question1", "question2"],
  "topics_discussed": ["topic1", "topic2"],
  "sentiment": "positive | neutral | tense | mixed",
  "next_steps": "Brief paragraph on what happens next"
}}
"""

# Max characters for transcript text sent to Gemini
MAX_TRANSCRIPT_CHARS = 100_000


async def summarize(state: dict) -> dict:
    """Generate a structured meeting summary using Gemini 1.5 Pro."""
    try:
        import google.generativeai as genai

        api_key = os.environ.get("GEMINI_API_KEY", "")
        if not api_key:
            return {**state, "error_message": "GEMINI_API_KEY not configured", "bot_status": "error"}

        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-pro")

        segments = state.get("transcript_segments", [])
        if not segments:
            return {**state, "error_message": "No transcript segments to summarize", "bot_status": "error"}

        # Build readable transcript
        transcript_lines = []
        for seg in segments:
            name = seg.get("speaker_name", seg.get("speaker", "UNKNOWN"))
            transcript_lines.append(f"[{seg['start']:.1f}s] {name}: {seg['text']}")

        transcript_text = "\n".join(transcript_lines)

        # Truncate if too long
        if len(transcript_text) > MAX_TRANSCRIPT_CHARS:
            transcript_text = transcript_text[:MAX_TRANSCRIPT_CHARS] + "\n[transcript truncated]"
            logger.warning("Transcript truncated to fit context window")

        prompt = SUMMARY_PROMPT.format(transcript=transcript_text)

        logger.info("Sending transcript to Gemini for summarization")
        response = model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=0.2,
                max_output_tokens=4096,
            ),
        )

        # Parse JSON from response
        raw = response.text.strip()

        # Handle code fences if Gemini wraps output
        if raw.startswith("```"):
            lines = raw.split("\n")
            # Remove first and last lines (code fence markers)
            lines = lines[1:-1] if lines[-1].strip() == "```" else lines[1:]
            raw = "\n".join(lines)
            if raw.startswith("json"):
                raw = raw[4:].strip()

        summary = json.loads(raw)

        # Add duration from audio segments
        if segments:
            summary["duration_minutes"] = round(segments[-1]["end"] / 60, 1)

        # Add participants from speaker_names if not populated
        speaker_names = state.get("speaker_names", {})
        if speaker_names and (not summary.get("participants") or summary["participants"] == []):
            summary["participants"] = list(speaker_names.values())

        logger.info(f"Summary generated: {summary.get('title', 'Untitled')}")
        return {**state, "summary": summary}

    except json.JSONDecodeError as e:
        logger.exception("Failed to parse Gemini response as JSON")
        return {**state, "error_message": f"Summary JSON parse error: {str(e)}", "bot_status": "error"}
    except Exception as e:
        logger.exception("Summarization error")
        return {**state, "error_message": f"Summarization error: {str(e)}", "bot_status": "error"}
