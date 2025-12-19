from django.urls import path
from . import views, views_moderation

urlpatterns = [
    # Публичные маршруты
    path('', views.home, name='home'),
    path('catalog/', views.clothing_list, name='clothing_list'),
    path('item/<int:pk>/', views.clothing_detail, name='clothing_detail'),

    # Управление объявлениями
    path('my-items/', views.my_items, name='my_items'),
    path('create/', views.create_clothing_item, name='create_clothing_item'),
    path('item/<int:pk>/edit/', views.update_clothing_item, name='update_clothing_item'),
    path('item/<int:pk>/delete/', views.delete_clothing_item, name='delete_clothing_item'),

    # Аренда и запросы
    path('item/<int:item_pk>/rent/', views.create_rental_request, name='create_rental_request'),
    path('rental-requests/', views.rental_requests, name='rental_requests'),
    path('received-requests/', views.received_requests, name='received_requests'),
    path('request/<int:pk>/<str:status>/', views.update_rental_request_status, name='update_rental_status'),

    # Отзывы
    path('rental/<int:rental_pk>/review/', views.create_review, name='create_review'),

    # Модерация
    path('moderation/', views_moderation.moderation_dashboard, name='moderation_dashboard'),
    path('moderation/queue/', views_moderation.moderation_queue, name='moderation_queue'),
    path('moderation/approve/<int:pk>/', views_moderation.approve_item, name='approve_item'),
    path('moderation/reject/<int:pk>/', views_moderation.reject_item, name='reject_item'),
    path('moderation/stats/', views_moderation.moderation_stats, name='moderation_stats'),
]

