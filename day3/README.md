# Day 3 — Your First Agent and LangChain

## 1. What the Lesson Teaches
- **Chatbot vs Agent:** A chatbot only answers with text; an agent is given a goal and can choose tools in a loop (**Think → Act → Observe → Repeat / ReAct**) until done.
- **Four parts of an agent:**
  1. **Brain:** The LLM (`openai/gpt-oss-120b` via `ChatGroq`).
  2. **Instructions:** System prompt setting rules and limits.
  3. **Tools:** Python functions the agent is allowed to call.
  4. **Memory:** Conversation history passed to the model.
- **Three levels of AI:** Traditional code (fixed steps) → Generative AI (one LLM call for text) → Agentic AI (decides steps using tools). Always pick the simplest option that works.
- **LangChain basics:** `ChatPromptTemplate`, `MessagesPlaceholder`, `StrOutputParser`, `prompt | llm | parser`, and `create_agent`.
- **Regression testing:** Keep real questions in `tests.csv` with `must_include` checks and re-run after every prompt change.

---

## 2. How This Applies to Our Real Estate Business
- **Plain Python:** Exact arithmetic like `calculate_price_per_sqft(total_price_inr, area_sqft)`—never let an LLM do raw division.
- **One LLM call:** Summarising a messy customer note into one clean line.
- **Agent:** Handling open-ended enquiries like *"I need a flat near my workplace."* The agent uses `check_supported_services` when helpful and asks for area, budget, and size without inventing fake property listings.

---

## 3. What Was Implemented
- `Day3/day3_agent.py` — Connects LangChain (`ChatGroq`) to Groq, demonstrates the 4 agent parts, shows Plain Python vs One LLM Call vs Agent, builds `create_agent` with a safe scope tool (`check_supported_services`), and runs `tests.csv` evaluations.
- `Day3/tests.csv` — 5 real estate evaluation questions checking missing-details handling, no fake listings, legal title disclaimer, and visit request behaviour.
- `tests/test_day3.py` — Automated tests verifying math validation, safe tool execution, live agent follow-up questions, and >=80% CSV eval pass rate.

---

## 4. Files Created or Changed
- [Day3/day3_agent.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/Day3/day3_agent.py)
- [Day3/tests.csv](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/Day3/tests.csv)
- [tests/test_day3.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/tests/test_day3.py)
- [Day3/README.md](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/Day3/README.md)

---

## 5. How the Code Works (Simple Steps)
1. Reads `GROQ_API_KEY` and `LLM_MODEL` from `.env` via `src/config.py`.
2. `build_chain()` joins `ChatPromptTemplate` + `ChatGroq` + `StrOutputParser` with `|`.
3. `build_enquiry_agent()` uses `create_agent(model=llm, tools=[check_supported_services], system_prompt=...)`.
4. `run_csv_evals()` runs every question in `Day3/tests.csv` and prints `PASS`/`FAIL` and the overall pass rate.

---

## 6. How to Install or Update Dependencies
```powershell
.venv\Scripts\activate
pip install -r requirements.txt
```

---

## 7. How to Run Day 3
```powershell
.venv\Scripts\python.exe Day3/day3_agent.py
```

---

## 8. How to Test Day 3
```powershell
.venv\Scripts\python.exe -m pytest tests/test_day3.py -v
```

---

## 9. Expected Output
- Summary of the 4 parts of an agent.
- Exact sq ft calculation (`5000.0 per sq ft`), 1-line LLM summary, and polite agent reply asking for missing flat location/budget/size.
- 5/5 (100%) or >=80% pass rate on `Day3/tests.csv`.

### Recorded Test Results (2026-12-02)
- First run before prompt refinement scored **3/5 (60%)** because the chain didn't explicitly state no live database was connected when asked about 3BHK villas, and `tests.csv` checked `cannot` while the model used `can’t`.
- After adding explicit live-database and legal-disclaimer rules to `REAL_ESTATE_CHAIN_PROMPT` (and `can't|can’t` to `tests.csv`):
  - `Day3/day3_agent.py`: **5/5 passed (100%)**.
  - `pytest tests/test_day3.py -v`: **3 passed**.

---

## 10. Sample Data vs Owner Input Still Needed
- **Sample Data:** `SUPPORTED_SERVICES` text and `Day3/tests.csv` sample customer questions.
- **Owner Input Needed:** Confirmed service list, real property listings (connected starting in Day 4 as sample data until owner supplies verified listings), and official disclaimers.
