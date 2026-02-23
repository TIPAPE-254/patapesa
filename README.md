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

### Azure App Service (Recommended)

1. **Install Azure CLI and login**
```bash
az login
```

2. **Create Azure resources**
```bash
RG=nyasi-rg
LOCATION=westeurope
PLAN=nyasi-plan
APP=nyasi-$RANDOM
DBSERVER=nyasi-pg-$RANDOM
DBNAME=nyasi
DBUSER=nyasiadmin

az group create --name $RG --location $LOCATION
az appservice plan create --name $PLAN --resource-group $RG --is-linux --sku B1
az webapp create --resource-group $RG --plan $PLAN --name $APP --runtime "PYTHON:3.12"
```

3. **Create PostgreSQL Flexible Server**
```bash
az postgres flexible-server create \
   --resource-group $RG \
   --name $DBSERVER \
   --location $LOCATION \
   --admin-user $DBUSER \
   --admin-password "YourStrongPassword123!" \
   --sku-name Standard_B1ms \
   --tier Burstable

az postgres flexible-server db create --resource-group $RG --server-name $DBSERVER --database-name $DBNAME
```

4. **Set app settings (environment variables)**
```bash
SECRET_KEY=$(python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())")
DATABASE_URL="postgresql://${DBUSER}:YourStrongPassword123!@${DBSERVER}.postgres.database.azure.com:5432/${DBNAME}?sslmode=require"

az webapp config appsettings set --resource-group $RG --name $APP --settings \
   DEBUG=False \
   SECRET_KEY="$SECRET_KEY" \
   ALLOWED_HOSTS="${APP}.azurewebsites.net" \
   CSRF_TRUSTED_ORIGINS="https://${APP}.azurewebsites.net" \
   DATABASE_URL="$DATABASE_URL" \
   SCM_DO_BUILD_DURING_DEPLOYMENT=true
```

5. **Set startup command (Gunicorn)**
```bash
az webapp config set --resource-group $RG --name $APP --startup-file "gunicorn --bind=0.0.0.0 --timeout 600 earnapp.wsgi:application"
```

6. **Deploy code from local git**
```bash
az webapp up --resource-group $RG --name $APP --runtime "PYTHON:3.12"
```

7. **Run migrations in App Service SSH**
```bash
az webapp ssh --resource-group $RG --name $APP
# then inside container:
python manage.py migrate
python manage.py createsuperuser
```

8. **Open your live site**
```bash
echo "https://${APP}.azurewebsites.net"
```

> For M-Pesa callbacks, set `MPESA_CALLBACK_URL` to your HTTPS production endpoint (for example: `https://${APP}.azurewebsites.net/payments/...`).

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
