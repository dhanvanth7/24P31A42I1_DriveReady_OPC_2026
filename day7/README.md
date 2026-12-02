# Day 7 — VS Code, Hand-offs, and Owner Approval

## 1. What the Lesson Teaches
- **Moving to VS Code:** Organised `.py` modules, `.venv`, `requirements.txt`, `.env`, and `.gitignore` so secrets stay out of Git.
- **When to split an agent:** Different tools, clashing rules, different permissions, or a required human approval step in between.
- **Hand-off through shared state:** Sales & Support writes a structured Pydantic draft (`handoff_draft`) into the shared state; Operations only reads it after owner approval.
- **Checkpoints & `interrupt()` / `Command(resume=...)`:** LangGraph saves state at each step under `thread_id`, pauses on `interrupt()`, and resumes from that point when the owner approves or rejects.
- **Safety rule in graph structure:** There is NO edge from `sales_support` directly to `operations`—the only road to `operations` passes through `owner_approval`.

---

## 2. How This Applies to Our Real Estate Business
- **Sales & Support Agent:** Handles buyer/seller/rental enquiries, looks up verified DEMO data, and prepares a structured `SalesHandoffDraft` (visit confirmation, listing publish, offer, etc.). It cannot confirm visits or commit externally on its own.
- **Owner Approval (`interrupt()`):** Pauses before confirming any visit, listing change, commercial offer, or sensitive action, showing the owner the action type, summary, verified source data, and proposed customer message.
- **Operations Agent:** Executes only after `owner_approved == True`, saving approved visit records with an idempotency key (`executed_action_ids`) so restarts never duplicate an action. If rejected, `decline_node` records the reason and prepares a safe reply.

---

## 3. What Was Implemented
- `src/approval_graph.py` — `SalesHandoffDraft`, `ApprovalWorkflowState`, `sales_support_node`, `owner_approval_node`, `operations_node`, `decline_node`, and `build_day7_approval_graph()`.
- `Day7/day7_approval.py` — End-to-end demo running both an **Owner Approves** path and an **Owner Rejects** path.
- `tests/test_day7.py` — Automated tests for graph topology (no approval bypass), idempotency, pause/resume approval, and rejection leaving `data/visit_requests.csv` untouched.

---

## 4. Files Created or Changed
- [src/approval_graph.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/src/approval_graph.py)
- [Day7/day7_approval.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/Day7/day7_approval.py)
- [tests/test_day7.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/tests/test_day7.py)
- [Day7/README.md](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/Day7/README.md)

---

## 5. How the Code Works (Simple Steps)
1. `sales_support_node` extracts a `SalesHandoffDraft` and looks up verified DEMO/document sources.
2. Protected actions route to `owner_approval_node`, which calls `interrupt(payload)` and pauses.
3. The caller inspects `result["__interrupt__"]` and resumes via `graph.invoke(Command(resume={"approved": ..., "reason": ...}), config)`.
4. If approved, `operations_node` logs the action (checking `executed_action_ids` to avoid duplicates); if rejected, `decline_node` logs the rejection reason safely.

---

## 6. How to Install or Update Dependencies
```powershell
.venv\Scripts\activate
pip install -r requirements.txt
```

---

## 7. How to Run Day 7
```powershell
.venv\Scripts\python.exe Day7/day7_approval.py
```

---

## 8. How to Test Day 7
```powershell
.venv\Scripts\python.exe -m pytest tests/test_day7.py -v
```

---

## 9. Expected Output
- Path 1 pauses at `owner_approval`, displays `action_type`, `summary`, `source_data`, and `proposed_message`, and on `approved=True` finishes at `operations`.
- Path 2 pauses at `owner_approval`, and on `approved=False` routes to `decline` without creating a confirmed visit row.

### Recorded Test Results (2026-12-02)
- `Day7/day7_approval.py`: **Exited 0**. Approve path logged `Recorded approved visit ...` and Reject path logged `Action NOT executed. Owner rejected (7 AM is outside visit hours; offer 10 AM instead)`.
- `pytest tests/test_day7.py -v`: **3 passed** (`test_cannot_bypass_approval_graph_shape`, `test_operations_idempotency_prevents_duplicate_execution`, `test_live_day7_approve_and_reject_pause_resume`).

---

## 10. Sample Data vs Owner Input Still Needed
- **Sample Data:** Simulated customer visit requests (`Ravi`, `Sneha`, `Karan`, `Pooja`) and `DEMO-PROP-101`/`102`/`105`.
- **Owner Input Needed:** Exact list of actions requiring owner sign-off, visiting hours policy, and authorised staff contacts.
