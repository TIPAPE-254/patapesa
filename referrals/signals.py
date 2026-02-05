from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from django.utils import timezone
from accounts.models import User
from wallet.models import Wallet
from .models import Referral


@receiver(post_save, sender=User)
def handle_referral_reward(sender, instance, created, **kwargs):
    """Give referral reward when referred user activates account."""
    if instance.activation_status == 'ACTIVE' and instance.referred_by:
        # Find or create referral record
        referral, ref_created = Referral.objects.get_or_create(
            referrer=instance.referred_by,
            referred_user=instance,
            defaults={'clicked_at': timezone.now()}
        )
        
        # Update referral status
        if not referral.signed_up_at:
            referral.signed_up_at = instance.created_at
        
        if not referral.activated_at:
            referral.activated_at = timezone.now()
        
        # Give reward if not already given
        if not referral.reward_given and settings.REFERRAL_SIGNUP_REWARD > 0:
            referrer_wallet = Wallet.objects.get(user=instance.referred_by)
            referrer_wallet.add_funds(
                settings.REFERRAL_SIGNUP_REWARD,
                'REFERRAL_SIGNUP',
                reference_id=str(referral.id)
            )
            referral.reward_given = True
        
        referral.save()
