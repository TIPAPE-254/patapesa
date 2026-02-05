from django.db import models
from django.conf import settings


class Payment(models.Model):
    """Track activation payments."""
    
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
    ]
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='payments'
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    phone_number = models.CharField(max_length=12)
    mpesa_receipt = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'payments'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.phone_number} - KES {self.amount} - {self.status}"


class MpesaPayment(models.Model):
    """Track M-Pesa Daraja STK Push payments."""
    
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('SUCCESS', 'Success'),
        ('FAILED', 'Failed'),
    ]
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='mpesa_payments'
    )
    phone_number = models.CharField(max_length=15)
    amount = models.PositiveIntegerField(default=20)  # In KES
    checkout_request_id = models.CharField(max_length=100, unique=True)
    merchant_request_id = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    result_code = models.CharField(max_length=10, null=True, blank=True)
    result_desc = models.TextField(null=True, blank=True)
    mpesa_receipt = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'mpesa_payments'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['checkout_request_id']),
            models.Index(fields=['user', 'status']),
        ]
    
    def __str__(self):
        return f"{self.user.phone_number} - KES {self.amount} - {self.status}"
    
    def mark_success(self, result_code='0', result_desc='', mpesa_receipt=''):
        """Mark payment as successful and activate user."""
        self.status = 'SUCCESS'
        self.result_code = result_code
        self.result_desc = result_desc
        self.mpesa_receipt = mpesa_receipt
        self.save()
        
        # Activate user
        user = self.user
        user.activation_status = 'ACTIVE'
        user.activation_payment_id = self.checkout_request_id
        user.save()
        
        # Create wallet
        from wallet.models import Wallet
        wallet, created = Wallet.objects.get_or_create(user=user)
        wallet.save()
        
        # Assign all active booklets to user for their first interaction
        # (They will be able to start their first booklet immediately)
        from tasks.models import TriviaBooklet
        # No immediate assignment - user will get booklet on first trivia visit
        
        # Handle referral reward
        if user.referred_by:
            self._reward_referrer(user)
    
    def mark_failed(self, result_code='', result_desc=''):
        """Mark payment as failed."""
        self.status = 'FAILED'
        self.result_code = result_code
        self.result_desc = result_desc
        self.save()
    
    @staticmethod
    def _reward_referrer(user):
        """Give bonus to referrer when user activates."""
        from django.conf import settings
        from wallet.models import Wallet, WalletTransaction
        
        referrer = user.referred_by
        reward_amount = getattr(settings, 'REFERRAL_SIGNUP_REWARD', 10)
        
        if reward_amount > 0:
            wallet, _ = Wallet.objects.get_or_create(user=referrer)
            wallet.add_funds(
                reward_amount,
                'REFERRAL_SIGNUP',
                reference_id=f'USER-{user.id}'
            )
