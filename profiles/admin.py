"""
profiles/admin
ICS4U
Kenneth Chen
June 2023
Description: Sets up admin interface for the User model
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth import get_user_model
from django.utils.html import format_html
from django.urls import reverse

from profiles.models import Profile

User = get_user_model()


class UserProfileInline(admin.StackedInline):
    """
    Inline admin class for the UserProfile model
    Attributes:
        model: UserProfile model
    """
    model = Profile


class UserProfileAdmin(UserAdmin):
    """
    Admin class for the User model with UserProfile inline
    Attr:
        inlines (list): List of inline classes to be displayed in the admin interface
        list_display (tuple): Tuple of fields to be displayed in the list view of the admin interface
    Methods:
        permalink(obj): Returns a formatted HTML link for the permalink field
    """
    inlines = [UserProfileInline]
    list_display = ('is_active', 'email', 'username', 'permalink', 'is_superuser', 'is_staff', 'date_joined')

    def permalink(self, obj):
        """
        Returns a formatted HTML link for the permalink field
        Args:
            obj: User object
        Returns:
            (str): Formatted HTML link for the permalink field
        """
        url = reverse('profiles:show', kwargs={'slug': obj.profile.slug})
        return format_html('<a href="{}">{}</a>'.format(url, '&#x1f517;'))
    permalink.allow_tags = True


admin.site.unregister(User)
admin.site.register(User, UserProfileAdmin)
