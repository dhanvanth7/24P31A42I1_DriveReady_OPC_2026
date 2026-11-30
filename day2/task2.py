# ============================================================
# DAY 2 - Task 2: Multi-turn Car Showroom Chatbot
# Author: 24P31A42I1 | DriveReady OPC 2026
# Description: Implements a multi-turn conversation with
#              message history, error handling, and a car
#              catalogue using the Groq API via OpenAI SDK.
# ============================================================

import json
import functools

from google.colab import userdata
from openai import OpenAI, RateLimitError, AuthenticationError, APIConnectionError

# Initialize client
client = OpenAI(
    api_key=userdata.get("agent1"),
    base_url="https://api.groq.com/openai/v1"
)

MODEL = "openai/gpt-oss-20b"

# Car catalogue with pricing and fuel information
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
    },
    "kia seltos": {
        "price": "₹11–20 lakh",
        "fuel": ["Petrol", "Diesel"],
        "type": "SUV"
    }
}

# System prompt injected with live car catalogue data
SYSTEM = f"""
ROLE:
You are a friendly and professional AI assistant
for DriveReady Car Showroom.

FACTS:
Available car catalogue:
{json.dumps(CARS, ensure_ascii=False, indent=2)}

RULES:
1. Help customers explore available cars.
2. Explain car features and specifications clearly.
3. Recommend cars based on customer requirements and budget.
4. Help customers compare different models side by side.
5. Never invent prices or specifications not in the catalogue.
6. If information is unavailable, ask the customer
   to confirm with the showroom staff.
7. Remember the customer's name and requirements
   throughout the conversation.

FORMAT:
Keep responses short, clear and friendly.
Respond in English or Telugu based on the customer.
"""


# Decorator for function call logging
def log_call(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        print(f"[LOG] {func.__name__}{args} -> {result!r}")
        return result
    return wrapper


@log_call
def get_car_details(car_name: str) -> dict:
    """Return the available details of a car in the showroom."""
    car = CARS.get(car_name.lower().strip())
    if car is None:
        return {"error": f"{car_name} not found in catalogue."}
    return car


@log_call
def get_car_price(car_name: str) -> str:
    """Return the listed price range of a showroom car."""
    car = CARS.get(car_name.lower().strip())
    if car is None:
        return f"{car_name} is not available in our catalogue."
    return car["price"]


# Conversation history initialised with system prompt
history = [
    {"role": "system", "content": SYSTEM}
]

MAX_TURNS = 10  # Sliding window to prevent context overflow


def chat(user_text: str) -> str:
    """Send user message, get AI response with sliding window history."""
    history.append({
        "role": "user",
        "content": user_text
    })

    # Keep system prompt + last MAX_TURNS messages
    recent = [history[0]] + history[1:][-MAX_TURNS:]

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=recent,
            temperature=0.3
        )

        reply = response.choices[0].message.content

    except RateLimitError:
        reply = "We are currently busy. Please try again in a minute."

    except AuthenticationError:
        reply = "There is an API authentication problem. Please check the API key."

    except APIConnectionError:
        reply = "I cannot connect to the server right now. Please try again."

    history.append({
        "role": "assistant",
        "content": reply
    })

    return reply


# Main chat loop
print("=" * 50)
print("  DriveReady Car Showroom Assistant  ")
print("=" * 50)
print("Type 'exit', 'bye', or 'quit' to stop.\n")

while True:
    user_text = input("You: ").strip()

    if not user_text:
        continue

    if user_text.lower() in ("bye", "exit", "quit"):
        print("Bot: Thank you for visiting DriveReady! Drive safe!")
        break

    print("Bot:", chat(user_text))
    print()
