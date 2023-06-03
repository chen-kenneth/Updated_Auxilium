"""
manage.py
ICS4U
Kenneth Chen
June 2023
Description: Executes requested management command
"""

import os
import sys

def main():
    """
    Entry point of Django management script
    Sets appropriate Django settings module (either Development or Production --> Container not used often)
    """
    if os.environ.get('DJANGO_ENVIRONMENT') == 'Development': #Local machine for development
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'auxilium.settings.development')
    elif os.environ.get('DJANGO_ENVIRONMENT') == 'Container':
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'auxilium.settings.container')
    else:
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'auxilium.settings.virtualmachine') #Virtual Machine & Cloud

    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)

if __name__ == '__main__':
    main()
