import sys
import requests
import pandas
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render, redirect
from django.http import HttpResponseRedirect
from django.utils.translation import gettext as _
from django.views import generic

from . import forms
from .utils import SendEmail


class HomePage(generic.TemplateView):
    template_name = 'home.html'


class ProgramsPage(generic.TemplateView):
    template_name = 'programs.html'


class ResourcesPage(generic.TemplateView):
    template_name = 'resources.html'


class RegistrationPage(generic.TemplateView):
    template_name = 'registration.html'


class LogHoursPage(generic.TemplateView):
    template_name = 'log_hours.html'


class AboutPage(generic.TemplateView):
    template_name = 'about.html'
    http_method_names = ['get', 'post']

    def get(self, request, *args, **kwargs):
        try:
            kwargs['contact_form'] = forms.ContactForm()
            return super(AboutPage, self).get(request, *args, **kwargs)
        except:
            messages.error(request, f'Show about error - {sys.exc_info()}')
            return redirect('home')

    def post(self, request, *args, **kwargs):
        try:
            contact_form = forms.ContactForm(request.POST)
            if contact_form.is_valid():
                # Begin reCAPTCHA validation
                recaptcha_response = request.POST.get('g-recaptcha-response')
                data = {'secret': settings.RECAPTCHA_PRIVATE_KEY,
                        'response': recaptcha_response}
                r = requests.post(
                    'https://www.google.com/recaptcha/api/siteverify', data=data)
                result = r.json()
                # End reCAPTCHA validation
                if result['success']:
                    message = 'Email From: {}\n{}'.format(
                        contact_form.cleaned_data['from_email'], contact_form.cleaned_data['message'])
                    SendEmail(
                        subject=contact_form.cleaned_data['subject'], message=message)
                    messages.success(request, _('Email sent!'))
                return HttpResponseRedirect('/about')
            else:
                messages.error(request, _(
                    'There was a problem with the form. Please check the details.'))
                return super(AboutPage, self).get(request, contact_form=contact_form)
        except:
            messages.error(
                request, f'Post about contact error - {sys.exc_info()}')
            return redirect('home')


# class PairingPage(generic.TemplateView):
class PairingPage(LoginRequiredMixin, generic.TemplateView):
    template_name = 'pairing.html'
    http_method_names = ['get']

    def get(self, request, *args, **kwargs):
        try:
            user = request.user
            # your code

            pairing_list = [
                ['Science', 'Mentor Ken', 'John Doe'],
                ['Geography', 'Jordon John', 'Kendra Joe'],
            ]
            kwargs['pairing_list'] = pairing_list
            return super(PairingPage, self).get(request, *args, **kwargs)
        except:
            messages.error(
                request, f'Show edit profile error - {sys.exc_info()}')
            return redirect('pairing')


# class ReportPage(generic.TemplateView):
class ReportPage(LoginRequiredMixin, generic.TemplateView):
    template_name = 'report.html'
    http_method_names = ['get']

    def get(self, request, *args, **kwargs):
        try:
            user = request.user
            members = [32, 50]
            # Grade 7, 8, 9, 10, 11, 12
            grades = [32, 50, 20, 19, 26, 63]
            hour_logs = [
                {'Name': 'Mentor Ken', 'hours': 15},
                {'Name': 'Jordon John', 'hours': 25}
            ]

            kwargs['members'] = members
            kwargs['grades'] = grades
            kwargs['hour_logs'] = hour_logs
            return super(ReportPage, self).get(request, *args, **kwargs)
        except:
            messages.error(
                request, f'Show edit profile error - {sys.exc_info()}')
            return redirect('pairing')
