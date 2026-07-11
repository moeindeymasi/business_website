from django.contrib import admin
from django.contrib.auth import get_user_model
from .models import profiles

User = get_user_model()


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['email', 'is_staff', 'is_active']
    search_fields = ['email']
    list_filter = ['is_staff', 'is_active']
    ordering = ['email']

    readonly_fields = (
        'created_date',
        'updated_date',
        'last_login',
    )

    fieldsets = (
        ('Authentication', {
            'fields': (
                'email', 'password'
            )
        }),
        ('permissions', {
            'fields': (
                'is_staff', 'is_active', 'is_superuser'
            )
        }),
        ('group permissions', {
            'fields': (
                'groups', 'user_permissions',
            )
        }),
        ('important date', {
            'fields': (
                'created_date', 'updated_date', 'last_login',
            )
        }),
    )


@admin.register(profiles.Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'first_name', 'last_name']
    search_fields = ['user__email', 'first_name', 'last_name']
    list_filter = ['user__is_staff', 'user__is_active']
    ordering = ['user__email']

    readonly_fields = (
        'user',
        'created_date',
        'updated_date',
    )

    fieldsets = (
        ('information', {
            'fields': (
                'user', 'first_name', 'last_name', 'image', 'description'
            )
        }),
        ('important date', {
            'fields': (
                'created_date', 'updated_date',
            )
        }),
    )
