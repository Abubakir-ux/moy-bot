import logging
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    filters, ContextTypes, ConversationHandler
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- Holat bosqichlari ---
MARKA, MODEL, OLDINGI_MOY = range(3)

# --- Ma'lumotlar bazasi ---
MOSHINALAR = {
    "Chevrolet": {
        "modellar": ["Malibu", "Onix", "Tracker", "Captiva", "Equinox", "Lacetti", "Nexia", "Cobalt", "Spark"],
        "moy": {
            "Malibu":   {"hajm": 5.5, "km": 10000, "tavsiya": ["5W-30", "0W-20"]},
            "Onix":     {"hajm": 3.5, "km": 10000, "tavsiya": ["5W-30", "0W-20"]},
            "Tracker":  {"hajm": 4.2, "km": 10000, "tavsiya": ["5W-30", "0W-30"]},
            "Captiva":  {"hajm": 5.5, "km": 10000, "tavsiya": ["5W-40", "5W-30"]},
            "Equinox":  {"hajm": 5.0, "km": 10000, "tavsiya": ["5W-30", "0W-20"]},
            "Lacetti":  {"hajm": 3.5, "km":  8000, "tavsiya": ["5W-40", "10W-40"]},
            "Nexia":    {"hajm": 3.3, "km":  8000, "tavsiya": ["10W-40", "5W-40"]},
            "Cobalt":   {"hajm": 3.5, "km": 10000, "tavsiya": ["5W-30", "5W-40"]},
            "Spark":    {"hajm": 3.0, "km":  8000, "tavsiya": ["5W-30", "0W-20"]},
        }
    },
    "BMW": {
        "modellar": ["3 Seriya", "5 Seriya", "7 Seriya", "X5", "X3", "X6"],
        "moy": {
            "3 Seriya": {"hajm": 5.0, "km": 15000, "tavsiya": ["0W-30", "5W-30"]},
            "5 Seriya": {"hajm": 6.5, "km": 15000, "tavsiya": ["0W-30", "0W-40"]},
            "7 Seriya": {"hajm": 8.0, "km": 15000, "tavsiya": ["0W-40", "5W-40"]},
            "X5":       {"hajm": 8.5, "km": 15000, "tavsiya": ["0W-40", "5W-40"]},
            "X3":       {"hajm": 6.5, "km": 15000, "tavsiya": ["0W-30", "5W-30"]},
            "X6":       {"hajm": 8.5, "km": 15000, "tavsiya": ["0W-40", "5W-40"]},
        }
    },
    "Mercedes": {
        "modellar": ["C-Class", "E-Class", "S-Class", "GLE", "GLC", "A-Class"],
        "moy": {
            "C-Class": {"hajm": 6.5, "km": 15000, "tavsiya": ["5W-40", "0W-40"]},
            "E-Class": {"hajm": 7.0, "km": 15000, "tavsiya": ["5W-40", "0W-40"]},
            "S-Class": {"hajm": 8.5, "km": 15000, "tavsiya": ["0W-40", "5W-50"]},
            "GLE":     {"hajm": 8.5, "km": 15000, "tavsiya": ["5W-40", "0W-40"]},
            "GLC":     {"hajm": 6.5, "km": 15000, "tavsiya": ["5W-30", "0W-30"]},
            "A-Class": {"hajm": 5.5, "km": 12000, "tavsiya": ["5W-30", "0W-30"]},
        }
    }
}

MOY_TURLARI = ["5W-30", "5W-40", "0W-20", "0W-30", "0W-40", "10W-40", "Bilmayman"]


# ===================== HANDLERLAR =====================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Salom! *MoyBot* ga xush kelibsiz! 🚗\n\n"
        "Men sizga moshinangiz moyini qachon va qanday almashtirish kerakligini aytaman.",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardMarkup(
            [["🚀 Boshlash"]], resize_keyboard=True
        )
    )
    return MARKA


async def marka_tanlash(update: Update, context: ContextTypes.DEFAULT_TYPE):
    markalar = [[m] for m in MOSHINALAR.keys()]
    await update.message.reply_text(
        "🚘 *Moshinangizning markasini tanlang:*",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardMarkup(markalar, resize_keyboard=True)
    )
    return MARKA


async def marka_qabul(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tanlov = update.message.text.strip()
    if tanlov not in MOSHINALAR:
        await update.message.reply_text("❌ Iltimos, pastdagi tugmalardan birini tanlang.")
        return MARKA

    context.user_data["marka"] = tanlov
    modellar = [[m] for m in MOSHINALAR[tanlov]["modellar"]]

    await update.message.reply_text(
        f"✅ *{tanlov}* tanlandi!\n\n🚗 Endi modelni tanlang:",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardMarkup(modellar, resize_keyboard=True)
    )
    return MODEL


async def model_qabul(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tanlov = update.message.text.strip()
    marka = context.user_data.get("marka")

    if tanlov not in MOSHINALAR[marka]["modellar"]:
        await update.message.reply_text("❌ Iltimos, pastdagi tugmalardan birini tanlang.")
        return MODEL

    context.user_data["model"] = tanlov
    moy_turlari = [[m] for m in MOY_TURLARI]

    await update.message.reply_text(
        f"🛢 *{marka} {tanlov}* tanlandi!\n\n"
        "Oldin qaysi turdagi moy ishlatilgan edi?",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardMarkup(moy_turlari, resize_keyboard=True)
    )
    return OLDINGI_MOY


async def oldingi_moy_qabul(update: Update, context: ContextTypes.DEFAULT_TYPE):
    oldingi = update.message.text.strip()
    marka = context.user_data.get("marka")
    model = context.user_data.get("model")

    info = MOSHINALAR[marka]["moy"][model]
    tavsiya = info["tavsiya"]
    hajm = info["hajm"]
    km = info["km"]

    # Oldingi moy tavsiya ichidami?
    if oldingi in tavsiya:
        moy_xabar = f"✅ Siz ishlatgan *{oldingi}* moy mos keladi! Davom ettirish mumkin."
    elif oldingi == "Bilmayman":
        moy_xabar = f"ℹ️ Tavsiya etilgan moyni qo'llashing mumkin."
    else:
        moy_xabar = (
            f"⚠️ Siz avval *{oldingi}* ishlatgansiz.\n"
            f"Bu marka uchun *{' yoki '.join(tavsiya)}* ko'proq mos keladi."
        )

    javob = (
        f"📋 *{marka} {model}* uchun moy ma'lumoti:\n\n"
        f"🛢 Moy hajmi: *{hajm} litr*\n"
        f"📏 Almashtirish: har *{km:,} km* da\n"
        f"✅ Tavsiya etilgan moy: *{' / '.join(tavsiya)}*\n\n"
        f"{moy_xabar}\n\n"
        f"🔧 Boshqa mashina uchun /start bosing!"
    )

    await update.message.reply_text(
        javob,
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardRemove()
    )
    return ConversationHandler.END


async def bekor(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "❌ Bekor qilindi. Qaytadan boshlash uchun /start bosing.",
        reply_markup=ReplyKeyboardRemove()
    )
    return ConversationHandler.END


# ===================== MAIN =====================

def main():
    TOKEN = "BU_YERGA_BOT_TOKENINGIZNI_KIRITING"

    app = Application.builder().token(TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[
            CommandHandler("start", start),
            MessageHandler(filters.Regex("^🚀 Boshlash$"), marka_tanlash),
        ],
        states={
            MARKA: [
                MessageHandler(filters.Regex("^🚀 Boshlash$"), marka_tanlash),
                MessageHandler(filters.TEXT & ~filters.COMMAND, marka_qabul),
            ],
            MODEL: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, model_qabul),
            ],
            OLDINGI_MOY: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, oldingi_moy_qabul),
            ],
        },
        fallbacks=[CommandHandler("bekor", bekor)],
    )

    app.add_handler(conv_handler)

    print("✅ Bot ishga tushdi...")
    app.run_polling()


if __name__ == "__main__":
    main()
