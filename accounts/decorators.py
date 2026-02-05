"""
Custom decorators for account activation requirements.
"""
from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def activation_required(view_func):
    """
    Decorator to enforce that user's account is activated.
    Redirects to activation page if not activated.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')
        
        if not request.user.is_activated:
            messages.warning(
                request,
                'Please activate your account first by paying the activation fee.'
            )
            return redirect('payments:activate')
        
        return view_func(request, *args, **kwargs)
    
    return wrapper
