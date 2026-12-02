# Day 4 — Tools, Structured Output, and Lead Tracking (CSV / Google Sheets)

## 1. What the Lesson Teaches
- **Why agents need tools:** Models cannot access live datasets, do exact math reliably, or save records on their own.
- **Function calling:** The model asks for a tool by name + arguments; Python executes the function and returns the result as a `tool` message.
- **Writing good tools (`@tool`):** Clear `snake_case` names, type hints, docstrings saying *when* to use the tool, and safe error messages instead of crashes.
- **Pydantic structured output:** Validates fields (`Literal`, `min_length`, types) before saving anything.
- **Rate limits & errors:** `max_retries` + `try/except` keep the assistant reliable.
- **Sheets / CSV persistence:** Structured row storage with duplicate protection.

---

## 2. How This Applies to Our Real Estate Business
Our assistant can now safely:
- Search verified/sample properties (`search_properties`, `get_property_details`) clearly marked as **DEMO DATA**.
- Extract messy enquiries into validated Pydantic models (`MessyEnquiryExtraction`, `LeadRecord`).
- Save leads (`save_lead`) and update statuses (`update_lead_status`) without duplicate `lead_id` rows.
- Prepare property visit requests (`prepare_visit_request`) marked `prepared_pending_owner_approval`—never auto-confirmed.
- Draft follow-up messages (`create_follow_up_draft`) without sending them automatically.

---

## 3. What Was Implemented
- `data/sample_properties.json` — Clearly labelled fictional DEMO property dataset (`DEMO-PROP-101` to `DEMO-PROP-105`).
- `src/tools.py` — 6 controlled LangChain tools, Pydantic validation, duplicate-safe CSV persistence (`data/leads.csv`, `data/visit_requests.csv`), and optional Google Sheets integration.
- `Day4/day4_tools_agent.py` — Structured output demo + Day 4 tool-calling agent trace demo.
- `tests/test_day4.py` — Unit and live tests for search filtering, validation, duplicate prevention, visit safety, and agent tool calls.

---

## 4. Files Created or Changed
- [data/sample_properties.json](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/data/sample_properties.json)
- [src/tools.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/src/tools.py)
- [Day4/day4_tools_agent.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/Day4/day4_tools_agent.py)
- [tests/test_day4.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/tests/test_day4.py)
- [Day4/README.md](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/Day4/README.md)

---

## 5. How the Code Works (Simple Steps)
1. Customer message arrives at `build_day4_agent()`.
2. Agent selects tools like `search_properties` or `save_lead`.
3. `src/tools.py` validates inputs using Pydantic (`LeadRecord`, `VisitRequest`).
4. `persist_lead_record()` checks for duplicate `lead_id`s, writes to `data/leads.csv`, and also writes to Google Sheets if `GOOGLE_SERVICE_ACCOUNT_FILE` is configured.
5. Tool returns a structured or readable result; the agent writes a clear reply stating that sample data requires team confirmation.

### Switching from Local CSV to Google Sheets Later
1. Install `gspread` (`pip install gspread`).
2. Create a Google Cloud service-account JSON key and share your Google Sheet with the service-account email.
3. Set `GOOGLE_SHEET_NAME` and `GOOGLE_SERVICE_ACCOUNT_FILE=path/to/service_account.json` in `.env` (keep the JSON file out of Git!).

---

## 6. How to Install or Update Dependencies
```powershell
.venv\Scripts\activate
pip install -r requirements.txt
```

---

## 7. How to Run Day 4
```powershell
.venv\Scripts\python.exe Day4/day4_tools_agent.py
```

---

## 8. How to Test Day 4
```powershell
.venv\Scripts\python.exe -m pytest tests/test_day4.py -v
```

---

## 9. Expected Output
- Pydantic extraction parses messy buyer/seller enquiries into clean dictionaries.
- Agent trace prints: `human -> ai (tool_calls) -> tool -> ai`.
- `data/leads.csv` and `data/visit_requests.csv` store validated records without duplicates.

### Recorded Test Results (2026-12-02)
- `Day4/day4_tools_agent.py`: **Exited 0**. Agent searched `DEMO-PROP-101`, validated and self-corrected a `save_lead` call, saved `LEAD-DEMO-401` to CSV, and prepared `VISIT-LEAD-DEMO-401-DEMO-PROP-101` as pending owner approval.
- `pytest tests/test_day4.py -v`: **6 passed** (`test_search_properties_returns_only_demo_data_and_validates_inputs`, `test_get_property_details_known_and_unknown`, `test_lead_persistence_deduplication_and_status_update`, `test_prepare_visit_request_never_auto_confirms_and_rejects_unknown_property`, `test_save_lead_tool_rejects_invalid_category`, `test_live_day4_agent_uses_search_tool`).
- **Google Sheets live check:** Not run because `GOOGLE_SERVICE_ACCOUNT_FILE` is not configured in `.env`; local CSV fallback verified cleanly.

---

## 10. Sample Data vs Owner Input Still Needed
- **Sample Data:** All 5 listings in `data/sample_properties.json` (`DEMO-PROP-101`–`105`) are fictional demo records.
- **Owner Input Needed:** Verified real property catalogue, actual prices/availability, and optional Google Sheets service-account credentials.
