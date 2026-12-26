from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import EmailCode, User


class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'phone', 'city', 'is_active']
    fieldsets = UserAdmin.fieldsets + (
        ('Extra', {'fields': ['phone', 'city', 'avatar', 'bio']}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Extra', {'fields': ['email']}),
    )


class EmailCodeAdmin(admin.ModelAdmin):
    list_display = ['user', 'code', 'tries', 'created_at']


admin.site.register(User, CustomUserAdmin)
admin.site.register(EmailCode, EmailCodeAdmin)
