from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

# إعدادات البوت
ADMIN_ID = 7514217985
BOT_TOKEN = "8529238458:AAHp-w7pUTPnBX80DCQxsMK8Y0rz1iMHqJE"
PRODUCT_FILE = "product.pdf"  # ضع اسم ملف المنتج هنا

# رسالة البداية
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton("🛒 شراء المنتج", callback_data="buy")]]
    await update.message.reply_text(
        "سعر المنتج: 5$\nأرسل إثبات الدفع بعد الشراء",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# عند الضغط على زر الشراء
async def buy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.message.reply_text("📸 الرجاء إرسال صورة إثبات الدفع")

# عند إرسال إثبات الدفع
async def proof(update: Update, context: ContextTypes.DEFAULT_TYPE):
    photo = update.message.photo[-1]
    user = update.message.from_user
    await context.bot.send_photo(
        ADMIN_ID,
        photo.file_id,
        caption=f"طلب جديد من @{user.username}\nID: {user.id}",
        reply_markup=InlineKeyboardMarkup([
            [
                InlineKeyboardButton("✅ تأكيد", callback_data=f"ok_{user.id}"),
                InlineKeyboardButton("❌ رفض", callback_data=f"no_{user.id}")
            ]
        ])
    )

# إجراءات المشرف (موافقة أو رفض)
async def admin_action(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    action, user_id = query.data.split("_")
    user_id = int(user_id)

    if action == "ok":
        await context.bot.send_document(user_id, open(PRODUCT_FILE, "rb"))
        await query.message.reply_text("✅ تم إرسال المنتج")
    else:
        await context.bot.send_message(user_id, "❌ تم رفض الطلب")

# إعداد التطبيق
app = ApplicationBuilder().token(BOT_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(buy, pattern="buy"))
app.add_handler(MessageHandler(filters.PHOTO, proof))
app.add_handler(CallbackQueryHandler(admin_action, pattern="ok_|no_"))

# تشغيل البوت
app.run_polling()
