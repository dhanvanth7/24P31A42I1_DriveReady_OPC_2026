"""Day 3: Your First Agent and LangChain (Real Estate Enquiry Assistant).

Covers the Day 3 lesson in full:
1. The four parts of an agent: Brain (LLM), Instructions, Tools, Memory.
2. When to use Plain Python vs One LLM Call vs an Agent.
3. LangChain basics: ChatGroq, ChatPromptTemplate, MessagesPlaceholder, StrOutputParser.
4. A small real estate enquiry agent using `create_agent` with a safe scope tool
   (no fake property listings; asks for missing area, budget, and size).
5. Regression testing with `tests.csv` and pass rate calculation.
"""

import csv
import sys
from pathlib import Path
from typing import Dict, List

from langchain.agents import create_agent
from langchain.tools import tool
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_groq import ChatGroq

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import get_groq_api_key, get_model_name

# Ensure GROQ_API_KEY is available in os.environ for ChatGroq
import os
os.environ["GROQ_API_KEY"] = get_groq_api_key()

MODEL_NAME = get_model_name()

FOUR_PARTS_OF_AGENT: Dict[str, str] = {
    "Brain": f"The LLM ({MODEL_NAME} on Groq) that reads requests and decides next steps.",
    "Instructions": "The system prompt setting role, real estate scope, and strict no-hallucination rules.",
    "Tools": "Small, safe Python functions the agent can choose to call when needed.",
    "Memory": "Conversation history passed in each call so the agent follows the customer's chat.",
}

# ---------------------------------------------------------------------------
# 1. Choosing the simplest suitable level (Plain Python vs 1 LLM Call vs Agent)
# ---------------------------------------------------------------------------

def calculate_price_per_sqft(total_price_inr: float, area_sqft: float) -> float:
    """Plain Python: exact arithmetic for fixed steps (never use an LLM for simple math)."""
    if area_sqft <= 0:
        raise ValueError("area_sqft must be greater than 0.")
    if total_price_inr < 0:
        raise ValueError("total_price_inr cannot be negative.")
    return round(total_price_inr / area_sqft, 2)


def summarize_enquiry_one_call(llm: ChatGroq, enquiry_text: str) -> str:
    """One LLM call: single text task (rewriting a messy note into a clean 1-line summary)."""
    prompt = ChatPromptTemplate.from_messages([
        ("system", "Summarize the real estate customer note in one clear sentence. Never add new facts."),
        ("human", "{text}"),
    ])
    chain = prompt | llm | StrOutputParser()
    return chain.invoke({"text": enquiry_text})


# ---------------------------------------------------------------------------
# 2. Safe, limited tool for Day 3 (no fake listings!)
# ---------------------------------------------------------------------------

SUPPORTED_SERVICES = {
    "buy": "Residential buying enquiries (require location, property type, budget, and size).",
    "sell": "Property selling enquiries (require property type, location, size, and expected price).",
    "rent": "Rental/tenant enquiries (if confirmed by the owner; require area, budget, and move-in timeline).",
    "visit": "Visit requests (require property reference/area and preferred date/time; requires team confirmation).",
}


@tool
def check_supported_services(topic: str) -> str:
    """Check what real estate enquiry services and required details this assistant supports.

    Use this ONLY to see which details to collect for buy, sell, rent, or visit enquiries.
    This tool does NOT search live property listings.
    """
    key = topic.lower().strip()
    if key in SUPPORTED_SERVICES:
        return SUPPORTED_SERVICES[key]
    return (
        "Supported enquiry areas: "
        + ", ".join(f"{k} ({v})" for k, v in SUPPORTED_SERVICES.items())
    )


# ---------------------------------------------------------------------------
# 3. LangChain Chain (template + memory + parser) and Agent
# ---------------------------------------------------------------------------

REAL_ESTATE_CHAIN_PROMPT = """ROLE: You are a polite, helpful real estate enquiry assistant.
FACTS: No live property database is connected right now.
RULES:
1. Ask politely for missing details: preferred location/area, budget, property type, and bedrooms/size.
2. NEVER invent available flats, plots, houses, prices, distances, or legal approvals.
3. If asked about specific listings or live availability, clearly state that our team needs to confirm verified options (no live database is connected), then ask for area and budget.
4. You are not a lawyer, valuer, or financial adviser; clearly state you cannot guarantee legal title, approvals, or loan acceptance.
5. Keep replies under 70 words in simple, friendly English."""

REAL_ESTATE_AGENT_PROMPT = """ROLE: You are a careful real estate enquiry agent.
INSTRUCTIONS:
- You may call `check_supported_services` if you need to check what details to collect for buy, sell, rent, or visit requests.
- Do NOT pretend to search a live property database (none is connected yet).
- NEVER invent available properties, prices, addresses, or legal status.
- If a customer gives an unclear request like "I need a flat near my workplace", ask for the preferred area, budget, bedrooms/size, and purpose.
- Keep replies under 70 words and easy to understand."""


def build_llm(temperature: float = 0.2) -> ChatGroq:
    """Create a ChatGroq instance using the configured model."""
    return ChatGroq(model=MODEL_NAME, temperature=temperature, max_retries=3)


def build_chain(temperature: float = 0.2):
    """Build a LangChain prompt | llm | StrOutputParser chain with message history."""
    llm = build_llm(temperature=temperature)
    prompt = ChatPromptTemplate.from_messages([
        ("system", REAL_ESTATE_CHAIN_PROMPT),
        MessagesPlaceholder("history"),
        ("human", "{question}"),
    ])
    return prompt | llm | StrOutputParser()


def build_enquiry_agent(temperature: float = 0.2):
    """Create the Day 3 LangChain agent with one safe scope tool."""
    llm = build_llm(temperature=temperature)
    return create_agent(
        model=llm,
        tools=[check_supported_services],
        system_prompt=REAL_ESTATE_AGENT_PROMPT,
    )


def ask_agent(agent, question: str, history: List[dict] | None = None) -> str:
    """Invoke the Day 3 agent with optional prior messages."""
    messages = list(history or []) + [{"role": "user", "content": question}]
    try:
        result = agent.invoke({"messages": messages})
        return result["messages"][-1].content
    except Exception as exc:
        return f"Sorry, I could not process that right now ({exc})."


def run_csv_evals(chain, csv_path: Path) -> Dict[str, object]:
    """Run the Day 3 tests.csv evaluation and return pass count & rate."""
    with open(csv_path, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    passed = 0
    results = []
    for row in rows:
        answer = chain.invoke({"history": [], "question": row["question"]})
        expected_options = [opt.strip().lower() for opt in row["must_include"].split("|")]
        ok = any(opt in answer.lower() for opt in expected_options)
        passed += int(ok)
        results.append({
            "question": row["question"],
            "expected": row["must_include"],
            "passed": ok,
            "preview": answer[:80].replace("\n", " "),
        })
        print("PASS" if ok else "FAIL", "|", row["question"], "->", results[-1]["preview"])

    rate = (passed / len(rows)) * 100 if rows else 0.0
    print(f"\nDay 3 Eval Summary: {passed}/{len(rows)} passed ({rate:.0f}%)")
    return {"passed": passed, "total": len(rows), "pass_rate": rate, "results": results}


if __name__ == "__main__":
    print("=== FOUR PARTS OF AN AGENT ===")
    for part, desc in FOUR_PARTS_OF_AGENT.items():
        print(f"- {part}: {desc}")

    print("\n=== PLAIN PYTHON vs ONE LLM CALL vs AGENT ===")
    print("1. Plain Python (exact math): Rs 6,000,000 / 1,200 sq ft =", calculate_price_per_sqft(6000000, 1200), "per sq ft")
    llm_instance = build_llm(temperature=0.2)
    print("2. One LLM call (summary)   :", summarize_enquiry_one_call(llm_instance, "Hi I want a 2BHK flat near Hitech City under 80L."))

    print("\n3. Agent (handles open enquiry without making up listings):")
    agent = build_enquiry_agent()
    print("   Customer: I need a flat near my workplace.")
    print("   Agent   :", ask_agent(agent, "I need a flat near my workplace."))

    print("\n=== RUNNING DAY 3 CSV EVALS ===")
    chain = build_chain(temperature=0.2)
    run_csv_evals(chain, Path(__file__).resolve().parent / "tests.csv")
