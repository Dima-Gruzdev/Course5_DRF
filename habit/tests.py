from django.contrib.auth import get_user_model

from rest_framework.test import APITestCase
from rest_framework import status
from habit.models import Habit


User = get_user_model()


class HabitAPITest(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="user@example.com",
            password="pass123"
        )
        self.other_user = User.objects.create_user(
            email="other@example.com",
            password="pass123"
        )
        self.client.force_authenticate(self.user)

    def test_create_habit_authenticated(self):
        """Пользователь может создать привычку"""
        data = {
            "place": "Парк",
            "time": "08:00",
            "action": "Пробежка",
            "period": 1,
            "time_to_action": "00:02:00",
            "reward": "Мороженное"
        }
        response = self.client.post("/api/habits/", data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Habit.objects.count(), 1)
        self.assertEqual(Habit.objects.first().user, self.user)

    def test_list_own_habits(self):
        """Пользователь видит только свои привычки"""
        Habit.objects.create(
            user=self.user,
            place="Парк",
            time="08:00",
            action="Пробежка",
            period=1,
            time_to_action="00:02:00"
        )
        Habit.objects.create(
            user=self.other_user,
            place="Дом",
            time="07:00",
            action="Зарядка",
            period=1,
            time_to_action="00:02:00"
        )

        response = self.client.get("/api/habits/mine/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["action"], "Пробежка")

    def test_update_own_habit(self):
        """Можно редактировать свою привычку"""
        habit = Habit.objects.create(
            user=self.user,
            place="Дом",
            time="07:00",
            action="Медитация",
            period=1,
            time_to_action="00:01:30"
        )
        data = {"place": "Терраса"}
        response = self.client.patch(f"/api/habits/{habit.id}/", data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        habit.refresh_from_db()
        self.assertEqual(habit.place, "Терраса")

    def test_cannot_update_other_users_habit(self):
        """Нельзя редактировать чужую привычку"""
        habit = Habit.objects.create(
            user=self.other_user,
            place="Фитнес",
            time="06:00",
            action="Йога",
            period=1,
            time_to_action="00:02:00"
        )
        data = {"place": "Студия"}
        response = self.client.patch(f"/api/habits/{habit.id}/", data)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_own_habit(self):
        """Можно удалить свою привычку"""
        habit = Habit.objects.create(
            user=self.user,
            action="Чтение",
            period=1,
            time="20:00",
            time_to_action="00:02:00"
        )
        response = self.client.delete(f"/api/habits/{habit.id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Habit.objects.filter(id=habit.id).exists())

    def test_cannot_delete_other_users_habit(self):
        """Нельзя удалить чужую привычку"""
        habit = Habit.objects.create(
            user=self.other_user,
            action="Велопрогулка",
            period=1,
            time="18:00",
            time_to_action="00:02:00"
        )
        response = self.client.delete(f"/api/habits/{habit.id}/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_list_public_habits(self):
        """Все могут видеть публичные привычки"""
        Habit.objects.create(
            user=self.user,
            action="Пробежка",
            is_published=True,
            period=1,
            time="08:00",
            time_to_action="00:02:00"
        )
        Habit.objects.create(
            user=self.other_user,
            action="Йога",
            is_published=True,
            period=1,
            time="07:00",
            time_to_action="00:02:00"
        )

        self.client.logout()
        response = self.client.get("/api/habits/public/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 4)
