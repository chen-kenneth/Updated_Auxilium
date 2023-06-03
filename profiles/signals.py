"""
profiles/signals
ICS4U
Kenneth Chen
June 2023
Page to store signals, which alert the user to something
Source: “Signals,” Django Project, https://docs.djangoproject.com/en/4.1/topics/signals/ (accessed Jun. 2, 2023). 
"""

from django.contrib.auth.models import User
from django.contrib.auth.signals import user_logged_in
from django.db.models.signals import post_save
from django.dispatch import receiver
from . import models

import logging
logger = logging.getLogger('project')


@receiver(post_save, sender=User)
def create_profile_handler(sender, instance, created, **kwargs):
    """
    Function that, upon receiving a signal, creates a profile object for newly created User instance
    Args:
        sender: User model that sent the signal
        instance: newly created User instance
        created (bool): a boolean indicating if the instance was newly created
        **kwargs:
    """
    if not created:
        return
    # Create the profile object, only if it is newly created
    profile = models.Profile(user=instance)
    profile.save()
    logger.info('New user profile for {} created'.format(instance))


@receiver(user_logged_in)
def logged_in_handler(sender, user, request, **kwargs):
    """
    Function that, upon receiving a signal, creates a profile object or newly created instance of User
    Args:
        sender: User model that sent the signal
        user: User object that triggered the signal
        request: HTTP request associated with the signal
        **kwargs
    """
    # After user logged in update email_verified to True
    profile = models.Profile.objects.get(user_id=user.id)
    if not profile.email_verified:
        profile.email_verified = True
        profile.save()
    logger.info("{}' Email is Verfied".format(user))
