from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, filters, ContextTypes
import ollama
import time

TOKEN = "8016293829:AAGJX9RRyEmNPioyK3TjpS71k7H0BuiEqXY"

user_memory = {}
last_message_time = {}

SYSTEM_PROMPT = """
أنت QuickMind AI، مساعد ذكي داخل بوت تيليجرام.
رد بالعربي البسيط.
خليك مختصر ومفيد.
لو المستخدم طلب خطة مذاكرة، اعملها منظمة.
لو المستخدم طلب تلخيص، لخص بنقاط واضحة.
لو المستخدم سأل سؤال عام، جاوبه ببساطة.
"""

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "أهلًا بيك في QuickMind AI 🧠\n\n"
        "أنا بوت ذكي أقدر أساعدك في:\n"
        "📚 المذاكرة\n"
        "📝 التلخيص\n"
        "💡 الأفكار\n"
        "✍️ الكتابة\n"
        "❓ الإجابة على الأسئلة\n\n"
        "ابعتلي أي سؤال وأنا هرد عليك."
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "الأوامر المتاحة:\n\n"
        "/start - بداية استخدام البوت\n"
        "/help - شرح البوت\n"
        "/clear - مسح ذاكرة المحادثة\n\n"
        "مثال:\n"
        "اكتبلي خطة مذاكرة في 3 أيام\n"
        "لخصلي النص ده\n"
        "اديني أفكار محتوى لتيك توك"
    )

async def clear_memory(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    user_memory[user_id] = []
    await update.message.reply_text("تم مسح ذاكرة المحادثة ✅")

async def reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    user_text = update.message.text

    now = time.time()
    if user_id in last_message_time:
        if now - last_message_time[user_id] < 3:
            await update.message.reply_text("استنى ثواني بس قبل ما تبعت رسالة تانية ⏳")
            return

    last_message_time[user_id] = now

    if user_id not in user_memory:
        user_memory[user_id] = []

    user_memory[user_id].append({
        "role": "user",
        "content": user_text
    })

    user_memory[user_id] = user_memory[user_id][-6:]

    thinking_message = await update.message.reply_text("🧠 QuickMind AI بيفكر...")

    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + user_memory[user_id]

    try:
        response = ollama.chat(
            model="gemma3:1b",
            messages=messages
        )

        answer = response["message"]["content"]

        user_memory[user_id].append({
            "role": "assistant",
            "content": answer
        })

        await thinking_message.edit_text(answer)

    except Exception as e:
        await thinking_message.edit_text(
            "حصل خطأ بسيط. تأكد إن Ollama شغال والموديل موجود ✅"
        )

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("help", help_command))
app.add_handler(CommandHandler("clear", clear_memory))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, reply))

print("QuickMind AI Bot is running...")
app.run_polling()