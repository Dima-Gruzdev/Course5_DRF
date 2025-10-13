import datetime

from rest_framework.exceptions import ValidationError


def validate_time_to_complete(value):
    """Время выполнения не должно превышать 120 секунд."""
    if value > datetime.timedelta(seconds=120):
        raise ValidationError(
            "Время выполнения привычки не должно превышать 120 секунд (2 минуты)."
        )


def validate_frequency(value):
    """Периодичность не должна быть больше 7 дней."""
    if value > 7:
        raise ValidationError("Привычку нельзя выполнять реже, чем раз в 7 дней.")
    if value < 1:
        raise ValidationError("Периодичность должна быть не менее 1 дня.")


# Класс-валидатор для связанной привычки (может использоваться в форме/сериализаторе)
def validate_related_habit(habit):
    """Связанная привычка должна быть приятной."""
    if habit and not habit.is_pleasant:
        raise ValidationError(
            "Связанная привычка должна иметь признак 'приятной привычки'."
        )


# Общая функция-валидатор для модели (вызывается в model.clean())
def validate_habit_fields(reward, connection_wont, is_pleasant):
    """
    Проверяет логические ограничения между полями.
    Вызывается внутри метода clean() модели.
    """
    if reward and connection_wont:
        raise ValidationError(
            "Нельзя одновременно указывать вознаграждение и связанную привычку."
        )

    if is_pleasant:
        if reward:
            raise ValidationError("У приятной привычки не может быть вознаграждения.")
        if connection_wont:
            raise ValidationError(
                "У приятной привычки не может быть связанной привычки."
            )
