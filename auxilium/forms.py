"""
forms
ICS4U
Kenneth Chen
June 2023
Description: Sets up user signup form, login form, and contact form
"""

import requests
from django import forms
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Div, Submit, Field, HTML

from allauth.account.forms import SignupForm, LoginForm, PasswordField
from captcha.fields import ReCaptchaField
from captcha.widgets import ReCaptchaV3

class AllauthSignupForm(SignupForm):
    """
    Class that sets up form through which users register a new account.
    Inherits:
        SignupForm: built-in Django form used for signups
    Attr:
        password1 (str): User's input from first password field
        password2 (str): User's input from second password field --> used for password confirmation
        captcha (str): CAPTCHA status
    """
    password1 = PasswordField(label=_("Password"))
    password2 = PasswordField(label=_("Password (again)"))
    captcha = ReCaptchaField(label='', widget=ReCaptchaV3)

    def signup(self, *args, **kwargs):
        """Method to complete signup"""
        return super(AllauthSignupForm, self).login(*args, **kwargs)

class AllauthLoginForm(LoginForm):
    """
    Class that sets up form through which users log into a pre-existing account
    Inherits:
        SignupForm: built-in Django form used for login
    Attr:
        captcha (str): CAPTCHA status
    """
    captcha = ReCaptchaField(label='', widget=ReCaptchaV3)

    def login(self, *args, **kwargs):
        """Method to complete login"""
        return super(AllauthLoginForm, self).login(*args, **kwargs)

class ContactForm(forms.Form):
    """
    Class to set up form through which users can contact the adminstration using email
    Inherits:
        forms.Form: built-in Django class for an alternative base form
    Attr:
        from_email (str): the email address the user is indicating as the sender in the field
        subject (str): subject of email indicated in field
        message (str): the contents of the email
    """
    from_email = forms.EmailField(required=True)
    subject = forms.CharField(required=True)
    message = forms.CharField(widget=forms.Textarea, required=True)

    def __init__(self, *args, **kwargs):
        """Method to complete the email sending"""
        super(ContactForm, self).__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_tag = False

        self.helper.layout = Layout(
            Field('from_email'),
            Field('subject'),
            Field('message'),
            HTML('<input type="hidden" id="g-recaptcha-response" name="g-recaptcha-response">'),
            Submit('sent', _('Send'), css_class='btn-primary submit_button'),
        )
