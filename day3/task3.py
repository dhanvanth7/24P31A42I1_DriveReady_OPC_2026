# ============================================================
# DAY 3 - Task 3: LangChain Chain, Prompt Testing & Evaluation
# Author: 24P31A42I1 | DriveReady OPC 2026
# Description: LangChain-based showroom assistant with prompt
#              templates, CSV-based test cases, pass rate
#              evaluation, temperature comparison, and an
#              interactive multi-turn chat.
# ============================================================

!pip install -qU langchain langchain-groq

import os
import csv
import json
import functools

from google.colab import userdata
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser

# ==================================================
# 1. SETUP: API KEY & CAR SHOWROOM CATALOGUE
# ==================================================

os.environ["GROQ_API_KEY"] = userdata.get("agent1")

MODEL = "openai/gpt-oss-20b"

# Extended car catalogue for DriveReady showroom
CARS = {
    "tata nexon": {
        "price": "₹8–15 lakh",
        "fuel": ["Petrol", "Diesel", "Electric"],
        "type": "SUV"
    },
    "hyundai creta": {
        "price": "₹11–20 lakh",
        "fuel": ["Petrol", "Diesel"],
        "type": "SUV"
    },
    "maruti suzuki swift": {
        "price": "₹6–9 lakh",
        "fuel": ["Petrol"],
        "type": "Hatchback"
    },
    "mahindra thar": {
        "price": "₹11–18 lakh",
        "fuel": ["Petrol", "Diesel"],
        "type": "SUV"
    }
}

# System prompt template using LangChain placeholders
SYSTEM = """
ROLE:
You are a friendly and professional AI assistant
for DriveReady Car Showroom.

FACTS:
Available car catalogue: {car_catalogue}

RULES:
1. Help customers explore available cars.
2. Explain prices, fuel types and vehicle types accurately.
3. Recommend cars based on customer requirements and budget.
4. Compare available models clearly.
5. Never invent prices or specifications.
6. If a car is unavailable, ask the customer to
   confirm with the showroom.
7. Remember the customer's name and requirements.
8. Respond in English or Telugu based on the customer.

{extra_rule}

FORMAT:
Keep responses short, clear and friendly.
"""

# ==================================================
# 2. CREATE LANGCHAIN CHAIN FACTORY
# ==================================================

def create_chain(temperature: float, extra_rule: str = "") -> object:
    """Build a LangChain chain with the given temperature and optional extra rule."""
    llm = ChatGroq(
        model=MODEL,
        temperature=temperature,
        max_retries=2
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM),
        MessagesPlaceholder("history"),
        ("human", "{question}")
    ])

    # Inject static values into the prompt at chain creation time
    prompt = prompt.partial(
        car_catalogue=json.dumps(CARS, ensure_ascii=False),
        extra_rule=extra_rule
    )

    return prompt | llm | StrOutputParser()


# ==================================================
# 3. CREATE TEST CASES -> tests.csv
# ==================================================

TEST_CASES = [
    ["What is the price of Tata Nexon?", "8–15"],
    ["Tell me about Hyundai Creta.", "creta"],
    ["Which car is an electric SUV?", "nexon"],
    ["What is the price of Maruti Swift?", "6–9"],
    ["Tell me about Mahindra Thar.", "thar"],
    ["Which cars have diesel fuel?", "diesel"],
    ["Which car is a hatchback?", "swift"],
    ["Do you have a BMW?", "showroom"],
    ["What fuel types are available in Tata Nexon?", "electric"],
    ["What type of vehicle is Hyundai Creta?", "SUV"]
]

with open("tests.csv", "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(["question", "must_include"])
    writer.writerows(TEST_CASES)

print("tests.csv created successfully.")


# ==================================================
# 4. RUN TESTS AND CALCULATE PASS RATE
# ==================================================

def run_tests(chain) -> float:
    """Run all test cases and return the pass rate as a percentage."""
    passed = 0
    total = 0

    with open("tests.csv", "r", encoding="utf-8") as file:
        tests = csv.DictReader(file)

        for test in tests:
            total += 1

            try:
                answer = chain.invoke({
                    "history": [],
                    "question": test["question"]
                })

                expected = test["must_include"].lower()
                success = expected in answer.lower()

                if success:
                    passed += 1

                status = "PASS" if success else "FAIL"
                print(f"{status} | {test['question']} -> {answer[:100]}")

            except Exception as error:
                print("ERROR:", error)

    rate = (passed / total) * 100 if total else 0
    print(f"\nPass rate: {passed}/{total} = {rate:.0f}%")
    return rate


# ==================================================
# 5. BASELINE TEST (temperature=0.2)
# ==================================================

print("\n========== BASELINE TEST ==========")
chain = create_chain(0.2)
baseline_rate = run_tests(chain)


# ==================================================
# 6. IMPROVED PROMPT TEST
# ==================================================

print("\n========== IMPROVED PROMPT TEST ==========")

IMPROVEMENT = """
IMPORTANT:
When a requested car is not in the catalogue,
clearly include the exact phrase
'confirm with the showroom'.
"""

improved_chain = create_chain(temperature=0.2, extra_rule=IMPROVEMENT)
improved_rate = run_tests(improved_chain)

print("\n========== IMPROVEMENT COMPARISON ==========")
print(f"Before improvement: {baseline_rate:.0f}%")
print(f"After improvement:  {improved_rate:.0f}%")

if improved_rate > baseline_rate:
    print("Result: Pass rate increased. ✓")
elif improved_rate < baseline_rate:
    print("Result: Pass rate decreased. ✗")
else:
    print("Result: Pass rate remained the same.")


# ==================================================
# 7. TEMPERATURE COMPARISON (1.0 vs 0.2)
# ==================================================

print("\n========== TEMPERATURE 1.0 - RUN 1 ==========")
creative_chain = create_chain(temperature=1.0, extra_rule=IMPROVEMENT)
temperature_run1 = run_tests(creative_chain)

print("\n========== TEMPERATURE 1.0 - RUN 2 ==========")
temperature_run2 = run_tests(creative_chain)

print("\n========== TEMPERATURE COMPARISON ==========")
print(f"Run 1: {temperature_run1:.0f}%")
print(f"Run 2: {temperature_run2:.0f}%")
print(f"Variance: {abs(temperature_run1 - temperature_run2):.0f}% (higher = less consistent)")


# ==================================================
# 8. AGENT CLASSIFICATION EXERCISE
# ==================================================

JOBS = {
    "Calculate the total car price with a fixed discount":
        "Plain code",
    "Explain the features of Tata Nexon":
        "One LLM call",
    "Understand customer requirements, look up multiple cars, compare them and recommend a suitable car":
        "Agent"
}

print("\n========== AGENT OR NOT? ==========")
for job, category in JOBS.items():
    print(f"  [{category}] {job}")


# ==================================================
# 9. INTERACTIVE CAR SHOWROOM CHAT
# ==================================================

print("\n========== DriveReady CAR SHOWROOM ASSISTANT ==========")
print("Type 'exit', 'bye', or 'quit' to end the session.\n")

history = []
chat_chain = create_chain(temperature=0.2, extra_rule=IMPROVEMENT)

while True:
    user_text = input("\nYou: ").strip()

    if not user_text:
        continue

    if user_text.lower() in ("exit", "bye", "quit"):
        print("Bot: Thank you for visiting DriveReady! Drive safe!")
        break

    try:
        answer = chat_chain.invoke({
            "history": history,
            "question": user_text
        })

        history.extend([
            ("human", user_text),
            ("ai", answer)
        ])

        print("Bot:", answer)

    except Exception as error:
        print("Error:", error)
