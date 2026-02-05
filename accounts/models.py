import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.core.validators import RegexValidator


class UserManager(BaseUserManager):
    """Custom user manager for phone-based authentication."""
    
    def create_user(self, phone_number, email=None, password=None, **extra_fields):
        if not phone_number:
            raise ValueError('Phone number is required')
        
        email = self.normalize_email(email) if email else None
        user = self.model(phone_number=phone_number, email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, phone_number, email=None, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('activation_status', 'ACTIVE')
        
        return self.create_user(phone_number, email, password, **extra_fields)


class User(AbstractUser):
    """Custom user model with phone-based authentication."""
    
    ACTIVATION_STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('ACTIVE', 'Active'),
    ]
    
    username = None  # Remove username field
    phone_regex = RegexValidator(
        regex=r'^254\d{9}$',
        message="Phone number must be in format: '254712345678'"
    )
    phone_number = models.CharField(
        validators=[phone_regex],
        max_length=12,
        unique=True,
        help_text="Format: 254712345678"
    )
    email = models.EmailField(blank=True, null=True)
    referral_code = models.CharField(max_length=10, unique=True, blank=True)
    referred_by = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='referrals'
    )
    activation_status = models.CharField(
        max_length=10,
        choices=ACTIVATION_STATUS_CHOICES,
        default='PENDING'
    )
    activation_payment_id = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    objects = UserManager()
    
    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = []
    
    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
    
    def __str__(self):
        return self.phone_number
    
    def save(self, *args, **kwargs):
        if not self.referral_code:
            self.referral_code = self.generate_referral_code()
        super().save(*args, **kwargs)
    
    @staticmethod
    def generate_referral_code():
        """Generate a unique referral code."""
        return str(uuid.uuid4())[:8].upper()
    
    @property
    def is_activated(self):
        """Check if user account is activated."""
        return self.activation_status == 'ACTIVE'
    
    @property
    def can_earn(self):
        """Check if user can earn rewards."""
        return self.is_activated
