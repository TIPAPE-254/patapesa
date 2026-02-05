from django.contrib import admin
from .models import Referral


@admin.register(Referral)
class ReferralAdmin(admin.ModelAdmin):
    list_display = ['referrer', 'referred_user', 'clicked_at', 'signed_up_at', 'activated_at', 'reward_given']
    list_filter = ['reward_given', 'clicked_at', 'signed_up_at', 'activated_at']
    search_fields = ['referrer__phone_number', 'referred_user__phone_number']
    readonly_fields = ['clicked_at', 'signed_up_at', 'activated_at']
