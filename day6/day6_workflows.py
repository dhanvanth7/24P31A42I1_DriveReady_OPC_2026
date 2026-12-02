"""Day 6: Workflows, Planning Techniques, Plain Router, and LangGraph StateGraph."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.router import (
    PLANNING_TECHNIQUES,
    build_day6_graph,
    route_with_python_if_else,
)


def run_day6_demo() -> None:
    """Demonstrate planning techniques, Python router, Mermaid graph, and LangGraph streaming."""
    print("=== 1. PLANNING TECHNIQUES ===")
    for name, desc in PLANNING_TECHNIQUES.items():
        print(f"- {name}: {desc}")

    print("\n=== 2. PLAIN PYTHON IF/ELSE ROUTER ===")
    py_res = route_with_python_if_else("What documents are needed before a property visit?")
    print(f"Category: {py_res['category']} ({py_res['reason']})")
    print("Reply   :", py_res["reply"])

    print("\n=== 3. LANGGRAPH WORKFLOW STRUCTURE (MERMAID) ===")
    graph = build_day6_graph()
    print(graph.get_graph().draw_mermaid())

    print("=== 4. STREAMING TEST MESSAGES THROUGH LANGGRAPH ===")
    sample_messages = [
        ("conv_1", "I want to buy a 2BHK flat in Kondapur under 75 lakhs."),
        ("conv_2", "Tell me about property DEMO-PROP-102."),
        ("conv_3", "How are property visits confirmed?"),
        ("conv_4", "Hi, I am Ravi. Prepare a visit to DEMO-PROP-101 on Sunday 11 AM."),
        ("conv_5", "Hello!"),
    ]

    for conv_id, msg in sample_messages:
        print(f"\nCustomer ({conv_id}): {msg}")
        final_state = {}
        for step in graph.stream(
            {"message": msg, "conversation_id": conv_id, "trace": []},
            stream_mode="updates",
        ):
            for node_name, update in step.items():
                print(f"  [node: {node_name}] step={update.get('current_step')} plan={update.get('plan_summary', '')}")
                final_state.update(update)
        print("  Trace:", " -> ".join(final_state.get("trace", [])))
        print("  Reply:", final_state.get("draft_response", ""))


if __name__ == "__main__":
    run_day6_demo()
