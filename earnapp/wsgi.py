"""
WSGI config for earnapp project.
"""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'earnapp.settings')
application = get_wsgi_application()
