from rest_framework.test import APITestCase
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

from users.models import User


class UserAuthAPITest(APITestCase):
    def setUp(self):
        self.register_url = '/api/users/register/'
        self.login_url = '/api/users/login/'
        self.refresh_url = '/api/users/refresh/'

        self.user_data = {
            'email': 'testuser@example.com',
            'password': 'strongpass123'
        }

    def test_register_user_success(self):
        """Пользователь может зарегистрироваться по email"""
        response = self.client.post(self.register_url, self.user_data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(email=self.user_data['email']).exists())
        self.assertIn('tokens', response.data)
        self.assertIn('access', response.data['tokens'])
        self.assertIn('refresh', response.data['tokens'])

        user = User.objects.get(email=self.user_data['email'])
        self.assertTrue(user.check_password(self.user_data['password']))

    def test_register_user_missing_password(self):
        """Ошибка при регистрации без пароля"""
        data = {'email': 'new@example.com'}
        response = self.client.post(self.register_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('password', response.data)

    def test_register_duplicate_email(self):
        """Нельзя зарегистрировать существующий email"""

        self.client.post(self.register_url, self.user_data)
        response = self.client.post(self.register_url, self.user_data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('email', response.data)

    def test_login_wrong_password(self):
        """Вход с неправильным паролем запрещён"""
        User.objects.create_user(**self.user_data)
        wrong_data = {
            'email': self.user_data['email'],
            'password': 'wrongpass'
        }
        response = self.client.post(self.login_url, wrong_data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn('error', response.data)

    def test_login_nonexistent_user(self):
        """Вход с несуществующим пользователем невозможен"""
        response = self.client.post(self.login_url, self.user_data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_refresh_token_success(self):
        """Можно обновить access-токен через refresh"""
        user = User.objects.create_user(**self.user_data)
        refresh = RefreshToken.for_user(user)
        response = self.client.post(self.refresh_url, {'refresh': str(refresh)})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)

    def test_refresh_token_invalid(self):
        """Обновление с неверным refresh-токеном должно быть отклонено"""
        response = self.client.post(self.refresh_url, {'refresh': 'invalid.token.here'})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
