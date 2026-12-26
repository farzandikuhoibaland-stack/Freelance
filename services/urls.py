from django.urls import path

from . import views

urlpatterns = [
    path('service/<int:pk>/', views.service_detail, name='service-detail'),
    path('service-create/', views.service_create, name='service-create'),
    path('service-update/<int:pk>/', views.service_update, name='service-update'),
    path('service-delete/<int:pk>/', views.service_delete, name='service-delete'),
    path('service-pause/<int:pk>/', views.service_pause, name='service-pause'),
    path('my-services/', views.my_services, name='my-services'),
]
