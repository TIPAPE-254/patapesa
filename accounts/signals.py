from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import User
from wallet.models import Wallet


@receiver(post_save, sender=User)
def create_user_wallet(sender, instance, created, **kwargs):
    """Create wallet for newly activated users."""
    if instance.activation_status == 'ACTIVE':
        Wallet.objects.get_or_create(user=instance)
