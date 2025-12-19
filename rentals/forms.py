from django import forms
from .models import ClothingItem, RentalRequest, Review, ModerationLog, Category, ClothingImage


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleFileField(forms.FileField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput())
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single_file_clean = super().clean
        if isinstance(data, (list, tuple)):
            result = [single_file_clean(d, initial) for d in data]
        else:
            result = single_file_clean(data, initial)
        return result


class ClothingItemForm(forms.ModelForm):
    class Meta:
        model = ClothingItem
        fields = [
            'title', 'description', 'category', 'brand', 'size',
            'color', 'condition', 'price_per_day', 'min_rental_days',
            'max_rental_days', 'location'
        ]
        widgets = {
            'title': forms.TextInput(
                attrs={'class': 'form-control', 'placeholder': 'Например: Вечернее платье для выпускного'}),
            'description': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Опишите ваш предмет одежды...'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'brand': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Бренд производителя'}),
            'size': forms.Select(attrs={'class': 'form-control'}),
            'color': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Основной цвет'}),
            'condition': forms.Select(attrs={'class': 'form-control'}),
            'price_per_day': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Цена за день аренды'}),
            'min_rental_days': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'max_rental_days': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Город, район, метро'}),
        }
        labels = {
            'title': 'Название объявления',
            'description': 'Описание',
            'category': 'Категория',
            'brand': 'Бренд',
            'size': 'Размер',
            'color': 'Цвет',
            'condition': 'Состояние',
            'price_per_day': 'Цена за день (₽)',
            'min_rental_days': 'Минимальный срок аренды (дней)',
            'max_rental_days': 'Максимальный срок аренды (дней)',
            'location': 'Местоположение',
        }


class ClothingImageForm(forms.ModelForm):
    class Meta:
        model = ClothingImage
        fields = ['image']
        widgets = {
            'image': forms.FileInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'image': 'Изображение',
        }


class ClothingItemWithImagesForm(ClothingItemForm):
    images = MultipleFileField(
        required=False,
        label='Изображения',
        help_text='Можно выбрать несколько файлов. Первое изображение будет основным.'
    )

    class Meta(ClothingItemForm.Meta):
        fields = ClothingItemForm.Meta.fields

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'comment': forms.Textarea(attrs={'rows': 4}),
        }


class ClothingItemModerationForm(forms.ModelForm):
    """Форма для модерации объявлений"""

    class Meta:
        model = ClothingItem
        fields = ['status', 'rejection_reason', 'moderation_comment', 'is_featured']
        widgets = {
            'rejection_reason': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Укажите причину отклонения...'}),
            'moderation_comment': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Комментарий для пользователя...'}),
        }
        labels = {
            'status': 'Статус модерации',
            'rejection_reason': 'Причина отклонения',
            'moderation_comment': 'Комментарий модератора',
            'is_featured': 'Сделать рекомендуемым',
        }


class ModerationFilterForm(forms.Form):
    """Форма фильтрации для модерации"""
    STATUS_CHOICES = [
        ('', 'Все статусы'),
        ('pending', 'На модерации'),
        ('approved', 'Одобренные'),
        ('rejected', 'Отклоненные'),
        ('needs_changes', 'Требуют изменений'),
    ]

    status = forms.ChoiceField(choices=STATUS_CHOICES, required=False, label='Статус')
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        required=False,
        label='Категория',
        empty_label='Все категории'
    )
    date_from = forms.DateField(
        required=False,
        label='С даты',
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    date_to = forms.DateField(
        required=False,
        label='По дату',
        widget=forms.DateInput(attrs={'type': 'date'})
    )

class RentalRequestForm(forms.ModelForm):
    class Meta:
        model = RentalRequest
        fields = ['start_date', 'end_date', 'message']
        widgets = {
            'start_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
                'min': '',
            }),
            'end_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
                'min': '',
            }),
            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Напишите сообщение владельцу...'
            }),
        }
        labels = {
            'start_date': 'Дата начала аренды',
            'end_date': 'Дата окончания аренды',
            'message': 'Сообщение владельцу',
        }