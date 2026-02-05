from django.contrib import admin
from django.utils import timezone
from .models import Withdrawal


@admin.register(Withdrawal)
class WithdrawalAdmin(admin.ModelAdmin):
    list_display = ['user', 'amount', 'phone_number', 'status', 'created_at', 'processed_at']
    list_filter = ['status', 'created_at']
    search_fields = ['user__phone_number', 'phone_number', 'mpesa_transaction_id']
    readonly_fields = ['created_at']
    actions = ['mark_processing', 'mark_paid', 'mark_failed']
    
    def mark_processing(self, request, queryset):
        queryset.update(status='PROCESSING')
        self.message_user(request, f"{queryset.count()} withdrawals marked as processing.")
    
    def mark_paid(self, request, queryset):
        for withdrawal in queryset:
            withdrawal.status = 'PAID'
            withdrawal.processed_at = timezone.now()
            withdrawal.save()
        self.message_user(request, f"{queryset.count()} withdrawals marked as paid.")
    
    def mark_failed(self, request, queryset):
        for withdrawal in queryset:
            if withdrawal.status == 'PENDING' or withdrawal.status == 'PROCESSING':
                # Refund the amount back to user's wallet
                withdrawal.user.wallet.add_funds(
                    withdrawal.amount,
                    'WITHDRAWAL',
                    reference_id=f'REFUND-{withdrawal.id}'
                )
                withdrawal.status = 'FAILED'
                withdrawal.processed_at = timezone.now()
                withdrawal.save()
        
        self.message_user(request, f"{queryset.count()} withdrawals marked as failed and refunded.")
    
    mark_processing.short_description = "Mark as Processing"
    mark_paid.short_description = "Mark as Paid"
    mark_failed.short_description = "Mark as Failed (Refund)"
