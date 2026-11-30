# ============================================================
# DAY 6 - Task 6: LangGraph Workflows, Planning & Routing
# Author: 24P31A42I1 | DriveReady OPC 2026
# Description: Implements a LangGraph-based multi-node
#              workflow for a bakery assistant. Features:
#              - TypedDict state schema
#              - Pydantic structured intent classifier
#              - Dedicated FAQ and Order specialist agents
#              - Conditional routing via graph edges
#              - Streaming execution and Mermaid visualization
#              - Text-based fallback prompt classifier
# ============================================================

!pip install -qU langchain langchain-groq langgraph langchain-core

import os
from typing import Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field
from google.colab import userdata

from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langgraph.graph import StateGraph, START, END
from langchain.agents import create_agent
from IPython.display import Image, display

# ==============================================================================
# 1. SETUP & MODEL INITIALIZATION
# ==============================================================================

# Fetch Groq API Key from Google Colab Secrets
os.environ["GROQ_API_KEY"] = (
    userdata.get("agent1")
    or userdata.get("agent")
    or userdata.get("GROQ_API_KEY")
    or ""
)

if not os.environ["GROQ_API_KEY"]:
    raise ValueError(
        "Groq API key not found in Colab Secrets "
        "(agent1 / GROQ_API_KEY)."
    )

# Initialize ChatGroq LLM with moderate temperature for routing variety
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.3
)

print("LLM initialized successfully!")

# ==============================================================================
# 2. STATE DEFINITION & STRUCTURED CLASSIFIER
# ==============================================================================

# Shared state schema — acts as the workflow's job card
class BakeryState(TypedDict):
    message: str   # Incoming customer query
    intent: str    # Populated by classifier node: "order", "faq", or "other"
    reply: str     # Populated by downstream handler node


# Pydantic schema enforcing strict intent extraction via tool calling
class Intent(BaseModel):
    intent: Literal["order", "faq", "other"] = Field(
        description=(
            "order: customer wants to place a cake order; "
            "faq: customer asks about prices, timings or policies; "
            "other: greetings or unrelated messages"
        )
    )


# Bind the structured output classifier to the LLM
classifier = llm.with_structured_output(Intent)

print("State schema and structured classifier initialized!")

# ==============================================================================
# 3. SPECIALIST AGENT TOOLS
# ==============================================================================

@tool
def search_faq(query: str) -> str:
    """Search for Sweet Crumbs bakery FAQ policies.

    Args:
        query: A customer question about bakery policies.
    """
    return (
        "Delivery is within 5 km for Rs 50, free above Rs 1,000. "
        "Orders need 24h notice."
    )


@tool
def get_price(cake_name: str) -> str:
    """Get the price for a specific Sweet Crumbs cake item.

    Args:
        cake_name: Name of the cake item.
    """
    prices = {
        "plum cake": "Rs 500",
        "chocolate cake": "Rs 650",
        "vanilla cake": "Rs 550",
        "cupcake": "Rs 80 each",
        "brownie": "Rs 60 each"
    }
    return prices.get(
        cake_name.lower().strip(),
        "Price: Contact Sweet Crumbs for details."
    )


@tool
def is_open() -> str:
    """Check the Sweet Crumbs bakery's current opening hours."""
    return (
        "Sweet Crumbs is open Monday to Saturday 9 AM to 8 PM, "
        "Sunday 10 AM to 6 PM."
    )


@tool
def log_order(name: str, item: str, quantity: int, pickup_date: str) -> str:
    """Save a confirmed cake order to the system.

    Args:
        name: Customer's full name.
        item: Cake or item being ordered.
        quantity: Number of items ordered.
        pickup_date: Scheduled pickup or delivery date.
    """
    return (
        f"Order saved successfully for {name}: "
        f"{quantity} x {item} on {pickup_date}!"
    )


# ==============================================================================
# 4. SPECIALIST AGENT DEFINITIONS
# ==============================================================================

# FAQ Specialist Agent: handles policy, pricing, and timing questions
FAQ_PROMPT = """
You are the FAQ assistant for Sweet Crumbs Home Bakery.

Use search_faq for bakery policies.
Use get_price for cake prices.
Use is_open for opening hours.

Never invent information.
If information is unavailable, say:
I'll check with the owner.
Keep answers concise and friendly.
"""

# Order Specialist Agent: handles customer ordering workflow
ORDER_PROMPT = """
You are the order assistant for Sweet Crumbs Home Bakery.

Use get_price to calculate prices before confirming orders.

Before saving an order, collect:
1. Customer name
2. Cake item
3. Quantity
4. Pickup date

Do not save incomplete orders.
Use log_order only after collecting all required details.
Confirm the order total and pickup date with the customer.
Confirm the order after successful saving.
"""

# Create dedicated agents with scoped tool permissions
faq_agent = create_agent(
    model=llm,
    tools=[search_faq, get_price, is_open],
    system_prompt=FAQ_PROMPT
)

order_agent = create_agent(
    model=llm,
    tools=[get_price, log_order],
    system_prompt=ORDER_PROMPT
)

print("Specialist agents (FAQ Agent and Order Agent) created successfully!")

# ==============================================================================
# 5. LANGGRAPH NODES & ROUTING LOGIC
# ==============================================================================

def classify(state: BakeryState) -> dict:
    """Node 1: Classify the customer's intent using structured output."""
    result = classifier.invoke(state["message"])
    return {"intent": result.intent}


def ask_agent(agent, message: str) -> str:
    """Helper to invoke a specialist agent with a single message."""
    result = agent.invoke({
        "messages": [{"role": "user", "content": message}]
    })
    return result["messages"][-1].content


def answer_faq(state: BakeryState) -> dict:
    """Node 2: Route to FAQ Specialist Agent for policy questions."""
    response = ask_agent(faq_agent, state["message"])
    return {"reply": response}


def take_order(state: BakeryState) -> dict:
    """Node 3: Route to Order Specialist Agent for order placement."""
    response = ask_agent(order_agent, state["message"])
    return {"reply": response}


def other(state: BakeryState) -> dict:
    """Node 4: Fallback handler for greetings and unrelated messages."""
    return {
        "reply": (
            "Hello from Sweet Crumbs! "
            "I can help with cakes, prices, orders "
            "and bakery policies."
        )
    }


def route(state: BakeryState) -> str:
    """Conditional routing function: reads intent from shared state."""
    return state["intent"]


# ==============================================================================
# 6. WORKFLOW GRAPH ASSEMBLY & COMPILATION
# ==============================================================================

builder = StateGraph(BakeryState)

# Register all processing nodes
builder.add_node("classify", classify)
builder.add_node("faq", answer_faq)
builder.add_node("order", take_order)
builder.add_node("other", other)

# Entry edge: START always routes to classifier first
builder.add_edge(START, "classify")

# Conditional edges: classifier result determines the downstream handler
builder.add_conditional_edges(
    "classify",
    route,
    {
        "order": "order",
        "faq": "faq",
        "other": "other"
    }
)

# Terminal edges: all specialist nodes route to END
builder.add_edge("faq", END)
builder.add_edge("order", END)
builder.add_edge("other", END)

# Compile the graph into a runnable workflow
graph = builder.compile()

print("LangGraph workflow compiled successfully!")

# Visualize the compiled graph (Mermaid diagram)
try:
    display(Image(graph.get_graph().draw_mermaid_png()))
except Exception:
    print("\nMermaid ASCII Graph:")
    print(graph.get_graph().draw_mermaid())


# ==============================================================================
# 7. STREAMING EXECUTION DEMO
# ==============================================================================

test_messages = [
    "What are your bakery opening hours?",
    "I want to order 2 eggless plum cakes for Saturday.",
    "Hello, good morning!"
]

stream_log = []

for msg in test_messages:
    print("\n" + "=" * 50)
    print("CUSTOMER:", msg)
    print("=" * 50)

    for step in graph.stream(
        {"message": msg},
        stream_mode="updates"
    ):
        print("GRAPH UPDATE:", step)
        stream_log.append({
            "customer_message": msg,
            "graph_update": step
        })

print(f"\nAll workflow tests completed!")
print(f"Total graph step updates logged: {len(stream_log)}")


# ==============================================================================
# 8. TEXT-BASED PROMPT CLASSIFIER (ALTERNATIVE APPROACH)
# ==============================================================================

def classify_message(message: str) -> str:
    """Prompt-based text classifier as an alternative to structured output.

    Uses plain text LLM response instead of Pydantic schema.
    """
    response = llm.invoke([
        {
            "role": "system",
            "content": """
            Classify the customer message into exactly ONE category.

            order = customer wants to place or modify an order.
            faq = customer asks about prices, timings or bakery policies.
            other = greetings or unrelated messages.

            Return ONLY one word: order, faq, or other.
            """
        },
        {
            "role": "user",
            "content": message
        }
    ])

    intent = response.content.strip().lower()

    if "order" in intent:
        return "order"
    elif "faq" in intent:
        return "faq"
    else:
        return "other"


print("\n========== TEXT-BASED CLASSIFIER DEMO ==========")
for msg in test_messages:
    intent = classify_message(msg)
    print(f"  '{msg}' -> Intent: {intent}")
