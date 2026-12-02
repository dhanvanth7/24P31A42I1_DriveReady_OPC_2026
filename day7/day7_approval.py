"""Day 7: VS Code Project, Two-Role Hand-off, Checkpoints & Owner Approval."""

import sys
from pathlib import Path
from langgraph.types import Command

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.approval_graph import build_day7_approval_graph, make_thread_config


def run_approval_flow_demo(message: str, owner_decision: str, reason: str = "") -> None:
    """Run one customer message through Sales -> Owner Approval -> Operations / Decline."""
    graph = build_day7_approval_graph()
    config = make_thread_config()

    print(f"\nCustomer: {message}")
    result = graph.invoke({"message": message, "conversation_id": config["configurable"]["thread_id"]}, config)

    if "__interrupt__" in result:
        payload = result["__interrupt__"][0].value
        print("--- PAUSED FOR OWNER APPROVAL ---")
        print("  Action      :", payload["action_type"])
        print("  Summary     :", payload["summary"])
        print("  Source Data :", payload["source_data"])
        print("  Proposed Msg:", payload["proposed_message"])
        print(f"Owner Decision -> approved={owner_decision} reason='{reason}'")

        approved_bool = owner_decision.strip().lower() in ("yes", "y", "approve", "true")
        result = graph.invoke(
            Command(resume={"approved": approved_bool, "reason": reason}),
            config,
        )

    print("Final Step  :", result.get("current_step"))
    print("Ops Task    :", result.get("operations_task", "(none)"))
    print("Final Reply :", result.get("final_reply"))


if __name__ == "__main__":
    print("=== PATH 1: OWNER APPROVES VISIT REQUEST ===")
    run_approval_flow_demo(
        message="Hi, I am Ravi. Please confirm a property visit for DEMO-PROP-101 on Saturday 11 AM.",
        owner_decision="yes",
        reason="Slot available with owner",
    )

    print("\n=== PATH 2: OWNER REJECTS VISIT REQUEST ===")
    run_approval_flow_demo(
        message="Hi, I am Sneha. Book a site visit for DEMO-PROP-102 tomorrow at 7 AM.",
        owner_decision="no",
        reason="7 AM is outside visit hours; offer 10 AM instead",
    )
