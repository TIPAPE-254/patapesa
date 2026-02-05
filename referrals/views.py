from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from accounts.decorators import activation_required
from .models import Referral


@activation_required
def referrals_view(request):
    """Display user's referral stats and link."""
    referrals = Referral.objects.filter(referrer=request.user)
    
    stats = {
        'total_clicks': referrals.count(),
        'signups': referrals.filter(referred_user__isnull=False).count(),
        'activated': referrals.filter(activated_at__isnull=False).count(),
        'rewards_earned': referrals.filter(reward_given=True).count()
    }
    
    # Build referral link
    referral_link = request.build_absolute_uri(f'/accounts/signup/?ref={request.user.referral_code}')
    
    context = {
        'referrals': referrals[:20],
        'stats': stats,
        'referral_code': request.user.referral_code,
        'referral_link': referral_link
    }
    return render(request, 'referrals/referrals.html', context)
