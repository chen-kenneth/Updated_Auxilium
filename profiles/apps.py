"""
profiles/apps
ICS4U
Kenneth Chen
June 2023
Description: Defines configuration for profiles application
"""

from django.apps import AppConfig


class ProfileConfig(AppConfig):
    """
    Class for configuration of app
    Inherits:
        AppConfig: Built-in Django class "representing a Django application and its configuration" (copied from Django docstring)
    Args:
        name (str): name of the the app --> "profiles"
        verbose_name (str): readable name for app display
    """
    name = 'profiles'
    verbose_name = 'User Profiles'

    def ready(self):
        """Method called when app is ready"""
        from . import signals   # Import signals module to ensure signals are registered
