"""
Payments and M-Pesa callback views
"""
import json
import logging
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
from django.conf import settings
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from .models import Payment, MpesaPayment
from .mpesa_daraja import get_mpesa_client
from wallet.models import Wallet

logger = logging.getLogger(__name__)


@login_required
def activate_account_view(request):
    """Display activation page and initiate STK push."""
    if request.user.is_activated:
        messages.info(request, 'Your account is already activated.')
        return redirect('core:dashboard')
    
    if request.method == 'POST':
        phone_number = request.POST.get('phone_number', request.user.phone_number)
        
        # Validate phone number
        if not phone_number or len(phone_number) < 10:
            messages.error(request, 'Invalid phone number format. Please use 254712345678 or 0712345678')
            return render(request, 'payments/activate.html', {
                'activation_fee': settings.ACTIVATION_FEE
            })
        
        # Normalize phone number to 254 format
        if not phone_number.startswith('254'):
            phone_number = '254' + phone_number.lstrip('0')
        
        # Validate normalized phone number
        if len(phone_number) != 12 or not phone_number[3:].isdigit():
            messages.error(request, 'Invalid phone number. Please use format: 254712345678')
            return render(request, 'payments/activate.html', {
                'activation_fee': settings.ACTIVATION_FEE
            })
        
        # Get M-Pesa client
        try:
            mpesa = get_mpesa_client()
        except ValueError as e:
            messages.error(request, f'M-Pesa service not configured: {str(e)}')
            logger.error(f"M-Pesa client initialization failed: {str(e)}")
            return render(request, 'payments/activate.html', {
                'activation_fee': settings.ACTIVATION_FEE
            })
        
        # Initiate STK push
        result = mpesa.stk_push(
            phone_number=phone_number,
            amount=settings.ACTIVATION_FEE,
            reference=f'USER-{request.user.id}',
            description='PataPesa Activation',
            user=request.user
        )
        
        if result.get('success'):
            # Create MpesaPayment record
            mpesa_payment = MpesaPayment.objects.create(
                user=request.user,
                phone_number=phone_number,
                amount=settings.ACTIVATION_FEE,
                checkout_request_id=result['checkout_request_id'],
                merchant_request_id=result['merchant_request_id'],
                status='PENDING'
            )
            
            messages.success(
                request,
                f'PataPesa payment prompt sent to {phone_number}. Enter your M-Pesa PIN to complete payment.'
            )
            logger.info(f"STK push initiated for user {request.user.id} on {phone_number}")
            return redirect('payments:payment_pending', payment_id=mpesa_payment.id)
        else:
            error_msg = result.get('error', 'Failed to initiate payment. Please try again.')
            
            # Provide helpful error messages
            if 'MPESA_PASSKEY' in error_msg or 'MPESA_CALLBACK_URL' in error_msg:
                display_msg = 'M-Pesa service is not properly configured. Contact support.'
            elif 'Invalid phone' in error_msg:
                display_msg = 'Invalid phone number format. Please use 254712345678'
            elif 'timeout' in error_msg.lower() or 'connection' in error_msg.lower():
                display_msg = 'Network error. Please check your connection and try again.'
            else:
                display_msg = error_msg
            
            messages.error(request, display_msg)
            logger.error(f"STK push failed for user {request.user.id}: {error_msg}")
    
    return render(request, 'payments/activate.html', {
        'activation_fee': settings.ACTIVATION_FEE,
        'phone_number': request.user.phone_number
    })


@login_required
def payment_pending_view(request, payment_id):
    """Show payment pending status and allow status polling."""
    try:
        mpesa_payment = MpesaPayment.objects.get(id=payment_id, user=request.user)
    except MpesaPayment.DoesNotExist:
        messages.error(request, 'Payment not found.')
        return redirect('payments:activate')
    
    # If payment failed, show error and redirect to activate
    if mpesa_payment.status == 'FAILED':
        messages.error(request, mpesa_payment.result_desc or 'Payment failed. Please try again.')
        return redirect('payments:activate')
    
    # If payment successful, redirect to dashboard
    if mpesa_payment.status == 'SUCCESS':
        messages.success(request, 'Payment successful! Your account is now activated.')
        return redirect('core:dashboard')
    
    context = {
        'payment': mpesa_payment,
        'check_status_url': f'/api/mpesa/check-status/{mpesa_payment.id}/'
    }
    return render(request, 'payments/pending.html', context)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def check_payment_status(request, payment_id):
    """Check payment status via AJAX polling."""
    try:
        mpesa_payment = MpesaPayment.objects.get(id=payment_id, user=request.user)
    except MpesaPayment.DoesNotExist:
        return Response({'error': 'Payment not found'}, status=status.HTTP_404_NOT_FOUND)
    
    # If still pending, query Daraja API
    if mpesa_payment.status == 'PENDING':
        mpesa = get_mpesa_client()
        query_result = mpesa.query_stk_status(mpesa_payment.checkout_request_id)
        
        # This is a simplified check - in production, use callback for accuracy
        logger.info(f"Payment status query: {query_result}")
    
    return Response({
        'status': mpesa_payment.status,
        'amount': mpesa_payment.amount,
        'phone_number': mpesa_payment.phone_number,
        'user_activated': mpesa_payment.user.is_activated
    })


@login_required
def manual_verify_payment(request, payment_id):
    """
    Verify payment using M-Pesa receipt code.
    
    SECURE: Only accepts receipts that were confirmed by Safaricom callback.
    Receipt must exist in database with SUCCESS status.
    """
    try:
        mpesa_payment = MpesaPayment.objects.get(id=payment_id, user=request.user)
    except MpesaPayment.DoesNotExist:
        messages.error(request, 'Payment not found.')
        return redirect('payments:activate')
    
    if request.method == 'POST':
        mpesa_code = request.POST.get('mpesa_code', '').strip().upper()
        
        if not mpesa_code:
            messages.error(request, 'Please enter your M-Pesa transaction code.')
            return redirect('payments:payment_pending', payment_id=payment_id)
        
        # Validate M-Pesa code format
        if len(mpesa_code) < 8 or not mpesa_code[0].isalpha():
            messages.error(request, 'Invalid M-Pesa code format. Please check and try again.')
            return redirect('payments:payment_pending', payment_id=payment_id)
        
        # 🔐 SECURITY CHECK: Only accept if this receipt exists in database AND is marked SUCCESS by Safaricom
        try:
            verified_payment = MpesaPayment.objects.get(
                mpesa_receipt=mpesa_code,
                status='SUCCESS'
            )
            
            # Activate the user
            if not request.user.is_activated:
                request.user.is_activated = True
                request.user.save()
                
                # Create wallet
                from wallet.models import Wallet
                Wallet.objects.get_or_create(user=request.user)
                
                # Handle referral
                if request.user.referred_by:
                    MpesaPayment._reward_referrer(request.user)
                
                messages.success(
                    request, 
                    f'✅ Payment verified! Your account has been activated. Receipt: {mpesa_code}'
                )
                logger.info(f"User {request.user.id} activated with verified receipt {mpesa_code}")
                return redirect('core:dashboard')
            else:
                messages.info(request, 'Your account is already activated.')
                return redirect('core:dashboard')
                
        except MpesaPayment.DoesNotExist:
            # Receipt not found OR not marked as SUCCESS by Safaricom
            messages.error(
                request,
                '❌ Invalid M-Pesa code. This receipt was not confirmed by Safaricom. '
                'Please check your M-Pesa SMS for the correct code.'
            )
            logger.warning(f"User {request.user.id} attempted verification with invalid code: {mpesa_code}")
            return redirect('payments:payment_pending', payment_id=payment_id)
    
    # GET request - redirect to pending page
    return redirect('payments:payment_pending', payment_id=payment_id)


@csrf_exempt
@require_http_methods(['POST'])
def mpesa_callback(request):
    """
    Handle M-Pesa Daraja callback for STK Push.
    
    This is the ONLY place where payment status can be marked as SUCCESS.
    Safaricom sends real payment confirmation with receipt number.
    """
    try:
        data = json.loads(request.body)
        logger.info(f"M-Pesa callback received: {json.dumps(data)}")
        
        # Extract callback data
        stkCallback = data.get('Body', {}).get('stkCallback', {})
        checkout_request_id = stkCallback.get('CheckoutRequestID')
        result_code = stkCallback.get('ResultCode')
        result_desc = stkCallback.get('ResultDesc', '')
        
        # Validate callback
        if not checkout_request_id:
            logger.warning("Callback missing CheckoutRequestID")
            return JsonResponse({
                'ResultCode': 1,
                'ResultDesc': 'CheckoutRequestID missing'
            }, status=400)
        
        # Get payment record
        try:
            mpesa_payment = MpesaPayment.objects.get(checkout_request_id=checkout_request_id)
        except MpesaPayment.DoesNotExist:
            logger.warning(f"Payment not found for CheckoutRequestID: {checkout_request_id}")
            return JsonResponse({
                'ResultCode': 1,
                'ResultDesc': 'Payment record not found'
            }, status=404)
        
        # Security check: Prevent duplicate processing
        if mpesa_payment.status != 'PENDING':
            logger.warning(f"Duplicate callback for {checkout_request_id}")
            return JsonResponse({
                'ResultCode': 0,
                'ResultDesc': 'OK'
            })
        
        # Process result from Safaricom
        if result_code == 0:
            # Payment successful - Extract real receipt from Safaricom
            callbackMetadata = stkCallback.get('CallbackMetadata', {})  
            items = {item['Name']: item['Value'] for item in callbackMetadata.get('Item', [])}  
            mpesa_receipt = items.get('MpesaReceiptNumber', '')
            phone_number = items.get('PhoneNumber', '')
            amount = items.get('Amount', mpesa_payment.amount)
            
            logger.info(f"Payment SUCCESS from Safaricom: Receipt={mpesa_receipt}, Phone={phone_number}, Amount={amount}")
            
            # Mark payment as successful with REAL Safaricom receipt
            mpesa_payment.mark_success(
                result_code=result_code,
                result_desc=result_desc,
                mpesa_receipt=mpesa_receipt
            )
            
            logger.info(f"Payment verified and user activated: {mpesa_payment.user.id} - Receipt: {mpesa_receipt}")
        else:
            # Payment failed - provide specific error messages
            if result_code == 1 or 'insufficient' in result_desc.lower():
                failure_reason = 'Insufficient funds in your M-Pesa account. Please top up and try again later.'
            elif result_code == 1032 or 'cancelled' in result_desc.lower() or 'cancel' in result_desc.lower():
                failure_reason = 'Payment cancelled. Please try again later when ready.'
            elif result_code == 2001 or 'wrong pin' in result_desc.lower():
                failure_reason = 'Wrong PIN entered. Please try again with correct PIN.'
            else:
                failure_reason = f'Payment failed: {result_desc}. Please try again later.'
            
            mpesa_payment.mark_failed(result_code=result_code, result_desc=failure_reason)
            logger.warning(f"Payment FAILED from Safaricom for user {mpesa_payment.user.id}: {result_desc}")
        
        # Return success to Daraja
        return JsonResponse({
            'ResultCode': 0,
            'ResultDesc': 'OK'
        })
    
    except json.JSONDecodeError:
        logger.error("Invalid JSON in callback")
        return JsonResponse({'ResultCode': 1, 'ResultDesc': 'Invalid JSON'}, status=400)
    except Exception as e:
        logger.error(f"Callback processing error: {str(e)}", exc_info=True)
        return JsonResponse({'ResultCode': 1, 'ResultDesc': 'Processing error'}, status=500)



@api_view(['POST'])
@permission_classes([IsAuthenticated])
def initiate_withdrawal(request):
    """
    Initiate a withdrawal via B2C.
    """
    phone_number = request.data.get('phone_number')
    amount = request.data.get('amount')
    
    # Validations
    if not phone_number or not amount:
        return Response({
            'error': 'Phone number and amount are required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        amount = int(amount)
    except (ValueError, TypeError):
        return Response({
            'error': 'Invalid amount'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    if amount < settings.MINIMUM_WITHDRAWAL:
        return Response({
            'error': f'Minimum withdrawal is KES {settings.MINIMUM_WITHDRAWAL}'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Check balance
    try:
        wallet = Wallet.objects.get(user=request.user)
    except Wallet.DoesNotExist:
        return Response({
            'error': 'Wallet not found'
        }, status=status.HTTP_404_NOT_FOUND)
    
    if wallet.balance < amount:
        return Response({
            'error': 'Insufficient balance'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Normalize phone number
    if not phone_number.startswith('254'):
        phone_number = '254' + phone_number.lstrip('0')
    
    # Initiate B2C payment
    mpesa = get_mpesa_client()
    result = mpesa.b2c_payment(
        phone_number=phone_number,
        amount=amount,
        remarks=f'Withdrawal for user {request.user.id}'
    )
    
    if result.get('success'):
        # Deduct from wallet
        wallet.deduct_funds(
            amount,
            'WITHDRAWAL',
            reference_id=result.get('conversation_id', '')
        )
        
        logger.info(f"B2C withdrawal initiated for user {request.user.id}: KES {amount}")
        
        return Response({
            'message': 'Withdrawal initiated successfully',
            'conversation_id': result.get('conversation_id')
        }, status=status.HTTP_200_OK)
    else:
        error_msg = result.get('error', 'Failed to initiate withdrawal')
        error_type = result.get('error_type', 'other')
        logger.error(f"B2C withdrawal failed for user {request.user.id}: {error_msg}")
        
        # Format error message based on type
        if error_type == 'insufficient_funds':
            response_msg = 'Insufficient funds in your M-Pesa account. Please try again after some time.'
        else:
            response_msg = 'Withdrawal failed. Please try again later.'
        
        return Response({
            'error': response_msg,
            'details': error_msg,
            'error_type': error_type
        }, status=status.HTTP_400_BAD_REQUEST)
