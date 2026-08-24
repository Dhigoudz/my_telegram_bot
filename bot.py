import os
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters
from flask import Flask, request

# Retrieve your Bot Token from environment variables (secured for cloud deployment)
TOKEN = os.environ.get("BOT_TOKEN")
PORT = int(os.environ.get("PORT", 5000))

# Initialize the Flask web server (required for cloud webhooks)
app = Flask(__name__)

# Initialize the Telegram bot application
application = Application.builder().token(TOKEN).build()

# Define what happens when a user sends /start
async def start(command_update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_name = command_update.effective_user.first_name
    await command_update.message.reply_text(f"Hello {user_name}! Your cloud bot is up and running 24/7! 🚀")

# Define what happens when a user sends a normal text message
async def echo(message_update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = message_update.message.text
    await message_update.message.reply_text(f"You said: {user_text}")

# Register your command and message handlers
application.add_handler(CommandHandler("start", start))
application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), echo))

@app.route(f"/{TOKEN}", methods=["POST"])
def webhook():
    """Handle incoming updates from Telegram via webhook."""
    update = Update.de_json(request.get_json(force=True), application.bot)
    application.update_queue.put_nowait(update)
    return "ok", 200

@app.route("/", methods=["GET"])
def index():
    return "Bot is running live on the cloud!", 200

if __name__ == "__main__":
    # Initialize bot application before running the server
    application.initialize()
    application.start()
    
    # Run Flask web server
    app.run(host="0.0.0.0", port=PORT)
