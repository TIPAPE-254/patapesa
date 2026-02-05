from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from accounts.decorators import activation_required
from .models import Withdrawal
from wallet.models import Wallet


@activation_required
def withdrawals_view(request):
    """Display withdrawal history and request form."""
    withdrawals = Withdrawal.objects.filter(user=request.user)
    wallet, created = Wallet.objects.get_or_create(user=request.user)
    
    context = {
        'withdrawals': withdrawals[:20],
        'wallet': wallet,
        'minimum_withdrawal': settings.MINIMUM_WITHDRAWAL
    }
    return render(request, 'withdrawals/withdrawals.html', context)


@activation_required
def request_withdrawal(request):
    """Handle withdrawal request."""
    if request.method == 'POST':
        amount = float(request.POST.get('amount', 0))
        phone_number = request.POST.get('phone_number', request.user.phone_number)
        
        wallet = Wallet.objects.get(user=request.user)
        
        # Get the latest booklet status (optional - can withdraw anytime with booklet system)
        # The booklet system is for earning, not for locking withdrawals
        # This is just informational now
        from tasks.models import UserBooklet
        from django.utils import timezone
        today = timezone.now().date()
        active_booklet = UserBooklet.objects.filter(
            user=request.user,
            date=today,
            finished=False,
            exited=False
        ).first()
        
        if active_booklet:
            messages.info(
                request,
                f'💡 You have an active booklet. Complete it to earn more!'
            )
        
        # Validate amount
        if amount < settings.MINIMUM_WITHDRAWAL:
            messages.error(request, f'Minimum withdrawal is KES {settings.MINIMUM_WITHDRAWAL}.')
            return redirect('withdrawals:withdrawals')
        
        if amount > float(wallet.balance):
            messages.error(request, 'Insufficient balance.')
            return redirect('withdrawals:withdrawals')
        
        # Check for pending withdrawals
        pending = Withdrawal.objects.filter(
            user=request.user,
            status__in=['PENDING', 'PROCESSING']
        ).exists()
        
        if pending:
            messages.error(request, 'You have a pending withdrawal. Please wait for it to be processed.')
            return redirect('withdrawals:withdrawals')
        
        # Deduct from wallet
        try:
            withdrawal = Withdrawal.objects.create(
                user=request.user,
                amount=amount,
                phone_number=phone_number
            )
            
            wallet.deduct_funds(
                amount,
                'WITHDRAWAL',
                reference_id=str(withdrawal.id)
            )
            
            messages.success(request, 'Withdrawal request submitted! It will be processed within 24 hours.')
            return redirect('withdrawals:withdrawals')
        
        except ValueError as e:
            messages.error(request, str(e))
            return redirect('withdrawals:withdrawals')
    
    return redirect('withdrawals:withdrawals')
