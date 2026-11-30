# DriveReady OPC 2026 — AI Car Showroom Assistant
**Roll Number:** 24P31A42I1

A 6-day progressive AI agent project building a DriveReady Car Showroom Assistant
using Groq, LangChain, LangGraph, ChromaDB, and Google Sheets.

---

## Project Structure

| Day | Topic | Description |
|-----|-------|-------------|
| Day 1 | Basic LLM Call | Single-turn assistant using Groq + OpenAI SDK |
| Day 2 | Multi-turn Chat | Conversation history, error handling & car catalogue |
| Day 3 | LangChain + Testing | Prompt templates, CSV test cases & pass rate evaluation |
| Day 4 | Tools + Pydantic | Structured tools, Pydantic validation & Google Sheets integration |
| Day 5 | Memory + RAG | LangGraph checkpointer memory, ChromaDB vector search & multi-tenant isolation |
| Day 6 | Workflows + Routing | LangGraph state machine with specialist agents & conditional routing |

---

## Setup

1. Add your Groq API key to Google Colab Secrets as `agent1`.
2. Run each `taskN.py` in its respective day folder inside Google Colab.
3. For Day 4 & 5, authenticate your Google account when prompted for Sheets access.

---

## Modifications from Source

- Added author identifier (`24P31A42I1`) to all file headers
- Added docstrings to all functions
- Improved inline comments and section headers
- Added a 5th car (`kia seltos`) to the Day 2 catalogue
- Improved exit messages to include the showroom brand name
- Added input validation and empty input handling in chat loops
- Improved pass/fail reporting with emoji indicators (Day 5)
- Added `vanilla cake` and `brownie` to Day 6 bakery price list
- Renamed Google Sheet to `DriveReady Car Showroom Enquiries`

---

## Technologies Used

- [Groq](https://groq.com/) — LLM inference
- [LangChain](https://langchain.com/) — Chains, prompts, and tools
- [LangGraph](https://langchain-ai.github.io/langgraph/) — Stateful agent workflows
- [ChromaDB](https://www.trychroma.com/) — Vector store for RAG
- [Google Sheets](https://sheets.google.com/) — Customer enquiry logging
- [Pydantic](https://docs.pydantic.dev/) — Data validation
