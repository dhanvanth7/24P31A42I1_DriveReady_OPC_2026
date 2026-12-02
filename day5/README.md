# Day 5 — Memory and RAG: An Agent That Remembers and Looks Things Up

## 1. What the Lesson Teaches
- **Three kinds of memory:**
  1. **Short-term (conversation):** Messages in the current chat, isolated per `thread_id` with `InMemorySaver`.
  2. **Long-term (customer):** Useful confirmed preferences saved across chats under a stable `lead_id`.
  3. **Knowledge (documents):** Business guides, brochures, and FAQs stored outside the prompt.
- **Why not put everything in the prompt?** Large document sets increase token cost and bury important rules.
- **Embeddings & ChromaDB:** Text converted into meaning vectors so questions like *"Can I travel without confirmation?"* find the visit checklist even with different wording.
- **Chunking & RAG:** Split documents into overlapping chunks (`chunk_text`), retrieve top matches with `@tool`, cite the source, and answer ONLY from retrieved facts.

---

## 2. How This Applies to Our Real Estate Business
- Multiple buyers and sellers can chat simultaneously using separate `thread_id`s without mixing requirements.
- Approved sample brochures, FAQs, and visit checklists live in `documents/`.
- The agent retrieves relevant passages via `search_real_estate_knowledge`, cites the source file, and refuses to guess unverified policies or legal guarantees.
- Confirmed buyer preferences (never sensitive IDs like Aadhaar/PAN) are stored in `data/long_term_memory.json`.

---

## 3. What Was Implemented
- `documents/sample_property_brochure_kondapur.txt` — Fictional sample brochure for `DEMO-PROP-101`.
- `documents/sample_business_faq.txt` — Sample visit, seller listing, legal/loan disclaimer, brokerage, and rental FAQ.
- `documents/sample_visit_and_document_checklist.txt` — Sample site-visit checklist and verification reminder.
- `src/rag.py` — `chunk_text`, `refresh_knowledge_index()`, `query_knowledge()`, `search_real_estate_knowledge` `@tool`, and safe `save_customer_context()` / `get_customer_context()`.
- `Day5/day5_memory_rag.py` + `Day5/tests.csv` — Multi-thread memory + RAG demo and 5-question sign-off eval.
- `tests/test_day5.py` — Automated tests for chunking/ChromaDB refresh, PII filtering, source citations, and thread isolation.

---

## 4. Files Created or Changed
- [documents/sample_property_brochure_kondapur.txt](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/documents/sample_property_brochure_kondapur.txt)
- [documents/sample_business_faq.txt](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/documents/sample_business_faq.txt)
- [documents/sample_visit_and_document_checklist.txt](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/documents/sample_visit_and_document_checklist.txt)
- [src/rag.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/src/rag.py)
- [Day5/day5_memory_rag.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/Day5/day5_memory_rag.py)
- [Day5/tests.csv](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/Day5/tests.csv)
- [tests/test_day5.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/tests/test_day5.py)
- [Day5/README.md](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/Day5/README.md)

---

## 5. How the Code Works (Simple Steps)
1. Drop any `.txt` or `.md` approved document into `documents/` and call `refresh_knowledge_index()`.
2. `chunk_text()` splits each file into 450-character chunks with 80-character overlap and upserts them into `data/chroma/`.
3. `create_agent(..., checkpointer=InMemorySaver())` keeps each customer's chat separate under `thread_id`.
4. `search_real_estate_knowledge` returns matching excerpts with `[Source: filename]` and a reminder that RAG does NOT verify legal title or ownership.

---

## 6. How to Install or Update Dependencies
```powershell
.venv\Scripts\activate
pip install -r requirements.txt
```

---

## 7. How to Run Day 5
```powershell
.venv\Scripts\python.exe Day5/day5_memory_rag.py
```

---

## 8. How to Test Day 5
```powershell
.venv\Scripts\python.exe -m pytest tests/test_day5.py -v
```

---

## 9. Expected Output
- 9 chunks indexed in ChromaDB from the 3 sample documents.
- `cust_ravi` remembers Ravi's name and answers from `sample_property_brochure_kondapur.txt` without leaking `cust_anita`.
- Day 5 sign-off pass rate >= 80%.

### Recorded Test Results (2026-12-02)
- `Day5/day5_memory_rag.py`: **Exited 0**. Indexed **9 chunks**, passed **5/5 (100%)** on `Day5/tests.csv`.
- `pytest tests/test_day5.py -v`: **4 passed** (`test_chunking_and_chroma_refresh`, `test_long_term_memory_blocks_sensitive_fields`, `test_rag_tool_cites_sources`, `test_live_day5_thread_isolation_and_rag_grounding`).

---

## 10. Sample Data vs Owner Input Still Needed
- **Sample Data:** All 3 text files in `documents/` and `LEAD-DEMO-501` in long-term memory are sample fixtures.
- **Owner Input Needed:** Real approved brochures, official FAQ/brokerage policies, and verified property documents.
