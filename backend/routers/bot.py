"""Bot API router — launch bot and stream status via SSE."""
import uuid
import json
import asyncio
import logging
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from services.auth import verify_firebase_token
from agent.graph import build_graph

logger = logging.getLogger(__name__)
router = APIRouter(tags=["bot"])

# Shared in-memory session status tracker (per-instance)
_session_status: dict = {}


class LaunchRequest(BaseModel):
    meet_url: str


@router.post("/launch")
async def launch_bot(
    payload: LaunchRequest,
    background_tasks: BackgroundTasks,
    authorization: str = "",
):
    """Launch the MeetScribe bot pipeline for a given Google Meet URL."""
    # Verify auth
    user = await verify_firebase_token(authorization)

    meet_url = payload.meet_url.strip()
    if not meet_url or "meet.google.com" not in meet_url:
        raise HTTPException(400, "Invalid Google Meet URL")

    session_id = str(uuid.uuid4())

    async def run_pipeline():
        try:
            graph = build_graph()
            initial_state = {
                "meet_url": meet_url,
                "session_id": session_id,
                "user_id": user["uid"],
                "bot_status": "idle",
            }

            _session_status[session_id] = "joining"

            async for event in graph.astream(initial_state):
                for node_name, node_state in event.items():
                    if isinstance(node_state, dict) and "bot_status" in node_state:
                        _session_status[session_id] = node_state["bot_status"]
                        logger.info(f"[{session_id}] {node_name} → {node_state['bot_status']}")

            # Final status
            if _session_status.get(session_id) != "error":
                _session_status[session_id] = "done"

        except Exception as e:
            logger.exception(f"Pipeline failed for session {session_id}")
            _session_status[session_id] = "error"

    background_tasks.add_task(run_pipeline)

    return {"session_id": session_id, "status": "launched"}


@router.get("/status/{session_id}")
async def bot_status_stream(session_id: str):
    """SSE endpoint for real-time bot status updates."""

    async def event_stream():
        last_status = None
        keepalive_counter = 0

        while True:
            status = _session_status.get(session_id, "unknown")
            if status != last_status:
                yield f"data: {json.dumps({'status': status, 'session_id': session_id})}\n\n"
                last_status = status

            if status in ("done", "error"):
                # Send final event and close
                break

            # Send keepalive comment every 15 seconds
            keepalive_counter += 1
            if keepalive_counter % 15 == 0:
                yield ": keep-alive\n\n"

            await asyncio.sleep(1)

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
