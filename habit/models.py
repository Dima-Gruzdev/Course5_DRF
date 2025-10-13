from datetime import datetime

import pytz
from django.conf import settings
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone


class Habit(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name="Создатель"
    )
    place = models.CharField(
        max_length=100,
        verbose_name="Место",
        help_text="Где будет выполняться привычка?",
    )
    time = models.TimeField(
        verbose_name="Время выполнения", help_text="В какое время выполнять привычку?"
    )
    action = models.CharField(max_length=100, verbose_name="Действие")
    is_pleasant = models.BooleanField(
        default=True, verbose_name="Признак приятной привычки"
    )
    connection_wont = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Связанная привычка",
        help_text="Укажите приятную привычку, которая следует за этой.",
    )
    period = models.PositiveIntegerField()
    reward = models.CharField(max_length=100, verbose_name="Вознаграждение")
    time_to_action = models.DurationField(
        default=timezone.timedelta(seconds=120), verbose_name="Время на выполнения"
    )
    is_published = models.BooleanField(
        default=True,
        verbose_name="Признак публичности",
        help_text="Можно ли показывать эту привычку другим?",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")

    def __str__(self):
        return f"{self.user}: {self.action} в {self.time} в {self.place}"

    class Meta:
        verbose_name = "Привычка"
        verbose_name_plural = "Привычки"


receiver(post_save, sender="habit.Habit")


def schedule_habit_reminder(sender, instance, created, **kwargs):

    if created:
        from habit.task import send_habit_reminder

        user_tz = pytz.timezone("Europe/Moscow")
        now = datetime.now(user_tz)

        reminder_time = datetime.combine(now.date(), instance.time)
        reminder_time = user_tz.localize(reminder_time)

        if reminder_time < now:
            reminder_time += datetime.timedelta(days=1)
        delay = (reminder_time - now).total_seconds()

        send_habit_reminder.apply_async(
            (instance.id,), countdown=int(delay), retry_kwargs={"max_retries": 3}
        )

        if instance.frequency > 0:
            pass
