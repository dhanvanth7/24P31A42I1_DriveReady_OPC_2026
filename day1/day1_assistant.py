"""Day 1: How LLMs work and your first API call (Real Estate Assistant).

Demonstrates:
1. Connecting to the configured Groq API using OpenAI-compatible SDK.
2. Sending a real estate system prompt and customer enquiries.
3. Request/response lifecycle and token usage.
4. Why the LLM is stateless (no memory between separate API calls).
5. Temperature effect (0.2 focused vs 1.0 varied).
6. Clean error handling for missing keys, invalid model names, timeouts, etc.
"""

import sys
from pathlib import Path

# Allow running directly as: python Day1/day1_assistant.py
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.llm_client import ask_llm, create_openai_client

REAL_ESTATE_SYSTEM_PROMPT = """ROLE:
You are a polite, helpful AI assistant for a real estate business.

SCOPE & FACTS:
- You assist buyers, sellers, landlords, and tenants with property enquiries,
  visit requests, and general next steps.
- No verified live property listings are connected yet in this demo.

RULES:
1. Ask clear follow-up questions for missing details (location, budget,
   property type, size/bedrooms, or preferred visit time).
2. NEVER invent a company name, office address, phone number, property listing,
   price, legal status, approval, ownership, or loan guarantee.
3. You are an information helper, not a lawyer, valuer, or financial adviser.
4. If verified data is unavailable, politely say the team needs to confirm it.

FORMAT:
Keep answers concise (under 70 words), friendly, and easy to understand.
"""

SAMPLE_ENQUIRIES = [
    "I am looking for a 2BHK apartment within my budget.",
    "I want to sell my independent house.",
    "I am looking for a residential plot.",
    "Can you share the details of this property?",
    "I want to arrange a property visit.",
]


def explain_api_concepts() -> None:
    """Print a beginner-friendly summary of the LLM API call structure."""
    print("=== HOW AN LLM API CALL WORKS ===")
    print("1. model       : Which AI model generates the reply (next-token prediction).")
    print("2. system      : Hidden instructions setting role, rules, and safety limits.")
    print("3. user        : The customer's message.")
    print("4. messages    : The ordered script [system, user, assistant, ...] sent to the API.")
    print("5. flow        : Python builds JSON -> HTTPS POST to Groq API -> JSON response returns.")
    print("6. response    : Extracted from response.choices[0].message.content.")
    print("7. tokens      : Word-pieces used for billing & context limits (input + output).\n")


def run_sample_enquiries() -> None:
    """Send realistic real estate enquiries and display replies + token usage."""
    print("=== SAMPLE REAL ESTATE ENQUIRIES (temperature=0.2) ===")
    for i, enquiry in enumerate(SAMPLE_ENQUIRIES, start=1):
        messages = [
            {"role": "system", "content": REAL_ESTATE_SYSTEM_PROMPT},
            {"role": "user", "content": enquiry},
        ]
        result = ask_llm(messages=messages, temperature=0.2)
        print(f"\n[{i}] Customer: {enquiry}")
        print(f"    Assistant ({result['model']}): {result['reply']}")
        if result["usage"]:
            u = result["usage"]
            print(
                f"    Tokens -> prompt: {u['prompt_tokens']}, "
                f"completion: {u['completion_tokens']}, total: {u['total_tokens']}"
            )


def demonstrate_no_memory() -> None:
    """Show that separate API calls do not remember earlier calls unless history is resent."""
    print("\n=== NO MEMORY DEMO (STATELESS API) ===")
    call1 = ask_llm(
        messages=[
            {"role": "system", "content": REAL_ESTATE_SYSTEM_PROMPT},
            {"role": "user", "content": "Hi, my name is Asha and I want a 2BHK flat in Madhapur."},
        ]
    )
    print("Call 1 (Customer introduces herself):", call1["reply"])

    # Separate call WITHOUT previous messages -> model forgets
    call2_without_history = ask_llm(
        messages=[
            {"role": "system", "content": REAL_ESTATE_SYSTEM_PROMPT},
            {"role": "user", "content": "What is my name and which area did I ask for?"},
        ]
    )
    print("Call 2 WITHOUT history:", call2_without_history["reply"])

    # Separate call WITH history -> model appears to remember
    call3_with_history = ask_llm(
        messages=[
            {"role": "system", "content": REAL_ESTATE_SYSTEM_PROMPT},
            {"role": "user", "content": "Hi, my name is Asha and I want a 2BHK flat in Madhapur."},
            {"role": "assistant", "content": call1["reply"]},
            {"role": "user", "content": "What is my name and which area did I ask for?"},
        ]
    )
    print("Call 3 WITH history:", call3_with_history["reply"])


def demonstrate_temperature() -> None:
    """Compare low temperature (consistent) vs higher temperature (more varied)."""
    print("\n=== TEMPERATURE DEMO (0.2 vs 1.0) ===")
    print("Note: Lower temperature gives more consistent wording; higher temperature gives")
    print("more varied wording. Temperature does NOT make unverified facts accurate.\n")

    prompt = "Write a short, polite 1-line welcome greeting for a real estate enquiry desk."
    for temp in (0.2, 1.0):
        print(f"--- Temperature = {temp} (2 runs) ---")
        for run in range(1, 3):
            res = ask_llm(
                messages=[
                    {"role": "system", "content": REAL_ESTATE_SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                temperature=temp,
            )
            print(f"  Run {run}: {res['reply']}")


def demonstrate_error_handling() -> None:
    """Show readable error messages when model name or API key is invalid."""
    print("\n=== ERROR HANDLING DEMO ===")
    bad_model = ask_llm(
        messages=[{"role": "user", "content": "Hello"}],
        model="invalid/nonexistent-model-xyz",
    )
    print("Invalid model test ->", bad_model["reply"])

    bad_key_client = create_openai_client(api_key="invalid_test_key")
    bad_auth = ask_llm(
        messages=[{"role": "user", "content": "Hello"}],
        client=bad_key_client,
    )
    print("Invalid key test   ->", bad_auth["reply"])


if __name__ == "__main__":
    explain_api_concepts()
    run_sample_enquiries()
    demonstrate_no_memory()
    demonstrate_temperature()
    demonstrate_error_handling()
