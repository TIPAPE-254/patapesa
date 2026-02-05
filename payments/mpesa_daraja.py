"""
M-Pesa Daraja API Integration
Production-grade Safaricom M-Pesa Daraja API integration for Kenya
"""
import requests
import base64
import json
from datetime import datetime
from django.conf import settings
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)


class DarajaAPIClient:
    """Real M-Pesa Daraja API client for production use."""
    
    def __init__(self):
        self.consumer_key = settings.MPESA_CONSUMER_KEY
        self.consumer_secret = settings.MPESA_CONSUMER_SECRET
        self.shortcode = settings.MPESA_SHORTCODE
        self.passkey = settings.MPESA_PASSKEY
        self.environment = settings.MPESA_ENVIRONMENT
        
        if self.environment == 'sandbox':
            self.base_url = 'https://sandbox.safaricom.co.ke'
        else:
            self.base_url = 'https://api.safaricom.co.ke'
        
        self.access_token = None
        self.token_expires_at = None
    
    def _get_access_token(self):
        """Get OAuth access token from Daraja."""
        try:
            url = f'{self.base_url}/oauth/v1/generate?grant_type=client_credentials'
            
            # Log attempt
            logger.debug(f"Requesting access token from {url}")
            
            response = requests.get(
                url,
                auth=(self.consumer_key, self.consumer_secret),
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            self.access_token = data.get('access_token')
            self.token_expires_at = timezone.now().timestamp() + 3599  # 1 hour
            
            logger.info("Successfully obtained M-Pesa access token")
            return self.access_token
        
        except requests.exceptions.HTTPError as e:
            error_msg = f"HTTP Error {e.response.status_code}: {e.response.text}"
            logger.error(f"Failed to get access token: {error_msg}")
            raise ValueError(f"M-Pesa authentication failed: {error_msg}")
        except requests.exceptions.ConnectionError as e:
            logger.error(f"Connection error getting token: {str(e)}")
            raise ValueError(f"Cannot reach M-Pesa service. Please check your internet connection.")
        except requests.exceptions.Timeout as e:
            logger.error(f"Timeout getting token: {str(e)}")
            raise ValueError(f"M-Pesa service request timeout. Please try again.")
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to get access token: {str(e)}")
            raise ValueError(f"M-Pesa service error: {str(e)}")
        except ValueError as e:
            logger.error(f"Token parsing error: {str(e)}")
            raise ValueError(f"Invalid M-Pesa response. Contact support.")
    
    def get_access_token(self):
        """Get valid access token, refresh if needed."""
        if not self.access_token or timezone.now().timestamp() >= self.token_expires_at:
            return self._get_access_token()
        return self.access_token
    
    def _generate_password(self):
        """Generate Base64 encoded password for STK push."""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        data_string = f"{self.shortcode}{self.passkey}{timestamp}"
        password = base64.b64encode(data_string.encode()).decode()
        return password, timestamp
    
    def stk_push(self, phone_number, amount=20, reference='ACTIVATION', description='Account Activation', user=None):
        """
        Initiate STK Push for payment.
        
        Args:
            phone_number: M-Pesa registered phone (254712345678 format)
            amount: Amount in KES (default 20)
            reference: Account reference
            description: Transaction description
            user: Optional user object for personalized messages
        
        Returns:
            dict: Response with CheckoutRequestID and MerchantRequestID
        """
        try:
            # Validate required credentials
            if not settings.MPESA_PASSKEY:
                raise ValueError("MPESA_PASSKEY not configured in .env")
            
            # Note: MPESA_CALLBACK_URL validation relaxed for development
            # M-Pesa will not send callbacks to localhost/ngrok-placeholder URLs
            if not settings.MPESA_CALLBACK_URL:
                raise ValueError("MPESA_CALLBACK_URL not configured in .env")
            
            token = self.get_access_token()
            password, timestamp = self._generate_password()
            
            # Validate and normalize phone number
            if not phone_number.startswith('254'):
                phone_number = '254' + phone_number.lstrip('0')
            
            # Ensure phone number is exactly 12 digits (254 + 9 digits)
            if len(phone_number) != 12 or not phone_number[3:].isdigit():
                raise ValueError(f"Invalid phone number format: {phone_number}")
            
            # Validate amount is positive integer
            amount = int(amount)
            if amount <= 0:
                raise ValueError(f"Amount must be positive: {amount}")
            
            # Build PataPesa branded messages with optional user personalization
            if user and hasattr(user, 'username'):
                account_ref = f"PataPesa-{user.username}"[:12]  # Max 12 characters
                trans_desc = f"Activate {user.username}"[:13]  # Max 13 characters
            else:
                account_ref = "PataPesa"
                trans_desc = f"Pay KES {amount}"[:13]
            
            # Sanitize to ensure API compatibility (alphanumeric + dash + space)
            account_ref = ''.join(c for c in account_ref if c.isalnum() or c in '-')
            trans_desc = ''.join(c for c in trans_desc if c.isalnum() or c in ' ')
            
            # Build payload with exact Daraja API specification
            payload = {
                'BusinessShortCode': str(self.shortcode),
                'Password': password,
                'Timestamp': timestamp,
                'TransactionType': 'CustomerPayBillOnline',
                'Amount': amount,
                'PartyA': phone_number,
                'PartyB': str(self.shortcode),
                'PhoneNumber': phone_number,
                'CallBackURL': settings.MPESA_CALLBACK_URL.rstrip('/') + '/',
                'AccountReference': account_ref,
                'TransactionDesc': trans_desc
            }
            
            logger.info(f"STK Push Request: {phone_number} - KES {amount}")
            logger.debug(f"Payload: {payload}")
            
            url = f'{self.base_url}/mpesa/stkpush/v1/processrequest'
            headers = {
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
            
            response = requests.post(
                url,
                json=payload,
                headers=headers,
                timeout=10
            )
            
            # Log response for debugging
            logger.debug(f"Daraja Response: {response.status_code} - {response.text}")
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('ResponseCode') == '0':
                logger.info(f"STK push initiated for {phone_number}")
                return {
                    'success': True,
                    'checkout_request_id': data.get('CheckoutRequestID'),
                    'merchant_request_id': data.get('MerchantRequestID'),
                    'response_code': data.get('ResponseCode'),
                    'response_description': data.get('ResponseDescription')
                }
            else:
                error_desc = data.get('ResponseDescription', 'Unknown error')
                logger.warning(f"STK push failed: {error_desc}")
                return {
                    'success': False,
                    'error': error_desc
                }
        
        except ValueError as e:
            logger.error(f"STK push validation error: {str(e)}")
            return {'success': False, 'error': str(e)}
        except requests.exceptions.RequestException as e:
            logger.error(f"STK push request failed: {str(e)}")
            return {'success': False, 'error': f"Request failed: {str(e)}"}
    
    def query_stk_status(self, checkout_request_id):
        """
        Query the status of an STK push request.
        
        Args:
            checkout_request_id: The checkout request ID from STK push response
        
        Returns:
            dict: Payment status and details
        """
        try:
            token = self.get_access_token()
            password, timestamp = self._generate_password()
            
            payload = {
                'BusinessShortCode': self.shortcode,
                'Password': password,
                'Timestamp': timestamp,
                'CheckoutRequestID': checkout_request_id
            }
            
            url = f'{self.base_url}/mpesa/stkpushquery/v1/query'
            headers = {
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
            
            response = requests.post(
                url,
                json=payload,
                headers=headers,
                timeout=10
            )
            response.raise_for_status()
            
            return response.json()
        
        except requests.exceptions.RequestException as e:
            logger.error(f"STK status query failed: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def b2c_payment(self, phone_number, amount, remarks='Withdrawal'):
        """
        Send B2C payment (Business to Customer).
        For withdrawals.
        
        Args:
            phone_number: Recipient M-Pesa phone
            amount: Amount in KES
            remarks: Transaction remarks
        
        Returns:
            dict: Response with ConversationID
        """
        try:
            token = self.get_access_token()
            
            # Validate phone
            if not phone_number.startswith('254'):
                phone_number = '254' + phone_number.lstrip('0')
            
            payload = {
                'OriginatorConversationID': f'ORG-{datetime.now().timestamp()}',
                'InitiatorName': settings.MPESA_INITIATOR_NAME,
                'SecurityCredential': self._encrypt_credential(),
                'CommandID': 'BusinessPayment',
                'Amount': int(amount),
                'PartyA': self.shortcode,
                'PartyB': phone_number,
                'Remarks': remarks,
                'QueueTimeOutURL': settings.MPESA_CALLBACK_URL,
                'ResultURL': settings.MPESA_CALLBACK_URL
            }
            
            url = f'{self.base_url}/mpesa/b2c/v1/paymentrequest'
            headers = {
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
            
            response = requests.post(
                url,
                json=payload,
                headers=headers,
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('ResponseCode') == '0':
                logger.info(f"B2C payment initiated to {phone_number}")
                return {
                    'success': True,
                    'conversation_id': data.get('ConversationID'),
                    'originator_conversation_id': data.get('OriginatorConversationID')
                }
            else:
                response_desc = data.get('ResponseDescription', 'Unknown error')
                logger.warning(f"B2C payment failed: {response_desc}")
                
                # Check for insufficient funds error
                is_insufficient_funds = any(
                    keyword in response_desc.lower() 
                    for keyword in ['insufficient', 'balance', 'not sufficient']
                )
                
                return {
                    'success': False,
                    'error': response_desc,
                    'error_type': 'insufficient_funds' if is_insufficient_funds else 'other'
                }
        
        except requests.exceptions.RequestException as e:
            logger.error(f"B2C payment request failed: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def _encrypt_credential(self):
        """
        Encrypt initiator password for B2C.
        NOTE: This is a simplified example. Use proper RSA encryption in production.
        """
        try:
            credential = settings.MPESA_INITIATOR_PASSWORD
            return base64.b64encode(credential.encode()).decode()
        except Exception as e:
            logger.error(f"Credential encryption failed: {str(e)}")
            raise


def get_mpesa_client():
    """Factory function to get M-Pesa Daraja API client."""
    if not settings.MPESA_CONSUMER_KEY or not settings.MPESA_CONSUMER_SECRET:
        raise ValueError(
            "M-Pesa credentials not configured. "
            "Please set MPESA_CONSUMER_KEY and MPESA_CONSUMER_SECRET in .env"
        )
    return DarajaAPIClient()
