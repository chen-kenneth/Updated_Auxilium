"""
profiles/forms
ICS4U
Kenneth Chen
June 2023
Description: Contains form classes for editing user and profile information
"""

from django import forms
from django.conf import settings
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Div, Submit, Field, HTML

from . import models


class UserForm(forms.ModelForm):
    """
    Form for editing user information
    Inherits:
        forms.ModelForm: Built-in Django class for base models
    Attr:
        Meta (Class): inner class that provides metadata about the form
    """
    class Meta:
        """
        Args:
            model (User): specifies associated model as user model
            fields (list): specifies the fields that should be included in the form
        """
        model = get_user_model() 
        fields = ['username']

    def __init__(self, *args, **kwargs):
        """Initializes instance of UserForm"""
        super(UserForm, self).__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_tag = False
        self.helper.layout = Layout(Field('username'))


class ProfileForm(forms.ModelForm):
    """
    Form for editing profile info
    Inherits:
        forms.ModelForm: Built-in Django class for base models
    Attr:
        Meta (Class): inner class that provides metadata about the form
    """
    class Meta:
        """
        Args:
            model (User): specifies associated model as user model
            fields (list): specifies the fields that should be included in the form
        """        
        model = models.Profile
        fields = [
            'bio', 'picture', 'phone_number', 'pobox', 'apt_unit', 'street_num', 'city', 'province', 'country', 'post_code'
        ]

    def __init__(self, *args, **kwargs):
        """Initializes instance of ProfileForm"""
        super(ProfileForm, self).__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_tag = False

        self.helper.layout = Layout(
            Field('bio'),
            Field('picture'),
            Field('phone_number'),
            Field('pobox'),
            Field('apt_unit'),
            Field('street_num'),
            Field('street_name'),
            Field('city'),
            Field('province'),
            Field('country'),
            Field('post_code'),
            Submit('update', _('Update'), css_class='btn-primary'),
        )
