# Day 8 — An AI Workforce with a Supervisor

## 1. What the Lesson Teaches
- **Design from the owner's problems:** Group real pain points into clear roles—one sentence per role.
- **Role cards:** Document job, permitted tools, reads, writes, owner-approval rules, and "must never do" limits before coding.
- **Shared-state contract:** One clear writer per critical state key (so Marketing can never overwrite verified property facts).
- **Project structure:** `tools -> agents -> team -> app` keeps dependencies one-way and bugs easy to locate.
- **Supervisor pattern:** Hub-and-spokes routing (`supervisor -> specialist -> supervisor -> ... -> FINISH`), combining deterministic code rules first with structured LLM judgement second.
- **Loops & recursion limit:** `completed_steps`, `max_steps`, and LangGraph `recursion_limit` prevent infinite loops.
- **Logging:** Persistent `team.log` recording every hand-off and decision reason (never logging API keys or sensitive PII).

---

## 2. How This Applies to Our Real Estate Business
Our real estate AI workforce has three focused roles under one supervisor:
1. **Marketing Agent:** Drafts listing descriptions and campaign posts using ONLY `verified_property_facts` (no tools; never auto-publishes).
2. **Sales & Support Agent:** Handles buyer/seller/rental/FAQ enquiries using `search_properties`, `get_property_details`, `search_real_estate_knowledge`, `save_lead`, and `prepare_visit_request`. Never confirms a deal or visit on its own.
3. **Operations Agent:** Executes approved visit scheduling and internal follow-up tasks ONLY after `owner_approval` sets `approved=True`.

---

## 3. Role Cards & Shared-State Contract Summary
- **Marketing** (`src/agents.py`): writes `marketing_draft`; reads `verified_property_facts` (read-only); never invents features or publishes without owner approval.
- **Sales & Support** (`src/agents.py`): sole writer of `lead_details`, `property_id`, `verified_property_facts`, `retrieved_sources`, `sales_response_draft`.
- **Operations** (`src/agents.py`): sole writer of `operations_task`; graph topology forces `"operations"` through `owner_approval` (`interrupt()`) first.
- **Supervisor** (`src/team.py`): sole writer of `current_agent` and `step_count`; applies deterministic code rules first, then `SupervisorDecision` (`Literal["sales", "marketing", "operations", "FINISH"]`).

---

## 4. Files Created or Changed
- [src/agents.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/src/agents.py)
- [src/team.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/src/team.py)
- [src/app.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/src/app.py)
- [Day8/day8_workforce.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/Day8/day8_workforce.py)
- [tests/test_day8.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/tests/test_day8.py)
- [Day8/README.md](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/Day8/README.md)

---

## 5. How the Code Works (Simple Steps)
1. Request enters `supervisor_node`.
2. Supervisor checks `step_count <= max_steps`, `error_status`, and deterministic completion rules; otherwise uses `SupervisorDecision` to route to `sales`, `marketing`, `operations`, or `FINISH`.
3. Every specialist returns control back to `supervisor`.
4. Routing `"operations"` ALWAYS goes through `owner_approval` (`interrupt()`). Approval continues to `operations_node`; rejection routes to `decline_node`.
5. Every supervisor decision, approval decision, and operations task is recorded in `team.log`.

---

## 6. How to Install or Update Dependencies
```powershell
.venv\Scripts\activate
pip install -r requirements.txt
```

---

## 7. How to Run Day 8
Run the automated end-to-end demo (4 scenarios):
```powershell
.venv\Scripts\python.exe Day8/day8_workforce.py
```
Or run the interactive VS Code terminal app:
```powershell
.venv\Scripts\python.exe src/app.py
```

---

## 8. How to Test Day 8
```powershell
.venv\Scripts\python.exe -m pytest tests/test_day8.py -v
```

---

## 9. Expected Output
- Role cards and shared-state ownership table printed clearly.
- Scenario 1 (`Ananya`): Sales answers from DEMO listings + RAG (`FINISH` without unnecessary approval).
- Scenario 2 (`Vikram`): `sales -> marketing -> owner_approval -> operations -> FINISH`.
- Scenario 3 (`Neha`): `sales -> owner_approval (NO) -> decline -> FINISH`.
- Scenario 4 (`Owner: ...`): `marketing -> owner_approval (YES) -> operations -> FINISH`.
- `team.log` records the full trace without any API keys or sensitive PII.

### Recorded Test Results (2026-12-02)
- `Day8/day8_workforce.py`: **Exited 0**. All 4 DEMO scenarios completed cleanly (`Ananya` buyer + RAG -> `sales` -> `FINISH`; `Vikram` visit + marketing draft -> `sales` -> `marketing` -> `owner_approval (approved=True)` -> `operations`; `Neha` visit rejected -> `sales` -> `owner_approval (approved=False)` -> `decline`; `Owner:` marketing request -> `marketing` -> `owner_approval (approved=True)` -> `operations`), with step trace logged to `team.log`.
- `pytest tests/test_day8.py -v`: **5 passed** (`test_role_cards_and_state_contract_complete`, `test_operations_cannot_execute_without_approval`, `test_supervisor_max_steps_and_error_safe_stop`, `test_cannot_bypass_owner_approval_in_team_graph`, `test_live_day8_end_to_end_flows_and_recursion_limit`).
- Full project verification (`pytest tests -v`): **33 passed, 0 failed** across all 8 days (`test_day1.py` through `test_day8.py`).

---

## 10. Sample Data vs Owner Input Still Needed
- **Sample Data:** All customer personas (`Ananya`, `Vikram`, `Neha`), `DEMO-PROP-101`–`105`, and sample documents in `documents/` are DEMO fixtures.
- **Owner Input Needed:** Real property inventory, official brand voice for Marketing, confirmed approval policies, and Google Sheets / messaging integrations if desired later.
