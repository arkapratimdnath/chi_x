"""
LangGraph StateGraph for MeetScribe pipeline.

Pipeline:
  validate_inputs → join_meet → capture_audio → leave_meet → upload_raw_audio
  → transcribe → diarize → attribute_speakers → summarize → save_to_firestore
  → notify_complete → END

Any node error → error_handler → END
"""
import logging
from langgraph.graph import StateGraph, END
from agent.state import MeetScribeState
from agent.nodes.validate import validate_inputs
from agent.nodes.join_meet import join_meet
from agent.nodes.capture_audio import capture_audio, leave_meet
from agent.nodes.upload import upload_raw_audio
from agent.nodes.transcribe import transcribe
from agent.nodes.diarize import diarize
from agent.nodes.attribute import attribute_speakers
from agent.nodes.summarize import summarize
from agent.nodes.persist import save_to_firestore, notify_complete
from agent.nodes.error_handler import error_handler

logger = logging.getLogger(__name__)


def should_continue(state: MeetScribeState) -> str:
    """Conditional edge: route to error_handler if an error occurred."""
    if state.get("error_message"):
        return "error_handler"
    return "continue"


def build_graph():
    """Build and compile the MeetScribe LangGraph pipeline."""
    graph = StateGraph(MeetScribeState)

    nodes = [
        ("validate_inputs", validate_inputs),
        ("join_meet", join_meet),
        ("capture_audio", capture_audio),
        ("leave_meet", leave_meet),
        ("upload_raw_audio", upload_raw_audio),
        ("transcribe", transcribe),
        ("diarize", diarize),
        ("attribute_speakers", attribute_speakers),
        ("summarize", summarize),
        ("save_to_firestore", save_to_firestore),
        ("notify_complete", notify_complete),
    ]

    # Add all nodes
    for name, fn in nodes:
        graph.add_node(name, fn)
    graph.add_node("error_handler", error_handler)

    # Set entry point
    graph.set_entry_point("validate_inputs")

    # Wire nodes with conditional error routing
    for i, (name, _) in enumerate(nodes[:-1]):
        next_name = nodes[i + 1][0]
        graph.add_conditional_edges(
            name,
            should_continue,
            {"continue": next_name, "error_handler": "error_handler"},
        )

    # Terminal edges
    graph.add_edge("notify_complete", END)
    graph.add_edge("error_handler", END)

    return graph.compile()