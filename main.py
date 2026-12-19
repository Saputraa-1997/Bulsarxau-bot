import os
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

TOKEN = os.getenv("TELEGRAM_TOKEN")
CHANNEL_ID = "@Bulsarxau"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Selamat datang di BulsarXau!\n\n"
        "Bot sinyal XAUUSD resmi dari BulsarXau.\n"
        "Ketik /help untuk lihat perintah."
    )

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📋 Perintah BulsarXau:\n"
        "/start - Mulai bot\n"
        "/signal - Contoh format sinyal XAUUSD\n"
        "/test - Tes kirim ke channel"
    )

async def signal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🥇 XAUUSD - BulsarXau SIGNAL\n\n"
        "Direction: BUY\n"
        "Entry: 3731.0\n"
        "SL: 3718.0\n"
        "TP1: 3760.0\n"
        "TP2: 3780.0\n\n"
        "⚠️ Bukan ajakan beli/jual. Kelola risiko kamu."
    )

async def test(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_message(
        chat_id=CHANNEL_ID,
        text="✅ Tes Bot BulsarXau BERHASIL connect ke channel @Bulsarxau!"
    )
    await update.message.reply_text("Terkirim ke channel, cek @Bulsarxau!")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("signal", signal))
    app.add_handler(CommandHandler("test", test))
    print("Bot BulsarXau jalan...")
    app.run_polling()

if __name__ == "__main__":
    main()
