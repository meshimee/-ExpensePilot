import json
import logging
import os
from datetime import datetime

from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("TELEGRAM_TOKEN")

if not TOKEN:
    raise ValueError("TELEGRAM_TOKEN not found in .env")

# ==========================================================
# Load Config
# ==========================================================

with open("config.json", "r", encoding="utf-8") as f:
    config = json.load(f)

CURRENCY = config["currency"]
MONTHLY_BUDGET = config["monthlyBudget"]
CATEGORY_BUDGETS = config["budgets"]

TOKEN = os.getenv("TELEGRAM_TOKEN")

print("Loaded token:", TOKEN[:10] + "...")

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from parser import parse_message
from db import (
    init_db,
    add,
    month_total,
    undo_last,
)
from export import export_data


# ==========================================================
# Logging
# ==========================================================

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

logger = logging.getLogger(__name__)


# ==========================================================
# Commands
# ==========================================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        """
Welcome to Expense Tracker

Simply send messages like:

• Swiggy 420 dinner
• Ola 250
• Blinkit 850
• Salary 75000

Commands:

/help
/total
/undo
/budget
"""
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        """
Expense Tracker Help

Examples:

Swiggy 420 dinner
Ola 300
Myntra 1500 shirt
Salary 75000

Commands:

/start
/help
/total
/undo
/budget
"""
    )


async def total_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    total = month_total()

    percentage = min((total / MONTHLY_BUDGET) * 100, 100)

    blocks = int(percentage // 10)

    progress = "█" * blocks + "░" * (10 - blocks)

    await update.message.reply_text(
        f"""
 Monthly Expense

₹{total:.2f} / ₹{MONTHLY_BUDGET}

{progress}

{percentage:.1f}% Used
"""
    )


async def budget_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    text = " Category Budgets\n\n"

    for category, amount in CATEGORY_BUDGETS.items():
        text += f"{category.title()} : ₹{amount}\n"

    await update.message.reply_text(text)


async def undo_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    deleted = undo_last(update.effective_chat.id)

    export_data()

    if deleted:
        await update.message.reply_text(" Last transaction deleted.")
    else:
        await update.message.reply_text("No transaction found.")


# ==========================================================
# Handle Messages
# ==========================================================

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):

    message = update.message.text

    result = parse_message(message)

    if result["amount"] is None:

        await update.message.reply_text(
            """
 Couldn't understand the amount.

Examples:

Swiggy 420 dinner

Ola 250

Salary 75000
"""
        )

        return

    today = datetime.now().strftime("%Y-%m-%d")

    add(
        date=today,
        category=result["category"],
        amount=result["amount"],
        note=result["note"],
        txn_type=result["type"],
        chat_id=update.effective_chat.id,
    )

    export_data()

    total = month_total()

    await update.message.reply_text(
        f"""
  Transaction Saved

━━━━━━━━━━━━━━━━━━

  Amount
₹{result['amount']:.2f}

  Category
{result['category'].title()}

 Note
{result['note']}

 Type
{result['type'].title()}

━━━━━━━━━━━━━━━━━━

 Monthly Expense

₹{total:.2f} / ₹{MONTHLY_BUDGET}
"""
    )


# ==========================================================
# Main
# ==========================================================

def main():

    init_db()

    export_data()

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("total", total_command))
    app.add_handler(CommandHandler("budget", budget_command))
    app.add_handler(CommandHandler("undo", undo_command))

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message,
        )
    )

    print("✅ Expense Tracker Bot Started...")

    app.run_polling()


if __name__ == "__main__":
    main()