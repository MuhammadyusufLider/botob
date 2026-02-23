from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

BOT_TOKEN = "8240887447:AAEooyThcdEmj23iIj_4xLqfLzA-c0anlLo"
ADMIN_ID = 6917527584

user_balance = {}
waiting_for_message = set()  # Kim xabar yozayotganini saqlaydi

# 🔹 Asosiy menyu
def main_menu():
    keyboard = [
        [InlineKeyboardButton("🗳 Ovoz berish", callback_data="vote")],
        [InlineKeyboardButton("💰 Balans", callback_data="balance")],
        [InlineKeyboardButton("✉️ Xabar yozish", callback_data="message")]
    ]
    return InlineKeyboardMarkup(keyboard)

# /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🏠 Asosiy menyu", reply_markup=main_menu())

# 🔹 Tugmalar
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id

    if query.data == "message":
        waiting_for_message.add(user_id)
        keyboard = [[InlineKeyboardButton("⬅️ Orqaga", callback_data="back")]]
        await query.edit_message_text(
            "✍️ Xabaringizni yozing:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif query.data == "balance":
        balance = user_balance.get(user_id, 0)
        await query.edit_message_text(
            f"💰 Sizning balansingiz: {balance}",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Orqaga", callback_data="back")]])
        )

    elif query.data == "vote":
        user_balance[user_id] = user_balance.get(user_id, 0) + 5
        await query.edit_message_text(
            "🗳 Ovoz qabul qilindi (+5 ball)",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Orqaga", callback_data="back")]])
        )

    elif query.data == "back":
        await query.edit_message_text("🏠 Asosiy menyu", reply_markup=main_menu())

# 🔹 Foydalanuvchi xabar yozsa
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    text = update.message.text

    # Agar foydalanuvchi supportga yozayotgan bo‘lsa
    if user_id in waiting_for_message:
        waiting_for_message.remove(user_id)

        # Adminga yuborish
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=f"📩 Yangi xabar!\n\n👤 ID: {user_id}\n💬 {text}"
        )

        await update.message.reply_text("✅ Xabaringiz adminga yuborildi.")
    
    # Agar admin javob yozayotgan bo‘lsa
    elif user_id == ADMIN_ID and text.startswith("reply"):
        try:
            parts = text.split(" ", 2)
            target_id = int(parts[1])
            reply_text = parts[2]

            await context.bot.send_message(
                chat_id=target_id,
                text=f"📨 Admin javobi:\n{reply_text}"
            )

            await update.message.reply_text("✅ Javob yuborildi.")
        except:
            await update.message.reply_text("Format: reply USER_ID matn")

# 🔹 Botni ishga tushirish
app = ApplicationBuilder().token(BOT_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(button_handler))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

print("Bot ishga tushdi...")
app.run_polling()
