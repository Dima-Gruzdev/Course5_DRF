import asyncio

from celery import shared_task
from django.conf import settings
from telegram import Bot

bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)


@shared_task
def send_habit_reminder(habit_id):
    from habit.models import Habit

    try:
        habit = Habit.objects.get(id=habit_id)
        if not habit.user.telegram_id:
            return

        message = (
            f"⏰ Напоминание!\n\n"
            f"Пора выполнить привычку:\n"
            f"«{habit.action}»\n"
            f"📍 В: {habit.place}\n"
            f"🕒 Время: {habit.time}\n"
            f"🔁 Повторяется каждые {habit.frequency} дн."
        )

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(
            bot.send_message(chat_id=habit.user.telegram_id, text=message)
        )

        print(f"Напоминание отправлено: {habit.user.email}")

    except Habit.DoesNotExist:
        print(f"Привычка {habit_id} не найдена")
    except Exception as e:
        print(f"Ошибка отправки в Telegram: {e}")
