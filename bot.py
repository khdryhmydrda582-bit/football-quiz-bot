import os
import random
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler, ContextTypes
)

logging.basicConfig(level=logging.INFO)
TOKEN = os.getenv("BOT_TOKEN")

QUESTIONS = [
    ("کدام تیم به لقب ارتش سرخ معروف است؟", ["پرسپولیس", "استقلال", "سپاهان", "تراکتور"], 0),
    ("رنگ اصلی پیراهن خانگی پرسپولیس چیست؟", ["آبی", "قرمز", "زرد", "سبز"], 1),
    ("هر تیم فوتبال در شروع بازی چند بازیکن در زمین دارد؟", ["۹", "۱۰", "۱۱", "۱۲"], 2),
    ("مدت زمان معمول بازی فوتبال بدون وقت اضافه چقدر است؟", ["۶۰ دقیقه", "۷۰ دقیقه", "۸۰ دقیقه", "۹۰ دقیقه"], 3),
    ("جام جهانی فوتبال هر چند سال یک‌بار برگزار می‌شود؟", ["هر ۲ سال", "هر ۳ سال", "هر ۴ سال", "هر ۵ سال"], 2),
    ("دروازه‌بان در کدام محوطه می‌تواند از دست‌هایش استفاده کند؟", ["محوطه جریمه خودی", "تمام زمین", "نیمه زمین", "محوطه کرنر"], 0),
    ("ضربه پنالتی از چه فاصله‌ای زده می‌شود؟", ["۹ متر", "۱۱ متر", "۱۲ متر", "۱۵ متر"], 1),
    ("کارت قرمز داور به چه معناست؟", ["اخطار", "تعویض", "اخراج", "پایان نیمه"], 2),
    ("کدام کشور میزبان جام جهانی ۲۰۲۲ بود؟", ["قطر", "آلمان", "برزیل", "روسیه"], 0),
    ("در فوتبال، هت‌تریک یعنی چه؟", ["سه پاس گل", "سه گل توسط یک بازیکن", "سه کرنر", "سه کارت زرد"], 1),
    ("کدام پست معمولاً وظیفه اصلی دفاع از دروازه را دارد؟", ["مهاجم", "هافبک", "دروازه‌بان", "مدافع کناری"], 2),
    ("شروع دوباره بازی پس از خروج توپ از خط طولی با چیست؟", ["ضربه کرنر", "پرتاب اوت", "ضربه پنالتی", "ضربه آزاد"], 1),
]

def main_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("شروع مسابقه", callback_data="start")],
        [InlineKeyboardButton("راهنما", callback_data="help")]
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(
        "به ربات مسابقه اطلاعات فوتبال خوش آمدی!\nبرای شروع روی دکمه زیر بزن.",
        reply_markup=main_keyboard()
    )

async def show_question(query, context):
    questions = context.user_data["questions"]
    index = context.user_data["index"]
    if index >= len(questions):
        score = context.user_data["score"]
        await query.edit_message_text(
            f"مسابقه تمام شد!\nامتیاز تو: {score} از {len(questions) * 10}\n\nبرای مسابقه دوباره /start را بزن."
        )
        return
    q, options, correct = questions[index]
    keyboard = [[InlineKeyboardButton(option, callback_data=f"answer:{i}")]
                for i, option in enumerate(options)]
    await query.edit_message_text(
        f"سؤال {index + 1} از {len(questions)}\n\n{q}",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "help":
        await query.edit_message_text(
            "برای شروع مسابقه روی «شروع مسابقه» بزن. هر پاسخ درست ۱۰ امتیاز دارد.\nبرای بازگشت /start را بزن."
        )
        return

    if data == "start":
        context.user_data["questions"] = random.sample(QUESTIONS, 10)
        context.user_data["index"] = 0
        context.user_data["score"] = 0
        await show_question(query, context)
        return

    if data.startswith("answer:"):
        if "questions" not in context.user_data:
            await query.edit_message_text("برای شروع دوباره /start را بزن.")
            return
        selected = int(data.split(":")[1])
        questions = context.user_data["questions"]
        index = context.user_data["index"]
        q, options, correct = questions[index]
        if selected == correct:
            context.user_data["score"] += 10
            result = "آفرین! پاسخ درست بود. +۱۰ امتیاز"
        else:
            result = f"پاسخ درست: {options[correct]}"
        context.user_data["index"] += 1
        await query.edit_message_text(result)
        # Send next question in a new message after displaying feedback.
        await query.message.reply_text("برای سؤال بعدی بزن:", reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton("سؤال بعدی", callback_data="next")]]
        ))
        return

    if data == "next":
        await show_question(query, context)

def main():
    if not TOKEN:
        raise RuntimeError("متغیر BOT_TOKEN تنظیم نشده است.")
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))
    app.run_polling()

if __name__ == "__main__":
    main()
