# Day 6 — Workflows, Planning, and LangGraph

## 1. What the Lesson Teaches
- **Workflows vs Agents:** Workflows fix the high-level path in code (`classify -> route -> node -> END`); focused agents handle judgement inside individual steps.
- **Planning techniques:** Chain-of-Thought (step-by-step single reply), ReAct (think -> tool -> observe loop), and Plan-and-Execute (short visible plan before executing).
- **Plain Python router first:** Classify once using Pydantic structured output (`with_structured_output`), then route with `if / elif / else`.
- **LangGraph core concepts:** Shared `TypedDict` state, nodes (Python functions returning partial dict updates), edges (`START`, `END`), conditional edges (`add_conditional_edges`), Mermaid graph visualization, and `graph.stream(..., stream_mode="updates")`.

---

## 2. How This Applies to Our Real Estate Business
Different real estate requests need different paths:
- Buying, selling, renting, or follow-ups -> `qualify_lead`
- Specific property lookups -> `property_search` (focused agent using only DEMO property tools)
- Policy/checklist questions -> `document_search` (focused agent using only RAG)
- Visit scheduling -> `prepare_visit` (prepares request, never auto-confirms)
- Greetings/unclear messages -> `general_support` (asks clarifying follow-up questions)

---

## 3. What Was Implemented
- `src/router.py` — `RealEstateWorkflowState`, 8-category `RequestClassification`, visible `build_action_plan()`, plain Python `route_with_python_if_else()`, and the compiled LangGraph workflow (`build_day6_graph()`).
- `Day6/day6_workflows.py` — Prints planning techniques, runs the Python router, outputs the Mermaid diagram, and streams test messages through LangGraph.
- `tests/test_day6.py` — Verifies all 8 routing mappings, unclear message follow-up, RAG FAQ path, and non-existent property handling without hallucination.

---

## 4. Files Created or Changed
- [src/router.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/src/router.py)
- [Day6/day6_workflows.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/Day6/day6_workflows.py)
- [tests/test_day6.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/tests/test_day6.py)
- [Day6/README.md](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/Day6/README.md)

---

## 5. How the Code Works (Simple Steps)
1. `classify_node` reads `state["message"]`, assigns one of 8 fixed categories (`buy_enquiry`, `sell_enquiry`, `rent_enquiry`, `property_info`, `visit_request`, `lead_follow_up`, `general_question`, `other_or_unclear`), and creates a short action plan.
2. `route_request()` maps that category to the matching specialist node via `add_conditional_edges`.
3. Each specialist node updates `draft_response` and `trace`, then edges lead to `END`.

---

## 6. How to Install or Update Dependencies
```powershell
.venv\Scripts\activate
pip install -r requirements.txt
```

---

## 7. How to Run Day 6
```powershell
.venv\Scripts\python.exe Day6/day6_workflows.py
```

---

## 8. How to Test Day 6
```powershell
.venv\Scripts\python.exe -m pytest tests/test_day6.py -v
```

---

## 9. Expected Output
- Mermaid diagram of `START -> classify -> {qualify_lead, property_search, document_search, prepare_visit, general_support} -> END`.
- Step-by-step streamed updates and `trace` showing which node ran and why.

### Recorded Test Results (2026-12-02)
- `pytest tests/test_day6.py -v`: **2 passed** (`test_route_request_maps_all_8_categories`, `test_live_python_router_and_langgraph_branches`).
- `Day6/day6_workflows.py` (re-verified cleanly after adding classifier fallback handling): **Exited 0**.

---

## 10. Sample Data vs Owner Input Still Needed
- **Sample Data:** Sample routing messages and `DEMO-PROP-101` / `102` lookups.
- **Owner Input Needed:** Confirmation of which of the 8 enquiry categories are active for your real estate business (e.g., rentals/commercial).
