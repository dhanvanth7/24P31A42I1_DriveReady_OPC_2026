# Day 9 — Telegram Front Door for the Real Estate AI Workforce

## 1. What the Lesson Teaches
- **Real chat front door:** Moving from terminal input to a live Telegram bot using `python-telegram-bot`.
- **Owner identity by chat ID:** Customers cannot impersonate the owner by typing `"Owner:"`; only `OWNER_CHAT_ID` gets owner privileges.
- **Non-blocking execution:** Running synchronous LangGraph calls inside `asyncio.to_thread(...)` so the bot stays responsive.
- **Inline approval buttons:** Forwarding LangGraph `__interrupt__` requests to the owner with **Approve** / **Decline** buttons (`InlineKeyboardMarkup`) and resuming with `Command(resume=...)`.

---

## 2. How This Applies to Our Real Estate Business
- Customers message your real estate bot on Telegram to ask about sample properties, FAQs, buying/selling enquiries, or visit requests.
- Whenever a protected action occurs (such as confirming a property visit or approving a marketing draft), the bot pauses and sends an approval card directly to the business owner's Telegram chat (`OWNER_CHAT_ID`).
- Only after the owner taps **Approve** does Operations record the visit or mark the draft approved, then notify the customer automatically.

---

## 3. What Was Implemented
- `Day9/bot.py` — Real Estate Telegram bot (`start`, `myid`, `on_message`, `on_button`, `run_team`, `format_approval_text`) wired to `src.team.build_team_graph()`.
- `tests/test_day9.py` — Unit tests verifying `/start`, `/myid`, spoof protection, missing/placeholder env handling, owner approval forwarding, and inline button verification.
- Updated `requirements.txt` (`python-telegram-bot>=21.0`) and `.env.example` (`TELEGRAM_BOT_TOKEN`, `OWNER_CHAT_ID`).

---

## 4. Files Created or Changed
- [Day9/bot.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/Day9/bot.py)
- [Day9/README.md](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/Day9/README.md)
- [tests/test_day9.py](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/tests/test_day9.py)
- [requirements.txt](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/requirements.txt)
- [.env.example](file:///c:/Users/dhanv/OneDrive/Desktop/AITools/24P31A42I1_DriveReady_OPC_2026/.env.example)

---

## 5. How the Code Works (Simple Steps)
1. `bot.py` loads `.env` via `src.config` and compiles the Day 8 Supervisor graph.
2. `/myid` prints the sender's numeric Telegram chat ID so you can set `OWNER_CHAT_ID`.
3. `on_message` strips any `"Owner:"` prefix from customers, marks real owner messages using `OWNER_CHAT_ID`, and runs `graph.invoke(...)` in a worker thread.
4. If `__interrupt__` occurs, `pending[tid] = chat_id` stores the customer's chat and sends **Approve** / **Decline** buttons to `OWNER_CHAT_ID`.
5. `on_button` verifies the click came from `OWNER_CHAT_ID`, resumes the paused thread with `Command(resume="yes" | "no")`, updates the owner's card, and messages the customer.

---

## 6. How to Install or Update Dependencies
```powershell
.venv\Scripts\activate
pip install -r requirements.txt
```

---

## 7. How to Run Day 9
1. Create a bot in Telegram with `@BotFather` and put `TELEGRAM_BOT_TOKEN=...` in `.env`.
2. Start the bot:
   ```powershell
   .venv\Scripts\python.exe Day9/bot.py
   ```
3. Send `/myid` to your bot on Telegram, copy the number into `OWNER_CHAT_ID=...` in `.env`, and restart `Day9/bot.py`.

---

## 8. How to Test Day 9
```powershell
.venv\Scripts\python.exe -m pytest tests/test_day9.py -v
```

---

## 9. Expected Output
- Automated tests pass with mocked Telegram `Update` and `ContextTypes` objects.
- Live Telegram run replies to `/start`, `/myid`, customer enquiries, and sends inline **Approve / Decline** cards to `OWNER_CHAT_ID`.

### Recorded Test Results (2026-12-02)
- `pytest tests/test_day9.py tests/test_day1.py -v`: **11 passed, 0 failed** (`5 passed` in `test_day9.py` verifying env validation, real estate approval formatting, `/start`, `/myid`, `Owner:` spoof protection, interrupt routing, and owner-only inline button approval).
- Live Telegram polling test was not run because `TELEGRAM_BOT_TOKEN` and `OWNER_CHAT_ID` in `.env` are currently placeholders (`your_telegram_bot_token_here`, `your_numeric_telegram_chat_id_here`).

---

## 10. Sample Data vs Owner Input Still Needed
- **Sample Data:** Uses the same DEMO property records (`data/sample_properties.json`) and sample guides (`documents/`) as Days 4–8.
- **Owner Input Needed:** `TELEGRAM_BOT_TOKEN` (from `@BotFather`) and `OWNER_CHAT_ID` (from `/myid`) in `.env`.
