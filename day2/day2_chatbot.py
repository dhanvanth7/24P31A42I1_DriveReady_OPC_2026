"""Day 2: Prompts, Memory, and the Python Agents Need (Real Estate Chatbot).

Builds on Day 1 (`src.llm_client`) by adding:
1. Structured Role · Facts · Rules · Format system prompt (`src.prompts`).
2. Prompt templates and good-vs-bad prompt instruction examples.
3. Few-shot classification and JSON extraction into `LeadRecord` (Pydantic).
4. Python dicts, lists, type hints, `@log_call` decorator, and `try/except`.
5. Per-customer conversation history (`ConversationStore`) using `conversation_id`
   so two customers' chats never mix.
"""

import functools
import json
import sys
from pathlib import Path
from typing import Any, Callable, Dict, Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.llm_client import ask_llm
from src.memory import ConversationStore
from src.models import LeadRecord
from src.prompts import (
    FEW_SHOT_CLASSIFIER_MESSAGES,
    PROMPT_INSTRUCTION_EXAMPLES,
    REAL_ESTATE_ASSISTANT_PROMPT,
    TASK_TEMPLATES,
)

# Simple sample service metadata (clearly marked as sample, NOT live inventory)
SERVICE_CATEGORIES: Dict[str, str] = {
    "buy": "Residential buying enquiries (flats, houses, plots, villas — verified listings only)",
    "sell": "Property owner selling enquiries (collect details for team review)",
    "rent": "Rental/tenant enquiries (handled when confirmed by owner)",
    "visit": "Property visit request preparation (subject to owner confirmation)",
}


def log_call(func: Callable) -> Callable:
    """Decorator that logs function calls and return values (Day 2 lesson)."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        result = func(*args, **kwargs)
        print(f"  [log] {func.__name__} -> ok")
        return result

    return wrapper


def normalize_text(value: str) -> str:
    """Normalize text for safe dictionary lookups."""
    return value.lower().strip()


@log_call
def describe_service(category: str) -> str:
    """Return a safe description for a real estate service category."""
    return SERVICE_CATEGORIES.get(
        normalize_text(category),
        "That service is not listed yet. Please confirm with our real estate team.",
    )


def classify_message_few_shot(message: str) -> str:
    """Classify a customer message using Day 2 few-shot examples."""
    messages = list(FEW_SHOT_CLASSIFIER_MESSAGES) + [{"role": "user", "content": message}]
    res = ask_llm(messages=messages, temperature=0.0)
    if not res["ok"]:
        return "other"
    label = normalize_text(res["reply"]).split()[0] if res["reply"].strip() else "other"
    allowed = {"buy", "sell", "rent", "visit", "faq", "other"}
    return label if label in allowed else "other"


def extract_lead_json(message: str, lead_id: str) -> Dict[str, Any]:
    """Ask the model for JSON lead fields and validate with LeadRecord."""
    res = ask_llm(
        messages=[
            {"role": "system", "content": TASK_TEMPLATES["lead_json_extraction"]},
            {"role": "user", "content": message},
        ],
        temperature=0.0,
    )
    if not res["ok"]:
        return {"ok": False, "lead": None, "error": res["reply"]}

    raw_text = res["reply"].strip()
    # Strip accidental markdown code fences if the model adds them
    if raw_text.startswith("```"):
        lines = [ln for ln in raw_text.splitlines() if not ln.strip().startswith("```")]
        raw_text = "\n".join(lines).strip()

    try:
        parsed = json.loads(raw_text)
        lead = LeadRecord(lead_id=lead_id, **parsed)
        missing = compute_missing_fields(lead)
        lead.missing_information = missing
        return {"ok": True, "lead": lead, "error": None}
    except json.JSONDecodeError as exc:
        return {"ok": False, "lead": None, "error": f"Invalid JSON from model: {exc}"}
    except Exception as exc:
        return {"ok": False, "lead": None, "error": f"Validation failed: {exc}"}


def compute_missing_fields(lead: LeadRecord) -> list[str]:
    """Identify useful non-sensitive lead details still missing."""
    missing: list[str] = []
    if not lead.preferred_property_type:
        missing.append("preferred_property_type")
    if not lead.preferred_location:
        missing.append("preferred_location")
    if not lead.budget_or_price:
        missing.append("budget_or_price")
    return missing


class RealEstateChatbot:
    """Multi-turn real estate assistant with isolated per-customer conversation histories."""

    def __init__(self, max_recent_messages: int = 10) -> None:
        self.store = ConversationStore(
            system_prompt=REAL_ESTATE_ASSISTANT_PROMPT,
            max_recent_messages=max_recent_messages,
        )

    def chat(self, conversation_id: str, user_text: str) -> str:
        """Send one customer turn while keeping each conversation_id separate."""
        if not user_text or not user_text.strip():
            return "Please type your real estate question or requirement so I can help."

        # Build message list: system prompt + recent history + new user message
        messages = self.store.get_messages_for_call(conversation_id)
        messages.append({"role": "user", "content": user_text.strip()})

        res = ask_llm(messages=messages, temperature=0.2)
        reply = res["reply"]
        if res["ok"]:
            self.store.append_turn(conversation_id, user_text.strip(), reply)
        return reply


def run_demo() -> None:
    """Demonstrate templates, good/bad prompts, JSON lead extraction, and isolated chats."""
    print("=== 1. GOOD VS BAD PROMPT EXAMPLES ===")
    for item in PROMPT_INSTRUCTION_EXAMPLES:
        print(f"- {item['topic']}:")
        print(f"    Bad : {item['bad']}")
        print(f"    Good: {item['good']}")

    print("\n=== 2. SERVICE LOOKUP WITH @log_call ===")
    print("  buy ->", describe_service("Buy"))
    print("  unknown ->", describe_service("crypto"))

    print("\n=== 3. MULTI-TURN MEMORY & ISOLATED CONVERSATIONS ===")
    bot = RealEstateChatbot(max_recent_messages=10)

    # Customer A (buyer) shares details across multiple turns
    print("\n[Customer A - conv_buyer_01]")
    print("User: Hi, I'm Rohan. I am looking for a flat.")
    print("Bot :", bot.chat("conv_buyer_01", "Hi, I'm Rohan. I am looking for a flat."))
    print("User: Prefer Kondapur, budget around 75 lakhs, 2BHK.")
    print("Bot :", bot.chat("conv_buyer_01", "Prefer Kondapur, budget around 75 lakhs, 2BHK."))

    # Customer B (seller) chats independently
    print("\n[Customer B - conv_seller_02]")
    print("User: Hello, I'm Meera and I want to sell my residential plot in Shamshabad.")
    print(
        "Bot :",
        bot.chat("conv_seller_02", "Hello, I'm Meera and I want to sell my residential plot in Shamshabad."),
    )

    # Verify Customer A still remembers Rohan & Kondapur, and Customer B doesn't leak into A
    print("\n[Customer A - follow-up check]")
    print("User: Can you repeat my name, preferred area, and budget?")
    print("Bot :", bot.chat("conv_buyer_01", "Can you repeat my name, preferred area, and budget?"))

    print("\n=== 4. JSON LEAD EXTRACTION -> LeadRecord ===")
    msg = "Hi, I'm Rohan. Looking to buy a 2BHK flat in Kondapur, budget 75 lakhs."
    extracted = extract_lead_json(msg, lead_id="LEAD-DEMO-001")
    if extracted["ok"]:
        print("Validated LeadRecord:", json.dumps(extracted["lead"].model_dump(), indent=2))
    else:
        print("Extraction error:", extracted["error"])


if __name__ == "__main__":
    run_demo()
