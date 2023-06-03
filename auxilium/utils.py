"""
urls
ICS4U
Kenneth Chen
June 2023
Description: Defines URL patterns and routes incoming requests to corresponding view.
"""

from django.conf import settings
from django.core.mail import send_mail

import logging
logger = logging.getLogger('project')

def SendEmail(subject, message, to=None, files=None):
    """
    Sends an email with the specified subject, message, recipients, and optional file attachments
    Args:
        subject (str): The subject of the email.
        message (str): The body of the email.
        to (list, optional): List of email addresses to send the email to. Defaults to None.
        files (list, optional): List of file paths to be attached to the email. Defaults to None.
    """
    try:
        send_mail(
            subject,
            message,
            settings.EMAIL_HOST_USER,
            [settings.WEBMASTER_1, settings.WEBMASTER_2],
            fail_silently=False,
        )    
    except Exception as e:
        logger.info('Error - send_email: {} - '.format(e, subject))
        send_mail(
            f'Error - {subject}',
            message,
            settings.EMAIL_HOST_USER,
            [settings.WEBMASTER_1, settings.WEBMASTER_2],
            fail_silently=False,
        )

