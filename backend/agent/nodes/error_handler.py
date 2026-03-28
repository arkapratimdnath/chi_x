"""Error handler node — logs and sets error state."""
import logging

logger = logging.getLogger(__name__)


async def error_handler(state: dict) -> dict:
    """Handle errors by logging and ensuring proper status is set."""
    error = state.get("error_message", "Unknown error")
    session_id = state.get("session_id", "unknown")

    logger.error(f"Pipeline error for session {session_id}: {error}")

    # Clean up any residual resources
    browser = state.get("_browser_context")
    ffmpeg = state.get("_ffmpeg_proc")
    pw = state.get("_playwright")

    if ffmpeg:
        try:
            ffmpeg.kill()
            ffmpeg.wait(timeout=5)
        except Exception:
            pass

    if browser:
        try:
            import asyncio
            await browser.close()
        except Exception:
            pass

    if pw:
        try:
            await pw.stop()
        except Exception:
            pass

    return {
        **state,
        "bot_status": "error",
        "_browser_context": None,
        "_page": None,
        "_ffmpeg_proc": None,
        "_playwright": None,
    }
