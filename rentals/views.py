from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Avg
from django.core.paginator import Paginator
from django.utils import timezone

from .models import ClothingItem, Category, RentalRequest, Review, ClothingImage
from .forms import ClothingItemForm, RentalRequestForm, ReviewForm, ClothingItemWithImagesForm
from users.decorators import owner_required, renter_required, verified_email_required


def home(request):
    """Главная страница с поиском и популярными объявлениями"""
    '''featured_items = ClothingItem.objects.filter(
        status='approved',
        is_available=True
    ).order_by('-created_at')[:8]

    categories = Category.objects.all()[:6]'''

    context = {
        'featured_items': [],
        'categories': [],
    }
    return render(request, 'rentals/home.html', context)


def clothing_list(request):
    """Список всех объявлений с фильтрацией"""
    items = ClothingItem.objects.filter(status='approved', is_available=True)

    # Фильтрация по поисковому запросу
    query = request.GET.get('q')
    if query:
        items = items.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(brand__icontains=query)
        )

    # Фильтрация по категории
    category_slug = request.GET.get('category')
    if category_slug:
        items = items.filter(category__slug=category_slug)

    # Фильтрация по цене
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    if min_price:
        items = items.filter(price_per_day__gte=min_price)
    if max_price:
        items = items.filter(price_per_day__lte=max_price)

    # Фильтрация по местоположению
    location = request.GET.get('location')
    if location:
        items = items.filter(location__icontains=location)

    # Сортировка
    sort = request.GET.get('sort', '-created_at')
    items = items.order_by(sort)

    # Пагинация
    paginator = Paginator(items, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    categories = Category.objects.all()

    context = {
        'page_obj': page_obj,
        'categories': categories,
        'search_query': query or '',
    }
    return render(request, 'rentals/clothing_list.html', context)


def clothing_detail(request, pk):
    """Детальная страница объявления"""
    try:
        from .models import ClothingItem
        if request.user.is_staff:
            item = ClothingItem.objects.get(pk=pk)
        else:
            item = ClothingItem.objects.get(pk=pk, status='approved')

        context = {'item': item}
    except ClothingItem.DoesNotExist:
        from django.http import Http404
        raise Http404("Товар не найден")
    except Exception as e:
        print(f"Ошибка базы данных: {e}")
        from django.http import Http404
        raise Http404("Товар не найден")



    # Проверяем, может ли пользователь оставить запрос на аренду
    can_rent = (request.user.is_authenticated and
                request.user != item.owner and
                item.is_available)

    # Похожие товары
    similar_items = ClothingItem.objects.filter(
        category=item.category,
        status='approved',
        is_available=True
    ).exclude(pk=pk)[:4]

    # Отзывы о владельце
    owner_reviews = Review.objects.filter(target_user=item.owner, is_verified=True)

    context = {
        'item': item,
        'can_rent': can_rent,
        'similar_items': similar_items,
        'owner_reviews': owner_reviews,
    }
    return render(request, 'rentals/clothing_detail.html', context)


@login_required
def create_clothing_item(request):
    """Создание нового объявления"""
    if request.method == 'POST':
        form = ClothingItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.owner = request.user
            item.status = 'pending'  # Отправляем на модерацию
            item.save()

            # Обработка нескольких изображений
            images = request.FILES.getlist('images')
            for i, image in enumerate(images):
                ClothingImage.objects.create(
                    clothing_item=item,
                    image=image,
                    is_main=(i == 0)  # Первое изображение - основное
                )

            messages.success(request, 'Объявление успешно создано и отправлено на модерацию!')
            return redirect('my_items')
    else:
        form = ClothingItemForm()

    context = {'form': form}
    return render(request, 'rentals/create_item.html', context)


@login_required
@owner_required
def update_clothing_item(request, pk):
    """Редактирование объявления"""
    item = get_object_or_404(ClothingItem, pk=pk, owner=request.user)

    if request.method == 'POST':
        form = ClothingItemForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, 'Объявление успешно обновлено!')
            return redirect('my_items')
    else:
        form = ClothingItemForm(instance=item)

    context = {
        'form': form,
        'item': item,
    }
    return render(request, 'rentals/create_item.html', context)


@login_required
def delete_clothing_item(request, pk):
    """Удаление объявления"""
    item = get_object_or_404(ClothingItem, pk=pk, owner=request.user)

    if request.method == 'POST':
        item.delete()
        messages.success(request, 'Объявление успешно удалено!')
        return redirect('my_items')

    return render(request, 'rentals/clothing_confirm_delete.html', {'item': item})


@login_required
def my_items(request):
    """Мои объявления"""
    items = ClothingItem.objects.filter(owner=request.user).order_by('-created_at')
    context = {'items': items}
    return render(request, 'rentals/my_items.html', context)


@renter_required
@login_required
def create_rental_request(request, item_pk):
    """Создание запроса на аренду"""
    item = get_object_or_404(ClothingItem, pk=item_pk, status='approved', is_available=True)

    # Проверяем, что пользователь не владелец
    if request.user == item.owner:
        messages.error(request, 'Вы не можете арендовать свой собственный товар!')
        return redirect('clothing_detail', pk=item_pk)

    if request.method == 'POST':
        form = RentalRequestForm(request.POST)
        if form.is_valid():
            rental_request = form.save(commit=False)
            rental_request.clothing_item = item
            rental_request.renter = request.user
            rental_request.save()

            messages.success(request, '✅ Запрос на аренду успешно отправлен!')
            return redirect('rental_requests')
    else:
        # Устанавливаем минимальную дату - завтра
        min_date = (timezone.now() + timezone.timedelta(days=1)).strftime('%Y-%m-%d')
        form = RentalRequestForm(initial={
            'start_date': min_date,
            'end_date': (timezone.now() + timezone.timedelta(days=2)).strftime('%Y-%m-%d')
        })
        form.fields['start_date'].widget.attrs['min'] = min_date
        form.fields['end_date'].widget.attrs['min'] = min_date

    context = {
        'form': form,
        'item': item,
    }
    return render(request, 'rentals/rental_request_form.html', context)


@login_required
def rental_requests(request):
    """Мои запросы на аренду (как арендатор)"""
    requests = RentalRequest.objects.filter(renter=request.user).select_related('clothing_item',
                                                                                'clothing_item__owner').order_by(
        '-created_at')
    context = {'rental_requests': requests}
    return render(request, 'rentals/rental_requests.html', context)


@login_required
def received_requests(request):
    """Запросы, полученные на мои объявления"""
    requests = RentalRequest.objects.filter(
        clothing_item__owner=request.user
    ).select_related('clothing_item', 'renter').order_by('-created_at')
    context = {'received_requests': requests}
    return render(request, 'rentals/received_requests.html', context)


@login_required
def update_rental_request_status(request, pk, status):
    """Обновление статуса запроса на аренду (подтверждение/отклонение)"""
    rental_request = get_object_or_404(
        RentalRequest,
        pk=pk,
        clothing_item__owner=request.user
    )

    if status in ['approved', 'rejected', 'cancelled']:
        rental_request.status = status
        rental_request.save()

        if status == 'approved':
            # Помечаем товар как арендованный
            rental_request.clothing_item.is_available = False
            rental_request.clothing_item.save()
            messages.success(request, '✅ Запрос на аренду подтвержден!')
        elif status == 'rejected':
            messages.success(request, '❌ Запрос на аренду отклонен!')
        elif status == 'cancelled':
            messages.success(request, '⚠️ Запрос на аренду отменен!')

    return redirect('received_requests')


@login_required
def rental_requests(request):
    """Мои запросы на аренду (как арендатор)"""
    requests = RentalRequest.objects.filter(renter=request.user).order_by('-created_at')
    context = {'rental_requests': requests}
    return render(request, 'rentals/rental_requests.html', context)


@login_required
def received_requests(request):
    """Запросы, полученные на мои объявления"""
    requests = RentalRequest.objects.filter(
        clothing_item__owner=request.user
    ).order_by('-created_at')
    context = {'received_requests': requests}
    return render(request, 'rentals/received_requests.html', context)


@login_required
def update_rental_request_status(request, pk, status):
    """Обновление статуса запроса на аренду (подтверждение/отклонение)"""
    rental_request = get_object_or_404(
        RentalRequest,
        pk=pk,
        clothing_item__owner=request.user
    )

    if status in ['approved', 'rejected']:
        rental_request.status = status
        rental_request.save()

        if status == 'approved':
            # Помечаем товар как арендованный
            rental_request.clothing_item.is_available = False
            rental_request.clothing_item.save()
            messages.success(request, 'Запрос на аренду подтвержден!')
        else:
            messages.success(request, 'Запрос на аренду отклонен!')

    return redirect('received_requests')


@login_required
def create_review(request, rental_pk):
    """Создание отзыва после аренды"""
    rental_request = get_object_or_404(
        RentalRequest,
        pk=rental_pk,
        status='completed'
    )

    # Проверяем, может ли пользователь оставить отзыв
    if request.user not in [rental_request.renter, rental_request.clothing_item.owner]:
        messages.error(request, 'Вы не можете оставить отзыв для этой аренды!')
        return redirect('rental_requests')

    # Определяем, кому оставляем отзыв
    target_user = (
        rental_request.clothing_item.owner
        if request.user == rental_request.renter
        else rental_request.renter
    )

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.rental_request = rental_request
            review.author = request.user
            review.target_user = target_user
            review.is_verified = True  # Подтвержденный отзыв
            review.save()

            messages.success(request, 'Отзыв успешно оставлен!')
            return redirect('rental_requests')
    else:
        form = ReviewForm()

    context = {
        'form': form,
        'rental_request': rental_request,
        'target_user': target_user,
    }
    return render(request, 'rentals/review_form.html', context)