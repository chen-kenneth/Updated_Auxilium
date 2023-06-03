"""
asgi
ICS4U
Kenneth Chen
June 2023

Description:

ASGI config for deployment and production.

It exposes the ASGI callable as a module-level variable named ``application``.

Source: “ASGI,” Django Project, https://docs.djangoproject.com/en/dev/howto/deployment/asgi/ (accessed Jun. 2, 2023). 
"""
import os

# Sets up asynchronous development and production environment
if os.environ.get('DJANGO_ENVIRONMENT') == 'Development':
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'auxilium.settings.development')
elif os.environ.get('DJANGO_ENVIRONMENT') == 'VirtualMachine':
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'auxilium.settings.virtualmachine')
else:
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'auxilium.settings.container')

from django.core.asgi import get_asgi_application
application = get_asgi_application()
