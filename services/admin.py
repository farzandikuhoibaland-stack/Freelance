from django.contrib import admin

from .models import Category, Favorite, Review, Service


class CategoryAdmin(admin.ModelAdmin):
    list_display = ['id', 'name']
    search_fields = ['name']


class ServiceAdmin(admin.ModelAdmin):
    list_display = ['title', 'freelancer', 'category', 'price', 'delivery_days', 'is_active']
    list_filter = ['category', 'is_active']
    search_fields = ['title']


class FavoriteAdmin(admin.ModelAdmin):
    list_display = ['user', 'service', 'created_at']


class ReviewAdmin(admin.ModelAdmin):
    list_display = ['service', 'author', 'rating', 'created_at']


admin.site.register(Category, CategoryAdmin)
admin.site.register(Service, ServiceAdmin)
admin.site.register(Favorite, FavoriteAdmin)
admin.site.register(Review, ReviewAdmin)
