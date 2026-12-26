from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'phone', 'city', 'is_active']
    fieldsets = UserAdmin.fieldsets + (
        ('Extra', {'fields': ['phone', 'city', 'avatar', 'bio']}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Extra', {'fields': ['email']}),
    )


admin.site.register(User, CustomUserAdmin)
