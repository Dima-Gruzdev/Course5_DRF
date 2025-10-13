from rest_framework import serializers

from .models import Habit
from .validators import validate_habit_fields, validate_related_habit


class HabitSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Habit
        fields = [
            "id",
            "user",
            "place",
            "time",
            "action",
            "is_pleasant",
            "connection_wont",
            "period",
            "reward",
            "time_to_action",
            "is_published",
            "created_at",
        ]

    def validate(self, data):
        reward = data.get("reward")
        connection_wont = data.get("connection_wont")
        is_pleasant = data.get("is_pleasant", False)
        user = self.context["request"].user

        if connection_wont and connection_wont.user != user:
            raise serializers.ValidationError(
                {
                    "connection_wont": "Вы можете указывать только свои приятные привычки."
                }
            )
        try:
            validate_habit_fields(
                reward=reward, connection_wont=connection_wont, is_pleasant=is_pleasant
            )
        except Exception as e:
            raise serializers.ValidationError(str(e))

        if connection_wont:
            try:
                validate_related_habit(connection_wont)
            except Exception as e:
                raise serializers.ValidationError({"related_habit": str(e)})

        return data

    def create(self, validated_data):
        validated_data["user"] = self.context["request"].user
        return super().create(validated_data)
