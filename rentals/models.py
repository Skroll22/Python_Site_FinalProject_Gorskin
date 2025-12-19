from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models.signals import post_save
from django.dispatch import receiver

from users.models import UserProfile


class ModeratedModel(models.Model):
    """Абстрактная модель для модерации"""
    MODERATION_STATUS = (
        ('pending', 'На модерации'),
        ('approved', 'Одобрено'),
        ('rejected', 'Отклонено'),
        ('needs_changes', 'Требует изменений'),
    )

    status = models.CharField(
        max_length=15,
        choices=MODERATION_STATUS,
        default='pending',
        verbose_name='Статус модерации'
    )
    moderation_date = models.DateTimeField(null=True, blank=True, verbose_name='Дата модерации')
    moderated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='moderated_%(class)ss',
        verbose_name='Модератор'
    )
    moderation_comment = models.TextField(blank=True, verbose_name='Комментарий модератора')
    rejection_reason = models.TextField(blank=True, verbose_name='Причина отклонения')

    class Meta:
        abstract = True


class Category(ModeratedModel):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='subcategories')

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['name']

    def __str__(self):
        return self.name


class ClothingItem(ModeratedModel):
    SIZE_CHOICES = (
        ('xs', 'XS'),
        ('s', 'S'),
        ('m', 'M'),
        ('l', 'L'),
        ('xl', 'XL'),
        ('xxl', 'XXL'),
        ('one_size', 'One Size'),
    )

    CONDITION_CHOICES = (
        ('new', 'Новое'),
        ('excellent', 'Отличное'),
        ('good', 'Хорошее'),
        ('satisfactory', 'Удовлетворительное'),
    )

    # Основная информация
    title = models.CharField(max_length=200, verbose_name='Название')
    description = models.TextField(verbose_name='Описание')
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='clothing_items')

    # Категории и характеристики
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='items')
    brand = models.CharField(max_length=100, blank=True, verbose_name='Бренд')
    size = models.CharField(max_length=10, choices=SIZE_CHOICES, verbose_name='Размер')
    color = models.CharField(max_length=50, verbose_name='Цвет')
    condition = models.CharField(max_length=15, choices=CONDITION_CHOICES, verbose_name='Состояние')

    # Цена и аренда
    price_per_day = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Цена за день')
    min_rental_days = models.PositiveIntegerField(default=1, verbose_name='Минимальный срок аренды')
    max_rental_days = models.PositiveIntegerField(default=30, verbose_name='Максимальный срок аренды')

    # Локация
    location = models.CharField(max_length=200, verbose_name='Местоположение')
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    # Доступность
    is_available = models.BooleanField(default=True, verbose_name='Доступно для аренды')
    is_featured = models.BooleanField(default=False, verbose_name='Рекомендуемое')

    # Даты
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Предмет одежды'
        verbose_name_plural = 'Предметы одежды'
        ordering = ['-created_at']
        permissions = [
            ("can_moderate", "Может модерировать объявления"),
            ("can_feature", "Может делать объявления рекомендуемыми"),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        """Автоматически обновляем дату модерации при изменении статуса"""
        if self.status in ['approved', 'rejected'] and not self.moderation_date:
            self.moderation_date = timezone.now()
        super().save(*args, **kwargs)

    @property
    def is_approved(self):
        return self.status == 'approved'

    @property
    def is_pending(self):
        return self.status == 'pending'


class ClothingImage(models.Model):
    clothing_item = models.ForeignKey(ClothingItem, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='clothing_images/')
    is_main = models.BooleanField(default=False)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Изображение одежды'
        verbose_name_plural = 'Изображения одежды'

    def __str__(self):
        return f"Image for {self.clothing_item.title}"

class RentalRequest(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Ожидает подтверждения'),
        ('approved', 'Подтверждено'),
        ('rejected', 'Отклонено'),
        ('cancelled', 'Отменено'),
        ('completed', 'Завершено'),
    )

    clothing_item = models.ForeignKey(ClothingItem, on_delete=models.CASCADE, related_name='rental_requests')
    renter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='rental_requests')
    start_date = models.DateField(verbose_name='Дата начала аренды')
    end_date = models.DateField(verbose_name='Дата окончания аренды')
    total_days = models.PositiveIntegerField(editable=False)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, editable=False)
    message = models.TextField(blank=True, verbose_name='Сообщение владельцу')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Запрос на аренду'
        verbose_name_plural = 'Запросы на аренду'
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        # Автоматически рассчитываем количество дней и общую стоимость
        self.total_days = (self.end_date - self.start_date).days
        self.total_price = self.total_days * self.clothing_item.price_per_day
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Запрос на {self.clothing_item.title} от {self.renter.username}"


class Review(models.Model):
    RATING_CHOICES = (
        (1, '1 - Очень плохо'),
        (2, '2 - Плохо'),
        (3, '3 - Удовлетворительно'),
        (4, '4 - Хорошо'),
        (5, '5 - Отлично'),
    )

    rental_request = models.OneToOneField(RentalRequest, on_delete=models.CASCADE, related_name='review')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='written_reviews')
    target_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveSmallIntegerField(choices=RATING_CHOICES)
    comment = models.TextField(verbose_name='Комментарий')
    is_verified = models.BooleanField(default=False, verbose_name='Подтвержденный отзыв')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        ordering = ['-created_at']
        unique_together = ['rental_request', 'author']

    def __str__(self):
        return f"Отзыв от {self.author.username} для {self.target_user.username}"


class ModerationLog(models.Model):
    """Лог модерации для аудита"""
    ACTION_CHOICES = (
        ('approved', 'Одобрено'),
        ('rejected', 'Отклонено'),
        ('requested_changes', 'Запрошены изменения'),
        ('featured', 'Сделано рекомендуемым'),
        ('unfeatured', 'Убрано из рекомендуемых'),
    )

    clothing_item = models.ForeignKey(ClothingItem, on_delete=models.CASCADE, related_name='moderation_logs')
    moderator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='moderation_actions')
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    reason = models.TextField(blank=True)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Лог модерации'
        verbose_name_plural = 'Логи модерации'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.moderator.username} - {self.action} - {self.clothing_item.title}"

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()