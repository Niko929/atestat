# create_test_user.py
from django.contrib.auth import get_user_model

User = get_user_model()

# Создаем активного пользователя
active_user = User.objects.create_user(
    username='active_employee',
    password='password123',
    email='employee@company.com',
    is_active=True
)

# Создаем неактивного пользователя
inactive_user = User.objects.create_user(
    username='inactive_employee',
    password='password123',
    email='inactive@company.com',
    is_active=False  # Не будет иметь доступ к API
)