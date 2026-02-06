from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """Custom admin for User model"""

    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'phone_number', 'is_active', 'created_at')
    list_filter = ('role', 'is_active', 'is_staff', 'is_superuser', 'created_at')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'phone_number')
    ordering = ('-created_at',)

    fieldsets = UserAdmin.fieldsets + (
        (_('Role & Contact'), {
            'fields': ('role', 'phone_number', 'avatar', 'cafe')
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        (_('Role & Contact'), {
            'fields': ('role', 'phone_number', 'avatar', 'cafe')
        }),
    )

    readonly_fields = ('created_at', 'updated_at')
