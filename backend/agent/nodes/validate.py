"""Validate inputs node — checks Meet URL format and auth."""
import re
import logging

logger = logging.getLogger(__name__)

MEET_URL_PATTERN = re.compile(
    r"^https://meet\.google\.com/[a-z]{3}-[a-z]{4}-[a-z]{3}$"
)


async def validate_inputs(state: dict) -> dict:
    """Validate the Meet URL format and ensure required fields are present."""
    try:
        meet_url = state.get("meet_url", "")
        session_id = state.get("session_id", "")
        user_id = state.get("user_id", "")

        if not meet_url:
            return {**state, "error_message": "Meet URL is required", "bot_status": "error"}

        # Normalize URL — strip query params and trailing slashes
        meet_url = meet_url.strip().rstrip("/").split("?")[0]

        if not MEET_URL_PATTERN.match(meet_url):
            return {
                **state,
                "error_message": f"Invalid Google Meet URL format: {meet_url}",
                "bot_status": "error",
            }

        if not session_id:
            return {**state, "error_message": "Session ID is required", "bot_status": "error"}

        if not user_id:
            return {**state, "error_message": "User ID is required", "bot_status": "error"}

        logger.info(f"Inputs validated — session={session_id}, meet={meet_url}")
        return {**state, "meet_url": meet_url, "bot_status": "joining"}

    except Exception as e:
        logger.exception("Validation error")
        return {**state, "error_message": f"Validation error: {str(e)}", "bot_status": "error"}
