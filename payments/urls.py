from django.urls import path
from . import views_daraja

app_name = 'payments'

urlpatterns = [
    path('activate/', views_daraja.activate_account_view, name='activate'),
    path('pending/<int:payment_id>/', views_daraja.payment_pending_view, name='payment_pending'),
    path('verify/<int:payment_id>/', views_daraja.manual_verify_payment, name='manual_verify_payment'),
    
    # Daraja API endpoints
    path('api/mpesa/callback/', views_daraja.mpesa_callback, name='mpesa_callback'),
    path('api/mpesa/check-status/<int:payment_id>/', views_daraja.check_payment_status, name='check_payment_status'),
    path('api/mpesa/withdraw/', views_daraja.initiate_withdrawal, name='initiate_withdrawal'),
]
