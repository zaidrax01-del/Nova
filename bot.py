import asyncio
import random
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ChatPermissions
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters

TOKEN = "8687766716:AAGNQyTMnDkrumcBH_m0298s_bAKp4kke2Y"

# BOT TYPE
# main = main bot
# community = community protection bot
BOT_TYPE = "community"

WELCOME_TEXT = "Welcome to Nova Community 🚀"
WELCOME_IMAGE = None

FILTERS = {}
WARNINGS = {}
LEADERBOARD = {}
USER_MESSAGES = {}

FLOOD_LIMIT = 10
MUTE_TIME = 60


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if BOT_TYPE == "main":
        keyboard = [[
            InlineKeyboardButton("Help", callback_data="help"),
            InlineKeyboardButton("Add to Group", url=f"https://t.me/{context.bot.username}?startgroup=true")
        ]]
    else:
        keyboard = [[
            InlineKeyboardButton("Help", callback_data="help"),
            InlineKeyboardButton("Configure", callback_data="configure")
        ]]

    markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(WELCOME_TEXT, reply_markup=markup)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    text = """
Commands:

/filter word response
/block word
/tagall
/mute
/ban
/warn
/report
/setwelcome
/setwelcomeimg
/lb
"""

    await context.bot.send_message(update.effective_user.id, text)


async def set_welcome(update: Update, context: ContextTypes.DEFAULT_TYPE):

    global WELCOME_TEXT
    text = " ".join(context.args)

    if text:
        WELCOME_TEXT = text
        await update.message.reply_text("Welcome message updated")


async def set_welcome_img(update: Update, context: ContextTypes.DEFAULT_TYPE):

    global WELCOME_IMAGE

    if update.message.photo:
        file = update.message.photo[-1].file_id
        WELCOME_IMAGE = file
        await update.message.reply_text("Welcome image set")


async def new_member(update: Update, context: ContextTypes.DEFAULT_TYPE):

    for member in update.message.new_chat_members:

        if member.is_bot:
            return

        if WELCOME_IMAGE:
            await context.bot.send_photo(
                update.effective_chat.id,
                WELCOME_IMAGE,
                caption=f"{WELCOME_TEXT}\n{member.mention_html()}",
                parse_mode="HTML"
            )

        else:

            await update.message.reply_text(
                f"{WELCOME_TEXT}\n{member.mention_html()}",
                parse_mode="HTML"
            )


async def filter_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if len(context.args) < 2:
        return

    word = context.args[0].lower()
    response = " ".join(context.args[1:])

    FILTERS[word] = response

    await update.message.reply_text("Filter added")


async def block(update: Update, context: ContextTypes.DEFAULT_TYPE):

    word = context.args[0].lower()

    if word in FILTERS:
        del FILTERS[word]

    await update.message.reply_text("Filter removed")


async def monitor(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if not update.message.text:
        return

    user = update.message.from_user
    text = update.message.text.lower()

    last, count = USER_MESSAGES.get(user.id, ("", 0))

    if text == last:
        count += 1
    else:
        count = 1

    USER_MESSAGES[user.id] = (text, count)

    if count > FLOOD_LIMIT:

        await update.message.chat.restrict_member(
            user.id,
            ChatPermissions(can_send_messages=False),
            until_date=MUTE_TIME
        )

        await update.message.reply_text("User muted for spam")

    for word in FILTERS:

        if word in text:

            await update.message.reply_text(
                f"{FILTERS[word]}"
            )


async def tagall(update: Update, context: ContextTypes.DEFAULT_TYPE):

    members = []

    async for member in context.bot.get_chat_administrators(update.effective_chat.id):
        members.append(member.user.mention_html())

    text = " ".join(members)

    await update.message.reply_text(text, parse_mode="HTML")


async def warn(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user = update.message.reply_to_message.from_user

    WARNINGS[user.id] = WARNINGS.get(user.id, 0) + 1

    await update.message.reply_text(f"{user.first_name} warned")


async def ban(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user = update.message.reply_to_message.from_user

    await update.message.chat.ban_member(user.id)

    await update.message.reply_text("User banned")


async def mute(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user = update.message.reply_to_message.from_user

    await update.message.chat.restrict_member(
        user.id,
        ChatPermissions(can_send_messages=False),
        until_date=60
    )

    await update.message.reply_text("User muted")


async def leaderboard(update: Update, context: ContextTypes.DEFAULT_TYPE):

    text = "Leaderboard\n"

    for user in LEADERBOARD:

        text += f"{user} : {LEADERBOARD[user]}\n"

    await update.message.reply_text(text)


async def callback(update: Update, context: ContextTypes.DEFAULT_TYPE):

    q = update.callback_query
    await q.answer()

    if q.data == "help":
        await help_command(update, context)

    if q.data == "configure":

        await q.edit_message_text(
            "Configure Settings\n"
            "Use commands to configure bot."
        )


app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("help", help_command))
app.add_handler(CommandHandler("filter", filter_command))
app.add_handler(CommandHandler("block", block))
app.add_handler(CommandHandler("tagall", tagall))
app.add_handler(CommandHandler("warn", warn))
app.add_handler(CommandHandler("ban", ban))
app.add_handler(CommandHandler("mute", mute))
app.add_handler(CommandHandler("lb", leaderboard))
app.add_handler(CommandHandler("setwelcome", set_welcome))
app.add_handler(MessageHandler(filters.PHOTO, set_welcome_img))
app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, new_member))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, monitor))
app.add_handler(CallbackQueryHandler(callback))

print("Bot running...")

app.run_polling()