from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from .forms import CustomUserCreationForm, UserProfileForm, UserUpdateForm


def register(request):
    """Регистрация нового пользователя"""
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()

            # Автоматический вход после регистрации
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password1')
            user = authenticate(username=username, password=password)

            if user is not None:
                login(request, user)
                messages.success(request, f'Аккаунт успешно создан для {username}! Добро пожаловать!')
                return redirect('home')
            else:
                messages.error(request, 'Ошибка автоматического входа. Пожалуйста, войдите вручную.')
                return redirect('login')
        else:
            # Показываем ошибки формы
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{form.fields[field].label}: {error}')
    else:
        form = CustomUserCreationForm()

    return render(request, 'users/register.html', {'form': form})

@login_required
def profile(request):
    """Профиль пользователя"""
    user = request.user
    user_items = user.clothing_items.filter(status='approved')[:5]
    rental_requests = user.rental_requests.all()[:5]
    received_requests_count = user.clothing_items.filter(
        rental_requests__status='pending'
    ).count()

    # Обновляем рейтинг
    user.profile.rating = user.profile.calculate_rating()
    user.profile.save()

    context = {
        'user': user,
        'user_items': user_items,
        'rental_requests': rental_requests,
        'received_requests_count': received_requests_count,
    }
    return render(request, 'users/profile.html', context)


@login_required
def edit_profile(request):
    """Редактирование профиля"""
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = UserProfileForm(request.POST, request.FILES, instance=request.user.profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Ваш профиль успешно обновлен!')
            return redirect('profile')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = UserProfileForm(instance=request.user.profile)

    context = {
        'user_form': user_form,
        'profile_form': profile_form,
    }
    return render(request, 'users/edit_profile.html', context)


@login_required
def change_password(request):
    """Изменение пароля"""
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Не разлогиниваем пользователя
            messages.success(request, 'Ваш пароль был успешно изменен!')
            return redirect('profile')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки ниже.')
    else:
        form = PasswordChangeForm(request.user)

    context = {'form': form}
    return render(request, 'users/change_password.html', context)


@login_required
def dashboard(request):
    """Личный кабинет пользователя"""
    user = request.user

    # Статистика
    my_items_count = user.clothing_items.count()
    active_rentals_count = user.rental_requests.filter(status='approved').count()
    pending_requests_count = user.rental_requests.filter(status='pending').count()

    # Последние активности
    recent_items = user.clothing_items.order_by('-created_at')[:3]
    recent_requests = user.rental_requests.order_by('-created_at')[:3]

    context = {
        'user': user,
        'my_items_count': my_items_count,
        'active_rentals_count': active_rentals_count,
        'pending_requests_count': pending_requests_count,
        'recent_items': recent_items,
        'recent_requests': recent_requests,
    }
    return render(request, 'users/dashboard.html', context)