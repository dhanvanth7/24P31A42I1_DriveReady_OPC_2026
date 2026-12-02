# Day 1 — How LLMs Work and Your First API Call

## 1. What the Lesson Teaches
- **Why AI is accessible now:** You do not train your own model; you send requests to ready-made models hosted behind an API.
- **What an LLM does:** It predicts the next piece of text (token) one step at a time in a loop.
- **Tokens:** Words and word pieces used to measure cost and context limits (roughly 1 token ≈ ¾ of an English word).
- **Temperature:** A setting controlling how consistent (`0.0–0.3`) or varied (`1.0+`) wording is. Lower temperature does not make unknown facts accurate—it only makes the output more repeatable.
- **No memory (stateless):** Every API call starts fresh. The model only knows what you send in the `messages` list for that call.
- **Context window:** One shared token budget holding system instructions, history, context documents, and the reply.
- **Hallucination & the fix:** Models generate plausible-sounding text, not verified truth. Give real facts and strict rules to say when confirmation is needed.

---

## 2. How This Applies to Our Real Estate Business
Customers message with incomplete enquiries such as *"I am looking for a 2BHK apartment within my budget"* or *"I want to sell my independent house"*.  
Instead of guessing prices, availability, or legal status, our Day 1 real estate assistant:
- Greets the customer politely.
- Asks for missing details (location, budget, property type, size/bedrooms, preferred visit time).
- Never invents company details, listings, prices, approvals, or guarantees.

---

## 3. What Was Implemented
- `src/config.py` — Loads `GROQ_API_KEY` and `LLM_MODEL` safely from `.env` without displaying secrets.
- `src/llm_client.py` — Connects to the Groq OpenAI-compatible API and handles missing keys, invalid model names (`404`), bad API keys (`401`), rate limits (`429`), timeouts, and connection errors.
- `Day1/day1_assistant.py` — Runs the 5 sample real estate enquiries, prints token usage, demonstrates stateless memory vs sending history, compares temperature `0.2` vs `1.0`, and demos API error handling.
- `tests/test_day1.py` — Automated unit tests (mocked error cases) and live API tests.

---

## 4. Files Created or Changed
- [src/config.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/src/config.py)
- [src/llm_client.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/src/llm_client.py)
- [Day1/day1_assistant.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/Day1/day1_assistant.py)
- [tests/test_day1.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/tests/test_day1.py)
- [Day1/README.md](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/Day1/README.md)

---

## 5. How the Code Works (Simple Steps)
1. `src/config.py` loads `GROQ_API_KEY` and `LLM_MODEL` (`openai/gpt-oss-120b`) from `.env`.
2. `create_openai_client()` configures the `OpenAI` client with `base_url="https://api.groq.com/openai/v1"`.
3. `ask_llm()` builds a `messages` list (`system` rules + `user` question) and calls `client.chat.completions.create(...)`.
4. The Groq server runs the model and returns JSON with `choices[0].message.content` and `usage` token counts.
5. `try / except` catches API errors (`401`, `404`, `429`, timeouts, network errors) and returns readable messages.

---

## 6. How to Install or Update Dependencies
```powershell
.venv\Scripts\activate
pip install -r requirements.txt
```

---

## 7. How to Run Day 1
```powershell
.venv\Scripts\python.exe Day1/day1_assistant.py
```

---

## 8. How to Test Day 1
```powershell
.venv\Scripts\python.exe -m pytest tests/test_day1.py -v
```

---

## 9. Expected Output
- Explanation of `model`, `system`, `user`, `messages`, request flow, `response`, and `tokens`.
- Polite follow-up questions for all 5 sample real estate enquiries (asking for city/area, budget, size, or preferred visit time instead of guessing).
- Token counts printed (`prompt_tokens`, `completion_tokens`, `total_tokens`).
- Call 2 without history forgets `"Asha"`; Call 3 with history remembers `"Asha"` and `"Madhapur"`.
- Clean messages for invalid model (`404`) and invalid key (`401`).

### Recorded Test Results (2026-12-02)
- `Day1/day1_assistant.py`: **Exited 0**. All 5 enquiries returned grounded follow-up questions (~359–385 total tokens per call). Stateless demo confirmed Call 2 forgot Asha while Call 3 remembered Asha & Madhapur. Error demos caught `404` and `401`.
- `pytest tests/test_day1.py -v`: **6 passed** (`test_missing_api_key_handled`, `test_rate_limit_handled`, `test_timeout_handled`, `test_connection_error_handled`, `test_auth_and_model_errors_handled`, `test_live_day1_enquiries_and_stateless_memory`).

### Known Limitations
- Day 1 has no persistent conversation loop or verified property database yet (added in Days 2–4).

---

## 10. Sample Data vs Owner Input Still Needed
- **Sample Data:** The 5 customer enquiry strings and `"Asha / Madhapur"` memory test example are fictional test prompts.
- **Owner Input Needed:** Real company name, office address, service areas, verified property listings, and business rules.
