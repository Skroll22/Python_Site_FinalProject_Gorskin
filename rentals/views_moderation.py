from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import ClothingItem


def moderator_required(view_func):
    """Декоратор для проверки прав модератора"""

    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            messages.error(request, 'У вас нет прав для модерации объявлений!')
            return redirect('home')
        return view_func(request, *args, **kwargs)

    return wrapper


@login_required
@moderator_required
def moderation_dashboard(request):
    """Дашборд модератора"""
    # Статистика
    pending_count = ClothingItem.objects.filter(status='pending').count()
    approved_count = ClothingItem.objects.filter(status='approved').count()
    rejected_count = ClothingItem.objects.filter(status='rejected').count()

    # Очередь модерации
    pending_items = ClothingItem.objects.filter(status='pending').select_related('owner', 'category')

    context = {
        'pending_count': pending_count,
        'approved_count': approved_count,
        'rejected_count': rejected_count,
        'pending_items': pending_items,
    }
    return render(request, 'rentals/moderation/dashboard.html', context)


@login_required
@moderator_required
def moderation_queue(request):
    """Очередь модерации"""
    items = ClothingItem.objects.filter(status='pending').select_related('owner', 'category')

    context = {
        'items': items,
    }
    return render(request, 'rentals/moderation/queue.html', context)


@login_required
@moderator_required
def approve_item(request, pk):
    """Одобрение объявления"""
    item = get_object_or_404(ClothingItem, pk=pk)
    item.status = 'approved'
    item.save()

    messages.success(request, f'Объявление "{item.title}" одобрено!')
    return redirect('moderation_queue')


@login_required
@moderator_required
def reject_item(request, pk):
    """Отклонение объявления"""
    item = get_object_or_404(ClothingItem, pk=pk)
    item.status = 'rejected'
    item.save()

    messages.success(request, f'Объявление "{item.title}" отклонено!')
    return redirect('moderation_queue')


@login_required
@moderator_required
def moderation_stats(request):
    """Статистика модерации"""
    from django.db.models import Count
    from django.utils import timezone
    from datetime import timedelta

    # Статистика за последние 7 дней
    week_ago = timezone.now() - timedelta(days=7)

    stats = ClothingItem.objects.filter(
        created_at__gte=week_ago
    ).values('status').annotate(count=Count('id'))

    context = {
        'stats': stats,
        'total_items': ClothingItem.objects.count(),
        'pending_items': ClothingItem.objects.filter(status='pending').count(),
    }
    return render(request, 'rentals/moderation/stats.html', context)