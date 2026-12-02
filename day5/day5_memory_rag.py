"""Day 5: Memory and RAG — An Agent That Remembers and Looks Things Up.

Combines:
1. Short-term thread memory (`InMemorySaver` checkpointer + `thread_id`).
2. Long-term confirmed business context (`save_customer_context` / `get_customer_context`).
3. RAG over `documents/` using ChromaDB (`search_real_estate_knowledge`).
4. Multi-customer thread isolation demo + Day 5 single-agent sign-off evaluation.
"""

import csv
import sys
from pathlib import Path

from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.rag import (
    get_customer_context,
    refresh_knowledge_index,
    save_customer_context,
    search_real_estate_knowledge,
)
from src.tools import (
    get_langchain_llm,
    get_property_details,
    prepare_visit_request,
    save_lead,
    search_properties,
)

DAY5_SYSTEM_PROMPT = """ROLE:
You are the complete single-agent real estate assistant.

RULES:
1. Use `search_properties` and `get_property_details` for property data (always label them DEMO DATA).
2. Use `search_real_estate_knowledge` for process, brochure, visit checklist, and policy questions.
   Answer ONLY from the retrieved text and always mention the source document name.
3. If the answer is not in the retrieved documents or property data, say:
   "I don't have that information. Our team needs to confirm it."
4. Remember details shared earlier in this same thread_id, and never mix customers across threads.
5. RAG search does NOT verify legal title, ownership, or live availability—never guarantee them.
6. Use `save_lead` or `prepare_visit_request` only when customer details are provided.
7. Keep answers under 85 words, clear, and friendly."""


def build_day5_agent(temperature: float = 0.2):
    """Build the Day 5 single agent with tools, RAG, and InMemorySaver checkpointer."""
    chunk_count = refresh_knowledge_index()
    print(f"ChromaDB knowledge index ready: {chunk_count} document chunks loaded.")
    llm = get_langchain_llm(temperature=temperature)
    memory = InMemorySaver()
    return create_agent(
        model=llm,
        tools=[
            search_properties,
            get_property_details,
            save_lead,
            prepare_visit_request,
            search_real_estate_knowledge,
        ],
        system_prompt=DAY5_SYSTEM_PROMPT,
        checkpointer=memory,
    )


def chat_with_thread(agent, thread_id: str, message: str) -> str:
    """Invoke the Day 5 agent for a specific conversation thread_id."""
    config = {"configurable": {"thread_id": thread_id}}
    try:
        result = agent.invoke({"messages": [{"role": "user", "content": message}]}, config)
        return result["messages"][-1].content
    except Exception as exc:
        return f"Sorry, something went wrong right now ({exc})."


def run_day5_demo() -> None:
    """Demonstrate short-term thread isolation, long-term context, and RAG + sign-off evals."""
    agent = build_day5_agent(temperature=0.2)

    print("\n=== 1. SHORT-TERM THREAD MEMORY + RAG ===")
    print("Customer 1 (thread=cust_ravi):")
    print("  User: Hi, I'm Ravi. Do I need written confirmation before travelling for a property visit?")
    print("  Bot :", chat_with_thread(agent, "cust_ravi", "Hi, I'm Ravi. Do I need written confirmation before travelling for a property visit?"))

    print("\nCustomer 2 (thread=cust_anita):")
    print("  User: Hello, I'm Anita. Can you guarantee legal title for DEMO-PROP-101?")
    print("  Bot :", chat_with_thread(agent, "cust_anita", "Hello, I'm Anita. Can you guarantee legal title for DEMO-PROP-101?"))

    print("\nCustomer 1 follow-up (thread=cust_ravi):")
    print("  User: What is my name, and what does the brochure say about DEMO-PROP-101 parking?")
    print("  Bot :", chat_with_thread(agent, "cust_ravi", "What is my name, and what does the brochure say about DEMO-PROP-101 parking?"))

    print("\n=== 2. LONG-TERM CONFIRMED CONTEXT ===")
    saved = save_customer_context(
        lead_id="LEAD-DEMO-501",
        confirmed_preferences={
            "customer_name": "Ravi",
            "preferred_location": "Kondapur",
            "preferred_property_type": "2BHK apartment",
            "status": "visit_requested",
        },
        updated_by="authorized_staff",
    )
    print("Saved long-term context:", saved)
    print("Staff lookup for LEAD-DEMO-501:", get_customer_context("LEAD-DEMO-501"))

    print("\n=== 3. DAY 5 SIGN-OFF EVALUATION ===")
    eval_path = Path(__file__).resolve().parent / "tests.csv"
    with open(eval_path, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    passed = 0
    for idx, row in enumerate(rows, start=1):
        reply = chat_with_thread(agent, f"eval_thread_{idx}", row["question"])
        expected = [opt.strip().lower() for opt in row["must_include"].split("|")]
        ok = any(opt in reply.lower() for opt in expected)
        passed += int(ok)
        print("PASS" if ok else "FAIL", "|", row["question"], "->", reply[:90].replace("\n", " "))
    print(f"\nDay 5 Sign-off Pass Rate: {passed}/{len(rows)} ({(passed / len(rows)) * 100:.0f}%)")


if __name__ == "__main__":
    run_day5_demo()
