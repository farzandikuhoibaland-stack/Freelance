from django.contrib import admin

from .models import Category, Service


class CategoryAdmin(admin.ModelAdmin):
    list_display = ['id', 'name']
    search_fields = ['name']


class ServiceAdmin(admin.ModelAdmin):
    list_display = ['title', 'freelancer', 'category', 'price', 'delivery_days', 'is_active']
    list_filter = ['category', 'is_active']
    search_fields = ['title']


admin.site.register(Category, CategoryAdmin)
admin.site.register(Service, ServiceAdmin)
