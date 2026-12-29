from django.urls import path
from . import views

urlpatterns = [
    path('order-create/<int:pk>/', views.order_create, name='order-create'),
    path('order/<int:pk>/', views.order_detail, name='order-detail'),
    path('order-status/<int:pk>/', views.order_status, name='order-status'),
    path('my-orders/', views.my_orders, name='my-orders'),
    path('incoming-orders/', views.incoming_orders, name='incoming-orders'),

    path('cbv/my-orders/', views.OrderListView.as_view(), name='cbv-order-list'),
    path('cbv/order/<int:pk>/', views.OrderDetailView.as_view(), name='cbv-order-detail'),
]
