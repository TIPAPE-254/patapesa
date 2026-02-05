# PataPesa - Django Earning Platform

A production-ready earning platform built with Django 4+ where users can earn money by watching videos, answering trivia questions, and referring friends. Payments are processed via M-Pesa (Kenya).

## 🚀 Features

### User Management
- Custom user model with phone-based authentication
- Account activation system (20 KES via M-Pesa)
- Referral code generation and tracking
- Fraud prevention measures

### Earning Methods
1. **Video Tasks**: Watch YouTube videos to earn rewards
   - Minimum watch duration enforcement
   - Daily limits per video
   - Duplicate prevention
   
2. **Trivia Questions**: Answer questions correctly to earn
   - One-time answering per question
   - Daily limits
   - Instant reward on correct answers
   
3. **Referrals**: Earn when friends join and activate
   - Click tracking
   - 10 KES reward per activated referral
   - Unique referral codes

### Wallet & Withdrawals
- Real-time balance tracking
- Transaction history
- M-Pesa withdrawals (minimum 150 KES)
- Withdrawal status tracking (Pending → Processing → Paid)

### Security
- Backend-enforced earning rules
- Rate limiting capabilities
- Fraud detection ready
- One account per phone number

## 📋 Prerequisites

- Python 3.10+
- pip
- virtualenv (recommended)
- PostgreSQL (for production) or SQLite (for development)

## 🛠️ Installation

### 1. Clone the repository or navigate to the project

```bash
cd /home/elvis/Desktop/nyasi
```

### 2. Create and activate virtual environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Linux/Mac
# venv\Scripts\activate  # On Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Environment Configuration

Copy the example environment file and configure:

```bash
cp .env.example .env
```

Edit `.env` file with your settings:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database (SQLite for development)
DB_ENGINE=django.db.backends.sqlite3
DB_NAME=db.sqlite3

# M-Pesa Daraja API (Optional for development)
MPESA_CONSUMER_KEY=your-consumer-key
MPESA_CONSUMER_SECRET=your-consumer-secret
MPESA_SHORTCODE=174379
MPESA_PASSKEY=your-passkey
MPESA_ENVIRONMENT=sandbox
```

### 5. Run migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create superuser

```bash
python manage.py createsuperuser
```

Follow the prompts to create an admin account.

### 7. Seed initial data

```bash
python manage.py seed_data
```

This will populate the database with:
- 5 sample video tasks
- 15 trivia questions

### 8. Run the development server

```bash
python manage.py runserver
```

Access the application at: `http://127.0.0.1:8000`

## 📁 Project Structure

```
earnapp/
├── accounts/          # User authentication & management
├── wallet/           # Wallet & transactions
├── tasks/            # Video tasks & trivia
│   ├── management/   # Custom commands (seed_data)
│   └── models.py     # VideoTask, TriviaQuestion, etc.
├── referrals/        # Referral tracking & rewards
├── payments/         # Activation payments (M-Pesa)
├── withdrawals/      # Withdrawal requests & processing
├── core/             # Landing page, dashboard, legal
├── templates/        # Django templates
│   ├── base.html
│   ├── core/
│   ├── accounts/
│   ├── tasks/
│   ├── wallet/
│   ├── referrals/
│   ├── payments/
│   └── withdrawals/
├── static/
│   ├── css/
│   │   └── main.css  # Complete design system
│   ├── js/
│   └── images/
├── earnapp/          # Project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── manage.py
└── requirements.txt
```

## 🎨 Design System

### Color Palette
- **Primary Yellow**: #F5C400
- **Dark Blue**: #0A2540
- **Soft Blue**: #1E88E5
- **Grey Background**: #F4F6F8
- **Text Dark**: #2B2B2B

### Typography
- Font: Inter, system-ui, sans-serif
- Clean, modern fintech look
- Mobile-first responsive design

## 🔑 Admin Panel

Access the admin panel at: `http://127.0.0.1:8000/admin`

### Admin Features:
- Manage users and activation status
- Create/edit video tasks
- Create/edit trivia questions
- View all transactions
- Process withdrawals (mark as paid/failed)
- Monitor referrals
- Fraud detection tools

## 💰 Earning Rules Configuration

Edit `earnapp/settings.py` to adjust:

```python
ACTIVATION_FEE = 20  # KES
MINIMUM_WITHDRAWAL = 150  # KES
REFERRAL_CLICK_REWARD = 0  # Tracked but no reward
REFERRAL_SIGNUP_REWARD = 10  # KES on activation
DAILY_VIDEO_LIMIT = 10  # Per video task
DAILY_TRIVIA_LIMIT = 20  # Total questions per day
```

## 📱 M-Pesa Integration

The project includes a mock M-Pesa service for development. To use real M-Pesa:

1. Register for Safaricom Daraja API
2. Update `.env` with your credentials
3. Replace `MockMPesaService` with `MPesaService` in `payments/views.py`
4. Set up callback URL for payment confirmations

### Callback URL Setup
Configure your callback URL in `payments/mpesa.py`:
```python
'CallBackURL': 'https://yourdomain.com/api/mpesa/callback/'
```

## 🚀 Deployment

### For Production:

1. **Update settings.py**:
   - Set `DEBUG = False`
   - Configure `ALLOWED_HOSTS`
   - Use PostgreSQL database
   - Set secure `SECRET_KEY`

2. **Collect static files**:
```bash
python manage.py collectstatic
```

3. **Use environment variables** for sensitive data

4. **Set up HTTPS** (required for M-Pesa callbacks)

5. **Configure WSGI server** (Gunicorn recommended):
```bash
pip install gunicorn
gunicorn earnapp.wsgi:application
```

6. **Use a reverse proxy** (Nginx recommended)

## 🔒 Security Features

- CSRF protection enabled
- Password validation
- Session security
- SQL injection prevention (Django ORM)
- XSS protection
- Clickjacking protection

## 📊 Database Models

### Core Models:
- **User**: Custom user with phone authentication
- **Wallet**: User wallet with balance tracking
- **WalletTransaction**: Transaction history
- **VideoTask**: YouTube video tasks
- **VideoTaskCompletion**: User completion tracking
- **TriviaQuestion**: Trivia questions
- **TriviaAnswer**: User answers tracking
- **Referral**: Referral tracking and rewards
- **Payment**: Activation payments
- **Withdrawal**: Withdrawal requests

## 🧪 Testing

Run tests:
```bash
python manage.py test
```

## 📄 Legal Pages

The platform includes:
- Terms of Service
- Privacy Policy
- Income Disclaimer
- Fraud Policy

Access at:
- `/terms/`
- `/privacy/`

## 🆘 Troubleshooting

### Common Issues:

**1. ModuleNotFoundError: No module named 'decouple'**
```bash
pip install python-decouple
```

**2. Database errors**
```bash
python manage.py migrate --run-syncdb
```

**3. Static files not loading**
```bash
python manage.py collectstatic
```

## 📝 Usage Flow

1. **Sign Up**: User registers with phone number
2. **Activate**: Pay 20 KES via M-Pesa to unlock earning features
3. **Earn**:
   - Watch videos (5-8 KES per video)
   - Answer trivia (2-3 KES per correct answer)
   - Refer friends (10 KES per activation)
4. **Withdraw**: Request withdrawal (min 150 KES) to M-Pesa

## 🎯 Demo Accounts

After seeding, create test accounts via signup or use superuser for admin access.

## 📞 Support

For issues or questions:
- Email: support@patapesa.ke
- Phone: +254 700 000 000

## 📜 License

This project is proprietary software for PataPesa Kenya.

## 🙏 Credits

Built with:
- Django 4+
- Django REST Framework
- PostgreSQL/SQLite
- M-Pesa Daraja API

## 🔄 Version

**Version**: 1.0.0  
**Date**: February 2026  
**Python**: 3.10+  
**Django**: 4.2+

---

Made with ❤️ for Kenya 🇰🇪
