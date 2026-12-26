from django.urls import path

from . import views

urlpatterns = [
    path('order-create/<int:pk>/', views.order_create, name='order-create'),
    path('order/<int:pk>/', views.order_detail, name='order-detail'),
]
