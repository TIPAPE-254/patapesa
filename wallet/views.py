from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from accounts.decorators import activation_required
from .models import Wallet, WalletTransaction


@activation_required
def wallet_view(request):
    wallet, created = Wallet.objects.get_or_create(user=request.user)
    transactions = WalletTransaction.objects.filter(wallet=wallet)[:20]
    
    context = {
        'wallet': wallet,
        'transactions': transactions
    }
    return render(request, 'wallet/wallet.html', context)
