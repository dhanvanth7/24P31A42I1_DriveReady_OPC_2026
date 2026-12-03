"""Day 9: Telegram Bot Front Door for the Real Estate AI Workforce.

Connects Telegram messages and inline Owner Approval buttons to the Day 8
Supervisor graph (`src.team.build_team_graph`).
"""

import asyncio
import logging
import os
import sys
import uuid
from pathlib import Path
from typing import Dict, Optional

from langgraph.errors import GraphRecursionError
from langgraph.types import Command
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(message)s",
    handlers=[
        logging.FileHandler(PROJECT_ROOT / "team.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logging.getLogger("httpx").setLevel(logging.WARNING)  # hide Telegram's polling noise

from src.config import ENV_PATH  # ensures .env is loaded
from src.team import build_team_graph

log = logging.getLogger("real_estate_team")
graph = build_team_graph()
pending: Dict[str, int] = {}  # thread_id -> customer chat_id


def get_owner_chat_id() -> Optional[int]:
    """Read OWNER_CHAT_ID from environment, returning None if unset or placeholder."""
    raw = (os.getenv("OWNER_CHAT_ID") or "").strip()
    if not raw or "your_" in raw.lower():
        return None
    try:
        return int(raw)
    except ValueError:
        return None


def get_telegram_token() -> str:
    """Read TELEGRAM_BOT_TOKEN from environment or raise a clear setup error."""
    token = (os.getenv("TELEGRAM_BOT_TOKEN") or "").strip()
    if not token or "your_" in token.lower():
        raise ValueError(
            f"Missing TELEGRAM_BOT_TOKEN. Set it in {ENV_PATH} (create a bot via @BotFather on Telegram)."
        )
    return token


def run_team(payload, tid: str) -> dict:
    """Run or resume the Real Estate Supervisor graph under a specific thread_id."""
    config = {"configurable": {"thread_id": tid}, "recursion_limit": 15}
    return graph.invoke(payload, config)


def format_approval_text(interrupt_payload: dict) -> str:
    """Build a concise 1-screen real estate approval request for the owner."""
    action = interrupt_payload.get("action_type", "protected_action")
    summary = interrupt_payload.get("summary", "Action requires approval")
    facts = interrupt_payload.get("verified_property_facts")
    if isinstance(facts, dict) and facts:
        prop_info = f"{facts.get('property_id', '')} - {facts.get('title', '')} ({facts.get('price_display', '')})"
    else:
        prop_info = str(facts or "None attached")
    draft = str(interrupt_payload.get("proposed_draft") or "")[:240]
    return (
        "OWNER APPROVAL NEEDED (Real Estate Workforce)\n"
        f"Action: {action}\n"
        f"Summary: {summary}\n"
        f"Source: {prop_info}\n"
        f"Draft: {draft}"
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /start command with a real estate greeting."""
    await update.message.reply_text(
        "Hi! I'm the Real Estate AI Assistant (DEMO).\n"
        "Ask about sample properties, buying, selling, rentals, visit requests, or our guides."
    )


async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /myid so the owner can easily find their numeric Telegram chat ID."""
    await update.message.reply_text(f"Your chat id is {update.effective_chat.id}")


async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Route incoming Telegram messages through the Real Estate Supervisor workforce."""
    if not update.message or not update.message.text:
        return

    chat_id = update.effective_chat.id
    owner_chat_id = get_owner_chat_id()
    text = update.message.text.strip()

    # Prevent customers from spoofing an "Owner:" prefix
    if text.lower().startswith("owner:"):
        text = text[6:].strip()

    is_owner = owner_chat_id is not None and chat_id == owner_chat_id
    if is_owner:
        text = "Owner: " + text

    tid = str(uuid.uuid4())
    log.info("telegram: new request from %s", "owner" if is_owner else "customer")

    initial_state = {
        "customer_request": text,
        "conversation_id": tid,
        "completed_steps": [],
        "step_count": 0,
        "max_steps": 8,
    }

    try:
        result = await asyncio.to_thread(run_team, initial_state, tid)
    except GraphRecursionError:
        await update.message.reply_text(
            "Sorry, that took longer than expected. Our real estate team will reply personally."
        )
        return
    except Exception:
        log.exception("team error")
        await update.message.reply_text("Sorry, something went wrong. Please try again in a minute.")
        return

    if "__interrupt__" in result:
        payload = result["__interrupt__"][0].value
        if owner_chat_id is None:
            log.warning("telegram: OWNER_CHAT_ID not configured; cannot forward approval request")
            await update.message.reply_text(
                "Your request needs owner approval, but OWNER_CHAT_ID is not configured yet. "
                "Please ask the owner to run /myid and update .env."
            )
            return

        pending[tid] = chat_id
        buttons = InlineKeyboardMarkup(
            [[
                InlineKeyboardButton("Approve", callback_data=f"yes|{tid}"),
                InlineKeyboardButton("Decline", callback_data=f"no|{tid}"),
            ]]
        )
        await context.bot.send_message(
            owner_chat_id,
            format_approval_text(payload),
            reply_markup=buttons,
        )
        await update.message.reply_text(
            result.get("final_response")
            or "Thanks! Your request has been sent to the owner for approval. We will update you shortly."
        )
        return

    await update.message.reply_text(
        result.get("final_response", "Thanks! Our real estate team will get back to you.")
    )


async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle Approve / Decline inline button clicks from the verified owner."""
    query = update.callback_query
    await query.answer()

    owner_chat_id = get_owner_chat_id()
    if owner_chat_id is None or query.from_user.id != owner_chat_id:
        return

    try:
        answer, tid = query.data.split("|", 1)
    except ValueError:
        await query.edit_message_text("Invalid approval callback data.")
        return

    customer_chat_id = pending.pop(tid, None)
    if customer_chat_id is None:
        await query.edit_message_text("Already handled.")
        return

    result = await asyncio.to_thread(run_team, Command(resume=answer), tid)
    status_line = "\n\nDecision: Approved" if answer == "yes" else "\n\nDecision: Declined"
    await query.edit_message_text((query.message.text or "") + status_line)

    reply_text = result.get("final_response", "Your request has been reviewed by the owner.")
    await context.bot.send_message(customer_chat_id, reply_text)


def main() -> None:
    """Start the Telegram polling bot."""
    token = get_telegram_token()
    if get_owner_chat_id() is None:
        log.warning("OWNER_CHAT_ID is not set yet. Send /myid to your bot to get your chat id.")

    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("myid", myid))
    app.add_handler(CallbackQueryHandler(on_button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))

    print("Real Estate Telegram Bot is running... Press Ctrl+C to stop.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
