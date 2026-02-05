"""
ASGI config for earnapp project.
"""
import os
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'earnapp.settings')
application = get_asgi_application()
