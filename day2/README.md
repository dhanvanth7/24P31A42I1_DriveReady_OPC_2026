# Day 2 — Prompts, Memory, and the Python Agents Need

## 1. What the Lesson Teaches
- **Messages & roles:** Every conversation list uses `system` (instructions), `user` (customer), and `assistant` (earlier replies).
- **4-part System Prompt:** **Role** (who it is), **Facts** (verified info), **Rules** (safety boundaries), and **Format** (length and tone).
- **Few-shot examples:** Giving 2–5 example input/output turns locks in consistent formatting.
- **JSON output:** Asking for JSON and parsing with `json.loads()` turns chat messages into structured data your code can validate.
- **Memory by hand + trimming:** Appending turns to history and keeping the system prompt + last N messages per customer.
- **Python essentials for agents:** Dictionaries (`dict.get()`), JSON (`dumps`/`loads`), type hints + docstrings, `@decorators`, and `try / except`.

---

## 2. How This Applies to Our Real Estate Business
Real estate conversations span multiple turns—for example, a buyer first says *"I'm looking for a flat"*, then shares their preferred area (`Kondapur`) and budget (`75 lakhs`).  
By separating `conversation_id`s, Customer A (buyer) and Customer B (seller) never leak into each other's chats, and messy messages can be extracted into a validated `LeadRecord` without forcing every field to be filled upfront.

---

## 3. What Was Implemented
- `src/prompts.py` — 4-part `REAL_ESTATE_ASSISTANT_PROMPT`, real estate `TASK_TEMPLATES`, few-shot classifier examples, and good-vs-bad prompt instruction comparisons.
- `src/models.py` — `LeadRecord` Pydantic model covering all real estate lead fields (keeping unknown fields optional/empty and rejecting invalid categories).
- `src/memory.py` — `ConversationStore` maintaining isolated, trimmed message histories per `conversation_id`.
- `Day2/day2_chatbot.py` — Multi-turn real estate chatbot with `@log_call`, service lookup, few-shot classification, JSON lead extraction (`json.loads` + Pydantic), and isolated multi-customer demo.
- `tests/test_day2.py` — Tests for partial leads, invalid values, empty inputs, history trimming, customer isolation, unrelated questions, and JSON extraction.

---

## 4. Files Created or Changed
- [src/prompts.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/src/prompts.py)
- [src/models.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/src/models.py)
- [src/memory.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/src/memory.py)
- [Day2/day2_chatbot.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/Day2/day2_chatbot.py)
- [tests/test_day2.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/tests/test_day2.py)
- [Day2/README.md](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/Day2/README.md)

---

## 5. How the Code Works (Simple Steps)
1. `ConversationStore` creates a separate list starting with `REAL_ESTATE_ASSISTANT_PROMPT` for each `conversation_id`.
2. When a customer sends a message, `RealEstateChatbot.chat()` fetches `[system] + last N messages`, appends the user turn, and calls `ask_llm()`.
3. The assistant's reply is appended back to that customer's history only.
4. `extract_lead_json()` prompts the LLM for JSON only, parses it inside `try/except`, and validates it with `LeadRecord`.

---

## 6. How to Install or Update Dependencies
```powershell
.venv\Scripts\activate
pip install -r requirements.txt
```

---

## 7. How to Run Day 2
```powershell
.venv\Scripts\python.exe Day2/day2_chatbot.py
```

---

## 8. How to Test Day 2
```powershell
.venv\Scripts\python.exe -m pytest tests/test_day2.py -v
```

---

## 9. Expected Output
- Good vs bad prompt examples printed clearly.
- `@log_call` logs `describe_service` lookups safely without crashing on unknown categories.
- Customer A (`conv_buyer_01`) remembers `"Rohan"`, `"Kondapur"`, and `"75 lakhs"` across turns and does not see Customer B (`conv_seller_02` / `"Meera"`).
- Messy buyer text extracts cleanly into a `LeadRecord` JSON dictionary with missing fields empty.

### Recorded Test Results (2026-12-02)
- `Day2/day2_chatbot.py`: **Exited 0**. Buyer A remembered name/area/budget across turns; Seller B stayed isolated; `LeadRecord` extracted `Rohan`, `buyer`, `buy`, `flat`, `Kondapur`, `75 lakhs`, `2BHK`.
- `pytest tests/test_day2.py -v`: **4 passed** (`test_lead_record_allows_partial_details_and_rejects_invalid_category`, `test_conversation_store_isolates_customers_and_trims_history`, `test_empty_and_invalid_inputs`, `test_live_multi_turn_isolation_and_unrelated_question`).

---

## 10. Sample Data vs Owner Input Still Needed
- **Sample Data:** `SERVICE_CATEGORIES` descriptions and sample personas (`Rohan / Kondapur`, `Meera / Shamshabad`, `Kiran / Shadnagar`).
- **Owner Input Needed:** Confirmed list of services offered (e.g., whether rentals/commercial are supported), real service areas, and lead follow-up workflows.
