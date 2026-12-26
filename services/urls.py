from django.urls import path

from . import views

urlpatterns = [
    path('service/<int:pk>/', views.service_detail, name='service-detail'),
    path('service-create/', views.service_create, name='service-create'),
]
