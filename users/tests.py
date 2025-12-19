"""
Юнит-тесты для приложения users
"""
from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse

from users.models import UserProfile
from users.forms import CustomUserCreationForm, UserProfileForm, UserUpdateForm


class UserTests(TestCase):
    """Тесты функционала пользователей"""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            first_name='Тест',
            last_name='Пользователь'
        )

    def test_user_profile_creation_signal(self):
        """Тест автоматического создания профиля пользователя"""
        new_user = User.objects.create_user(
            username='newuser',
            email='new@example.com',
            password='newpass123'
        )

        # Проверяем, что профиль был создан
        self.assertTrue(hasattr(new_user, 'profile'))
        self.assertIsInstance(new_user.profile, UserProfile)

    def test_user_profile_str(self):
        """Тест строкового представления профиля пользователя"""
        profile = self.user.profile
        self.assertEqual(str(profile), f"{self.user.username} Profile")

    def test_user_profile_calculate_rating_empty(self):
        """Тест расчета рейтинга при отсутствии отзывов"""
        rating = self.user.profile.calculate_rating()
        self.assertEqual(rating, 0.00)

    def test_user_registration_form_valid(self):
        """Тест формы регистрации пользователя с валидными данными"""
        form_data = {
            'username': 'formuser',
            'email': 'form@example.com',
            'first_name': 'Форма',
            'last_name': 'Пользователь',
            'password1': 'FormPass123!',
            'password2': 'FormPass123!',
        }

        form = CustomUserCreationForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_user_registration_form_duplicate_email(self):
        """Тест формы регистрации с дублирующимся email"""
        form_data = {
            'username': 'anotheruser',
            'email': 'test@example.com',  # Уже существует
            'first_name': 'Другой',
            'last_name': 'Пользователь',
            'password1': 'AnotherPass123!',
            'password2': 'AnotherPass123!',
        }

        form = CustomUserCreationForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)

    def test_user_profile_form_valid(self):
        """Тест формы профиля пользователя с валидными данными"""
        form_data = {
            'phone_number': '+79991112233',
            'user_type': 'both',
            'location': 'Город формы',
            'bio': 'Текст описания формы',
        }

        form = UserProfileForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_user_update_form_valid(self):
        """Тест формы обновления пользователя с валидными данными"""
        form_data = {
            'first_name': 'ОбновленноеИмя',
            'last_name': 'ОбновленнаяФамилия',
            'email': 'updated@example.com',
        }

        form = UserUpdateForm(data=form_data, instance=self.user)
        self.assertTrue(form.is_valid())

    def test_user_login(self):
        """Тест функционала входа пользователя"""
        # Тест успешного входа
        login_success = self.client.login(username='testuser', password='testpass123')
        self.assertTrue(login_success)

        # Тест неудачного входа
        login_failed = self.client.login(username='testuser', password='wrongpassword')
        self.assertFalse(login_failed)