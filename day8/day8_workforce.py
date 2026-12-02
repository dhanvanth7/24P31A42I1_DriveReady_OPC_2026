"""Day 8: Complete Real Estate AI Workforce End-to-End Demonstration.

Demonstrates:
1. Role cards (Marketing, Sales & Support, Operations).
2. Shared-state contract (one writer per critical key).
3. Supervisor combining deterministic code rules + structured LLM judgement.
4. Full end-to-end sample flow (DEMO DATA):
   - Customer asks about buying in Kondapur -> Sales & Support qualifies & searches DEMO data + RAG.
   - Customer requests a visit (+ optional marketing draft) -> Supervisor routes through Owner Approval.
   - Owner approves -> Operations records visit -> activity logged to team.log.
5. Owner rejection path & Owner marketing draft request path.
"""

import logging
import sys
import uuid
from pathlib import Path
from langgraph.errors import GraphRecursionError
from langgraph.types import Command

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[
        logging.FileHandler(PROJECT_ROOT / "team.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)

from src.agents import ROLE_CARDS
from src.team import STATE_OWNERSHIP_CONTRACT, build_team_graph


def print_design_summary() -> None:
    """Display the Role Cards and Shared-State Contract."""
    print("=== 1. ROLE CARDS ===")
    for role, card in ROLE_CARDS.items():
        print(f"\n[{role.upper()}]")
        print("  Purpose :", card["purpose"])
        print("  Tools   :", card["permitted_tools"] or "None (writing only)")
        print("  Writes  :", ", ".join(card["writes"]))
        print("  Approval:", card["requires_owner_approval"])
        print("  Never   :", "; ".join(card["must_not"]))

    print("\n=== 2. SHARED-STATE CONTRACT ===")
    for key, spec in STATE_OWNERSHIP_CONTRACT.items():
        print(f"  {key:<24} | writer: {spec['writer']:<20} | readers: {spec['readers']}")


def run_scenario(title: str, request: str, approve: bool = True, reason: str = "Approved") -> None:
    """Execute one full scenario through the Supervisor workforce graph."""
    print(f"\n{'=' * 60}\nSCENARIO: {title}\n{'=' * 60}")
    print("Request (DEMO DATA):", request)

    graph = build_team_graph()
    tid = f"demo-{uuid.uuid4().hex[:8]}"
    config = {"configurable": {"thread_id": tid}, "recursion_limit": 15}

    try:
        result = graph.invoke(
            {
                "customer_request": request,
                "conversation_id": tid,
                "completed_steps": [],
                "step_count": 0,
                "max_steps": 8,
            },
            config,
        )
        while "__interrupt__" in result:
            payload = result["__interrupt__"][0].value
            print("\n[OWNER APPROVAL INTERRUPT]")
            print("  Action :", payload.get("action_type"))
            print("  Summary:", payload.get("summary"))
            print("  Sources:", payload.get("retrieved_sources"))
            print(f"  Decision -> approved={approve}, reason='{reason}'")
            result = graph.invoke(
                Command(resume={"approved": approve, "reason": reason}),
                config,
            )

        print("\nCompleted Steps :", " -> ".join(result.get("completed_steps", [])))
        print("Retrieved Sources:", result.get("retrieved_sources", []))
        if result.get("marketing_draft"):
            print("Marketing Draft :", result["marketing_draft"])
        if result.get("operations_task"):
            print("Operations Task :", result["operations_task"])
        print("Final Response  :\n", result.get("final_response", ""))
    except GraphRecursionError:
        print("Safe stop: Recursion limit reached.")


if __name__ == "__main__":
    print_design_summary()

    # Scenario A: Simple buyer enquiry -> Sales answers from DEMO data + RAG, no approval needed
    run_scenario(
        title="1. Buyer Enquiry (Sales & Support only -> FINISH)",
        request="[DEMO] Hi, I am Ananya. I want to buy a 2BHK apartment in Kondapur under 75 lakhs. How are visits confirmed?",
    )

    # Scenario B: End-to-end visit + marketing draft + owner approval -> Operations
    run_scenario(
        title="2. End-to-End Visit + Marketing Draft -> Owner Approval (YES) -> Operations",
        request=(
            "[DEMO] Hi, I am Vikram. I want to buy DEMO-PROP-101 in Kondapur, "
            "please confirm a visit for Sunday at 11 AM and prepare a short listing description."
        ),
        approve=True,
        reason="Slot confirmed by owner",
    )

    # Scenario C: Owner rejects visit confirmation -> Decline (Operations blocked)
    run_scenario(
        title="3. Visit Request Rejected by Owner (NO) -> Decline",
        request="[DEMO] Hi, I am Neha. Confirm my property visit to DEMO-PROP-105 tomorrow at 6 AM.",
        approve=False,
        reason="Too early; ask Neha to pick a slot after 10 AM",
    )

    # Scenario D: Owner asks Marketing for a campaign draft -> Owner approval before publishing
    run_scenario(
        title="4. Owner Marketing Request -> Marketing Draft -> Owner Approval",
        request="Owner: Write a short social media campaign post for DEMO-PROP-101 in Kondapur.",
        approve=True,
        reason="Approved for posting",
    )
