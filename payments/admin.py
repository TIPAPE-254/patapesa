from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['user', 'amount', 'phone_number', 'status', 'mpesa_receipt', 'created_at', 'completed_at']
    list_filter = ['status', 'created_at']
    search_fields = ['user__phone_number', 'mpesa_receipt', 'phone_number']
    readonly_fields = ['created_at', 'completed_at']
    actions = ['mark_completed']
    
    def mark_completed(self, request, queryset):
        """Manually mark payments as completed and activate users."""
        from django.utils import timezone
        for payment in queryset:
            if payment.status == 'PENDING':
                payment.status = 'COMPLETED'
                payment.completed_at = timezone.now()
                payment.save()
                
                # Activate user
                payment.user.activation_status = 'ACTIVE'
                payment.user.activation_payment_id = payment.mpesa_receipt
                payment.user.save()
        
        self.message_user(request, f"{queryset.count()} payments marked as completed.")
    
    mark_completed.short_description = "Mark selected payments as completed"
