from django.contrib import admin
from .models import Wallet, WalletTransaction


@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ['user', 'balance', 'total_earned', 'updated_at']
    search_fields = ['user__phone_number']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(WalletTransaction)
class WalletTransactionAdmin(admin.ModelAdmin):
    list_display = ['wallet', 'type', 'amount', 'reference_id', 'created_at']
    list_filter = ['type', 'created_at']
    search_fields = ['wallet__user__phone_number', 'reference_id']
    readonly_fields = ['created_at']
    ordering = ['-created_at']
