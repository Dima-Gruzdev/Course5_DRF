import logging

from django.conf import settings
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from users.models import User

logging.basicConfig(level=logging.INFO)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_tg = update.effective_user
    full_name = user_tg.full_name

    try:
        if context.args:
            user_id = int(context.args[0])
            user = User.objects.get(id=user_id)
            user.telegram_id = str(user_tg.id)
            user.save()
            await update.message.reply_text(
                f"Привет, {full_name}! Ты успешно привязал аккаунт {user.email} к боту."
            )
        else:
            await update.message.reply_text(
                f"Привет, {full_name}! Чтобы привязать аккаунт, перейди по ссылке из приложения."
            )
    except (ValueError, User.DoesNotExist):
        await update.message.reply_text(
            "Не удалось найти пользователя. Убедитесь, что вы перешли по правильной ссылке."
        )


def run_telegram_bot():
    """Запуск бота (вызывается в отдельном процессе)"""
    app = Application.builder().token(settings.TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))

    print("🚀 Telegram-бот запущен...")
    app.run_polling()
