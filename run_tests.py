#!/usr/bin/env python
"""
Скрипт для запуска всех тестов проекта аренды одежды
"""
import os
import sys
import django
from django.test.utils import get_runner
from django.conf import settings


def run_tests():
    """Запуск всех Django-тестов"""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'clothing_rental_project.settings')
    django.setup()

    # Конфигурация тестовой базы данных
    settings.DATABASES['default'] = {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': ':memory:',
        'ATOMIC_REQUESTS': False,  # Отключаем атомарные запросы для тестов
    }

    # Для тестов отключаем сложные валидаторы паролей
    settings.PASSWORD_HASHERS = [
        'django.contrib.auth.hashers.MD5PasswordHasher',
    ]

    TestRunner = get_runner(settings)
    test_runner = TestRunner(
        verbosity=2,
        interactive=True,
        failfast=False
    )

    # Запуск тестов для всех приложений
    failures = test_runner.run_tests([
        'rentals',
        'users',
    ])

    sys.exit(bool(failures))


if __name__ == '__main__':
    run_tests()