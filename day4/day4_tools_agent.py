"""Day 4: Tools, Structured Output, and Lead Tracking (CSV / Google Sheets).

Builds on Day 3 by giving the real estate agent controlled `@tool` functions
backed by Pydantic validation, clearly labelled DEMO sample properties,
and persistent lead/visit-request saving to CSV (with optional Google Sheets).
"""

import sys
from pathlib import Path
from typing import Literal, Optional
from pydantic import BaseModel, Field
from langchain.agents import create_agent

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.tools import (
    create_follow_up_draft,
    get_langchain_llm,
    get_property_details,
    prepare_visit_request,
    save_lead,
    search_properties,
    update_lead_status,
)


class MessyEnquiryExtraction(BaseModel):
    """Structured extraction schema tested with llm.with_structured_output (Day 4)."""

    customer_name: Optional[str] = Field(default=None, description="Customer name if stated")
    customer_type: Literal["buyer", "seller", "landlord", "tenant", "other"] = Field(
        description="Role of customer"
    )
    requirement: Literal["buy", "sell", "rent", "lease", "other"] = Field(
        description="What the customer wants to do"
    )
    preferred_property_type: Optional[str] = Field(default=None, description="flat/apartment, house, plot, villa, etc.")
    preferred_location: Optional[str] = Field(default=None, description="Area or neighbourhood")
    budget_or_price: Optional[str] = Field(default=None, description="Budget or expected price")
    bedrooms_or_size: Optional[str] = Field(default=None, description="Bedrooms or size if stated")


DAY4_SYSTEM_PROMPT = """ROLE:
You are a polite, careful real estate assistant.

RULES:
1. Always use `search_properties` or `get_property_details` when customers ask about available properties.
2. Always state clearly that the current listings are DEMO SAMPLE DATA and require team confirmation.
3. Never invent listings, prices, legal approvals, or availability.
4. Use `save_lead` when a customer shares their name and enquiry details (use a clean ID like LEAD-001 if not given).
5. Use `prepare_visit_request` ONLY when the customer specifies a known property_id, their name, and a preferred date/time. Never claim a visit is confirmed—only prepared pending owner approval.
6. Use `create_follow_up_draft` if asked for a follow-up draft.
7. Keep responses short (under 85 words) and easy to understand."""


def build_day4_agent(temperature: float = 0.2):
    """Build the Day 4 real estate agent with controlled tools."""
    llm = get_langchain_llm(temperature=temperature)
    return create_agent(
        model=llm,
        tools=[
            search_properties,
            get_property_details,
            save_lead,
            update_lead_status,
            prepare_visit_request,
            create_follow_up_draft,
        ],
        system_prompt=DAY4_SYSTEM_PROMPT,
    )


def run_structured_output_demo() -> None:
    """Demonstrate Pydantic structured extraction on messy customer text."""
    llm = get_langchain_llm(temperature=0.0)
    extractor = llm.with_structured_output(MessyEnquiryExtraction)
    samples = [
        "Hi I'm Arjun, looking for a 2BHK apartment in Kondapur under 75 lakhs.",
        "Hello, Anita here. I want to sell my independent house in Miyapur for around 1.2 Cr.",
    ]
    print("=== STRUCTURED OUTPUT (with_structured_output) ===")
    for msg in samples:
        parsed = extractor.invoke(msg)
        print("Message:", msg)
        print("Parsed :", parsed.model_dump(), "\n")


def run_agent_trace_demo() -> None:
    """Show Customer message -> tool selection -> validation -> tool result -> reply."""
    agent = build_day4_agent(temperature=0.2)
    print("=== AGENT TOOL-CALLING TRACE DEMO ===")
    query = (
        "Hi, I am Rohan. Search for 2BHK apartments in Kondapur under 8000000, "
        "save my lead as LEAD-DEMO-401, and prepare a visit request for DEMO-PROP-101 on Saturday 11 AM."
    )
    print("Customer:", query, "\n")
    result = agent.invoke({"messages": [{"role": "user", "content": query}]})
    for idx, msg in enumerate(result["messages"], start=1):
        msg_type = getattr(msg, "type", type(msg).__name__)
        tool_calls = getattr(msg, "tool_calls", None)
        if tool_calls:
            names = [tc["name"] for tc in tool_calls]
            print(f"[{idx}] {msg_type} -> selected tool(s): {names}")
        else:
            content = str(getattr(msg, "content", ""))[:180].replace("\n", " ")
            print(f"[{idx}] {msg_type}: {content}")

    print("\nFinal Assistant Reply:\n", result["messages"][-1].content)


if __name__ == "__main__":
    run_structured_output_demo()
    run_agent_trace_demo()
