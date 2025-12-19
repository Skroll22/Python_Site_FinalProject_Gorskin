from django.contrib import admin
from django.contrib.auth.models import Group, Permission
from django.utils.html import format_html
from .models import Category, ClothingItem, ClothingImage, RentalRequest, Review, ModerationLog


class ModerationStatusFilter(admin.SimpleListFilter):
    title = 'Статус модерации'
    parameter_name = 'moderation_status'

    def lookups(self, request, model_admin):
        return [
            ('pending', 'На модерации'),
            ('approved', 'Одобренные'),
            ('rejected', 'Отклоненные'),
        ]

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(status=self.value())


class ClothingImageInline(admin.TabularInline):
    model = ClothingImage
    extra = 1
    readonly_fields = ['preview_image']

    def preview_image(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="100" height="100" style="object-fit: cover;" />', obj.image.url)
        return "No Image"

    preview_image.short_description = 'Превью'


class ModerationLogInline(admin.TabularInline):
    model = ModerationLog
    extra = 0
    readonly_fields = ['moderator', 'action', 'reason', 'comment', 'created_at']
    can_delete = False

    def has_add_permission(self, request, obj):
        return False


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'parent', 'status', 'moderated_by', 'moderation_date']
    list_filter = ['status', 'parent']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(ClothingItem)
class ClothingItemAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'owner', 'category', 'price_per_day', 'status',
        'is_available', 'is_featured', 'created_at', 'moderation_status'
    ]
    list_filter = [ModerationStatusFilter, 'category', 'is_available', 'is_featured', 'created_at']
    search_fields = ['title', 'description', 'owner__username']
    readonly_fields = ['created_at', 'updated_at', 'moderation_date']
    inlines = [ClothingImageInline, ModerationLogInline]
    actions = ['approve_items', 'reject_items', 'make_featured', 'remove_featured']

    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'description', 'owner', 'category')
        }),
        ('Характеристики', {
            'fields': ('brand', 'size', 'color', 'condition')
        }),
        ('Аренда', {
            'fields': ('price_per_day', 'min_rental_days', 'max_rental_days')
        }),
        ('Локация', {
            'fields': ('location', 'latitude', 'longitude')
        }),
        ('Модерация', {
            'fields': ('status', 'moderated_by', 'moderation_date', 'rejection_reason', 'moderation_comment')
        }),
        ('Дополнительно', {
            'fields': ('is_available', 'is_featured', 'created_at', 'updated_at')
        }),
    )

    def moderation_status(self, obj):
        status_colors = {
            'pending': 'orange',
            'approved': 'green',
            'rejected': 'red',
            'needs_changes': 'blue',
        }
        color = status_colors.get(obj.status, 'gray')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )

    moderation_status.short_description = 'Статус модерации'

    def approve_items(self, request, queryset):
        updated = queryset.update(status='approved')
        self.message_user(request, f'{updated} объявлений одобрено')

    approve_items.short_description = 'Одобрить выбранные объявления'

    def reject_items(self, request, queryset):
        updated = queryset.update(status='rejected')
        self.message_user(request, f'{updated} объявлений отклонено')

    reject_items.short_description = 'Отклонить выбранные объявления'

    def make_featured(self, request, queryset):
        updated = queryset.update(is_featured=True)
        self.message_user(request, f'{updated} объявлений добавлено в рекомендуемые')

    make_featured.short_description = 'Сделать рекомендуемыми'

    def remove_featured(self, request, queryset):
        updated = queryset.update(is_featured=False)
        self.message_user(request, f'{updated} объявлений убрано из рекомендуемых')

    remove_featured.short_description = 'Убрать из рекомендуемых'


@admin.register(ClothingImage)
class ClothingImageAdmin(admin.ModelAdmin):
    list_display = ['clothing_item', 'preview_image', 'is_main', 'uploaded_at']
    list_filter = ['is_main', 'uploaded_at']
    readonly_fields = ['uploaded_at']

    def preview_image(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="50" height="50" style="object-fit: cover;" />', obj.image.url)
        return "No Image"

    preview_image.short_description = 'Превью'


@admin.register(RentalRequest)
class RentalRequestAdmin(admin.ModelAdmin):
    list_display = ['clothing_item', 'renter', 'start_date', 'end_date', 'status', 'total_price']
    list_filter = ['status', 'start_date', 'end_date']
    search_fields = ['clothing_item__title', 'renter__username']


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['author', 'target_user', 'rating', 'is_verified', 'created_at']
    list_filter = ['rating', 'is_verified', 'created_at']
    search_fields = ['author__username', 'target_user__username', 'comment']


@admin.register(ModerationLog)
class ModerationLogAdmin(admin.ModelAdmin):
    list_display = ['clothing_item', 'moderator', 'action', 'created_at']
    list_filter = ['action', 'created_at', 'moderator']
    search_fields = ['clothing_item__title', 'moderator__username', 'reason']
    readonly_fields = ['created_at']

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False