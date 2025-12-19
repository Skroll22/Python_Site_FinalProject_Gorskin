from django.contrib.auth.decorators import user_passes_test
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404
from rentals.models import ClothingItem


def owner_required(view_func):
    """Декоратор для проверки, что пользователь - владелец объявления"""

    def wrapper(request, *args, **kwargs):
        item_id = kwargs.get('pk') or kwargs.get('item_pk')
        if item_id:
            item = get_object_or_404(ClothingItem, pk=item_id)
            if item.owner != request.user:
                return HttpResponseForbidden("У вас нет прав для выполнения этого действия")
        return view_func(request, *args, **kwargs)

    return wrapper


def renter_required(view_func):
    """Декоратор для проверки, что пользователь - арендатор"""

    def wrapper(request, *args, **kwargs):
        if not hasattr(request.user, 'profile'):
            return HttpResponseForbidden("Заполните профиль для доступа к этой функции")

        user_type = request.user.profile.user_type
        if user_type not in ['renter', 'both']:
            return HttpResponseForbidden("Эта функция доступна только арендаторам")

        return view_func(request, *args, **kwargs)

    return wrapper


def verified_email_required(view_func):
    """Декоратор для проверки подтвержденного email"""

    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return HttpResponseForbidden("Требуется авторизация")

        if not request.user.profile.email_verified:
            return HttpResponseForbidden("Подтвердите email для доступа к этой функции")

        return view_func(request, *args, **kwargs)

    return wrapper