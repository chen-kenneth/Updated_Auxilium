"""
ICS4U
Kenneth Chen
June 2023
Sets up local development environment --> for local development "python manage.py runserver"
Update: Now no longer needed, as launch.json file is updated
"""
import os

if os.environ.get('DJANGO_ENVIRONMENT') == 'Development':
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'auxilium.settings.development')
elif os.environ.get('DJANGO_ENVIRONMENT') == 'Container':
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'auxilium.settings.container')
else:
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'auxilium.settings.virtualmachine')

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()


# Wrap werkzeug debugger if DEBUG is on
from django.conf import settings
if settings.DEBUG:
    try:
        import django.views.debug
        import six
        from werkzeug.debug import DebuggedApplication

        def null_technical_500_response(request, exc_type, exc_value, tb):
            six.reraise(exc_type, exc_value, tb)

        django.views.debug.technical_500_response = null_technical_500_response
        application = DebuggedApplication(application, evalex=True,
                                          # Turning off pin security as DEBUG is True
                                          pin_security=False)
    except ImportError:
        pass