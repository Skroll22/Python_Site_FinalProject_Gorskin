from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
# from django.db.models.signals import post_save
# from django.dispatch import receiver


class UserProfile(models.Model):
    USER_TYPE_CHOICES = (
        ('renter', 'Арендатор'),
        ('owner', 'Владелец'),
        ('both', 'Оба'),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone_number = models.CharField(max_length=20, blank=True, verbose_name='Телефон')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True, verbose_name='Аватар')
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES, default='both',
                                 verbose_name='Тип пользователя')
    location = models.CharField(max_length=100, blank=True, verbose_name='Местоположение')
    bio = models.TextField(max_length=500, blank=True, verbose_name='О себе')
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00,
                                 validators=[MinValueValidator(0), MaxValueValidator(5)])
    email_verified = models.BooleanField(default=False, verbose_name='Email подтвержден')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Профиль пользователя'
        verbose_name_plural = 'Профили пользователей'

    def __str__(self):
        return f"{self.user.username} Profile"

    def calculate_rating(self):
        """Автоматический расчет рейтинга на основе отзывов"""
        from rentals.models import Review
        avg_rating = Review.objects.filter(
            target_user=self.user,
            is_verified=True
        ).aggregate(models.Avg('rating'))['rating__avg']
        return avg_rating or 0.00


# Сигналы для автоматического создания профиля при создании пользователя
''''@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()'''