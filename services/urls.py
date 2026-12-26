from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('services/', views.service_list, name='service-list'),
    path('service/<int:pk>/', views.service_detail, name='service-detail'),
    path('service-create/', views.service_create, name='service-create'),
    path('service-update/<int:pk>/', views.service_update, name='service-update'),
    path('service-delete/<int:pk>/', views.service_delete, name='service-delete'),
    path('service-pause/<int:pk>/', views.service_pause, name='service-pause'),
    path('my-services/', views.my_services, name='my-services'),
    path('favorites/', views.favorites, name='favorites'),
    path('favorite-toggle/<int:pk>/', views.favorite_toggle, name='favorite-toggle'),
    path('categories/', views.categories, name='categories'),
    path('category/<int:pk>/', views.category_detail, name='category-detail'),
    path('review-create/<int:pk>/', views.review_create, name='review-create'),
    path('review-delete/<int:pk>/', views.review_delete, name='review-delete'),
    path('stats/', views.stats, name='stats'),
]
