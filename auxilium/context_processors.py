"""
context_processors
ICS4U
Kenneth Chen
June 2023

Defines constants for website (provinces as of right now)
"""

from django.conf import settings


def global_settings(request):
    """
    Functions that add custom variables to the context of every template rendered by Django
    Args:
        request (str): HTTP request
    """
    return {
        'GOOGLE_ANALYTICS_TRACKING_ID': settings.GOOGLE_ANALYTICS_TRACKING_ID, # Custom setting that holds Google Analytics tracking ID for project
        'RECAPTCHA_PUBLIC_KEY': settings.RECAPTCHA_PUBLIC_KEY, # Custom setting that contains public key for reCAPTCHA integration
        'SITE_NAME': settings.SITE_NAME,
        'SITE_URL': settings.SITE_URL
    }