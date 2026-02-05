from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['phone_number', 'email', 'activation_status', 'referral_code', 'referred_by', 'created_at']
    list_filter = ['activation_status', 'is_staff', 'is_active', 'created_at']
    search_fields = ['phone_number', 'email', 'referral_code']
    ordering = ['-created_at']
    
    fieldsets = (
        (None, {'fields': ('phone_number', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'email')}),
        ('Referral Info', {'fields': ('referral_code', 'referred_by')}),
        ('Activation', {'fields': ('activation_status', 'activation_payment_id')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('phone_number', 'password1', 'password2', 'activation_status'),
        }),
    )
