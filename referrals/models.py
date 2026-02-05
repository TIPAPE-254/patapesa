from django.db import models
from django.conf import settings


class Referral(models.Model):
    """Track referral clicks and signups."""
    
    referrer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='referrals_made'
    )
    referred_user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='referral_info',
        null=True,
        blank=True
    )
    clicked_at = models.DateTimeField(auto_now_add=True)
    signed_up_at = models.DateTimeField(null=True, blank=True)
    activated_at = models.DateTimeField(null=True, blank=True)
    reward_given = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'referrals'
        ordering = ['-clicked_at']
    
    def __str__(self):
        status = 'Activated' if self.activated_at else 'Signed Up' if self.signed_up_at else 'Clicked'
        referred = self.referred_user.phone_number if self.referred_user else 'N/A'
        return f"{self.referrer.phone_number} → {referred} ({status})"
