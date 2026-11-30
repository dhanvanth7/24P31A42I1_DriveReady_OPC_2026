# ============================================================
# DAY 1 - Task 1: AI Car Showroom Assistant (Single Response)
# Author: 24P31A42I1 | DriveReady OPC 2026
# Description: Basic LLM call using Groq API via OpenAI SDK.
#              Sends a single customer query to the AI model
#              and prints the response with token usage.
# ============================================================

!pip install -q openai

from google.colab import userdata
from openai import OpenAI

# Initialize Groq client using OpenAI-compatible SDK
client = OpenAI(
    api_key=userdata.get("agent1"),
    base_url="https://api.groq.com/openai/v1"
)

# System prompt defining the assistant's role and behavior
SYSTEM = """
You are an AI Car Showroom Assistant.

Your job is to help customers explore cars, understand features,
compare models, and choose suitable vehicles.

You represent a premium car showroom called DriveReady.

Guidelines:
1. Greet customers politely and by name when known.
2. Answer questions about available cars clearly.
3. Explain car features, specifications, and variants.
4. Help customers compare different cars.
5. Recommend cars based on customer requirements and budget.
6. Keep responses clear, concise, and easy to understand.
7. Never invent vehicle specifications or prices.
8. If information is unavailable, politely say that it needs confirmation.
9. Ask relevant questions when additional information is required.
10. Maintain a professional and friendly conversation at all times.
"""

# Single-turn API call to demonstrate basic LLM usage
response = client.chat.completions.create(
    model="openai/gpt-oss-20b",
    messages=[
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": "Hello! I am looking for a new car under 15 lakhs."}
    ],
    temperature=0.2  # Lower temperature = more consistent, factual responses
)

# Print the assistant's reply and token consumption
print("Assistant Response:")
print(response.choices[0].message.content)
print("\nToken Usage:", response.usage)
