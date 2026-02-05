from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from accounts.decorators import activation_required


def landing_view(request):
    """Landing page for non-authenticated users."""
    if request.user.is_authenticated:
        from django.shortcuts import redirect
        return redirect('core:dashboard')
    
    return render(request, 'core/landing.html')


@login_required
@activation_required
def dashboard_view(request):
    """User dashboard showing overview."""
    from wallet.models import Wallet, WalletTransaction
    from tasks.models import VideoTaskCompletion, UserBooklet, UserAnswer
    from referrals.models import Referral
    
    # Get or create wallet
    wallet, created = Wallet.objects.get_or_create(user=request.user)
    
    # Get recent transactions
    recent_transactions = WalletTransaction.objects.filter(wallet=wallet)[:5]
    
    # Get stats
    stats = {
        'videos_watched': VideoTaskCompletion.objects.filter(user=request.user).count(),
        'booklets_completed': UserBooklet.objects.filter(user=request.user, finished=True).count(),
        'questions_answered': UserAnswer.objects.filter(user_booklet__user=request.user).count(),
        'answers_correct': UserAnswer.objects.filter(user_booklet__user=request.user, is_correct=True).count(),
        'referrals': Referral.objects.filter(referrer=request.user, activated_at__isnull=False).count(),
    }
    
    context = {
        'wallet': wallet,
        'recent_transactions': recent_transactions,
        'stats': stats,
        'is_activated': request.user.is_activated
    }
    return render(request, 'core/dashboard.html', context)


def terms_view(request):
    """Terms of service page."""
    return render(request, 'core/terms.html')


def privacy_view(request):
    """Privacy policy page."""
    return render(request, 'core/privacy.html')
