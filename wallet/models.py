from django.db import models
from django.conf import settings
from decimal import Decimal


class Wallet(models.Model):
    """User wallet for tracking earnings."""
    
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='wallet'
    )
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_earned = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    locked = models.BooleanField(default=True, help_text="Locked until all trivia completed")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'wallets'
    
    def __str__(self):
        return f"{self.user.phone_number} - KES {self.balance}"
    
    def add_funds(self, amount, transaction_type, reference_id=''):
        """Add funds to wallet and create transaction."""
        amount = Decimal(str(amount))
        self.balance += amount
        self.total_earned += amount
        self.save()
        
        WalletTransaction.objects.create(
            wallet=self,
            amount=amount,
            type=transaction_type,
            reference_id=reference_id
        )
    
    def deduct_funds(self, amount, transaction_type, reference_id=''):
        """Deduct funds from wallet and create transaction."""
        amount = Decimal(str(amount))
        if self.balance < amount:
            raise ValueError("Insufficient balance")
        
        self.balance -= amount
        self.save()
        
        WalletTransaction.objects.create(
            wallet=self,
            amount=-amount,
            type=transaction_type,
            reference_id=reference_id
        )


class WalletTransaction(models.Model):
    """Transaction history for wallet operations."""
    
    TRANSACTION_TYPES = [
        ('VIDEO', 'Video Watch'),
        ('TRIVIA', 'Trivia Answer'),
        ('REFERRAL_CLICK', 'Referral Click'),
        ('REFERRAL_SIGNUP', 'Referral Signup'),
        ('WITHDRAWAL', 'Withdrawal'),
    ]
    
    wallet = models.ForeignKey(
        Wallet,
        on_delete=models.CASCADE,
        related_name='transactions'
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)
    reference_id = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'wallet_transactions'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.wallet.user.phone_number} - {self.type} - KES {self.amount}"
