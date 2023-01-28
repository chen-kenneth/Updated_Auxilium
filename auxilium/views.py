import sys
import requests
import pandas as pd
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
            # Auxilium Registration Form (Responses)
            SHEET_ID = '1p5qV0pt5a77Y7TpkCjoQHxDJlFlZjNL-fTr1shNaQ64'
            SHEET_NAME = 'Form%20Responses%201'
            url = f'https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={SHEET_NAME}'
            df = pd.read_csv(url)

            # Header
            # print(df.columns.values.tolist())

            pairing_list = []
            mentors = []
            mentees = []
            # Iterate rows
            for index, row in df.iterrows():
                # print(index, row['Email Address'], row['Full Name'])
                if row['Are you applying to be a mentor or mentee?'] == "Mentor":
                    mentors.append([row['Full Name'], row['Mentor Grade'], row["Which subject is your FIRST preference to teach? (must have an 85% or higher in related course)"],
                                   row["Which subject is your SECOND preference to teach? (must have an 85% or higher in related course)"]])
                if row['Are you applying to be a mentor or mentee?'] == "Mentee":
                    mentees.append([row['Full Name'], row['Mentee Grade'], row["Which subject would be your FIRST choice to study?"], row["Which subject would be your SECOND choice to study?"]])

            # Not considering each mentor having multiple mentees and vice versa
            pairs = {}
            unpaired_mentors = mentors.copy()
            unpaired_mentees = mentees.copy()

            # Create a dictionary with mentee name as key and a list of possible mentors as values
            possible_pairs = {}
            for mentee in mentees:
                name, grade, preferred_subject1, preferred_subject2 = mentee
                grade = int(grade.split()[1])
                possible_mentors = []
                for mentor in mentors:
                    m_name, m_grade, m_subject1, m_subject2 = mentor
                    m_grade = int(m_grade.split()[1])
                    if m_grade - grade >= 2:
                        if preferred_subject1 == m_subject1:
                            possible_mentors.append([m_name, m_subject1])
                        elif preferred_subject1 == m_subject2:
                            possible_mentors.append([m_name, m_subject2])
                        elif preferred_subject2 == m_subject1:
                            possible_mentors.append([m_name, m_subject1])
                        elif preferred_subject2 == m_subject2:
                            possible_mentors.append([m_name, m_subject2])
                possible_pairs[name] = possible_mentors

            # Sort mentees by the number of possible mentors they have
            sorted_mentees = sorted(possible_pairs, key=lambda x: len(possible_pairs[x]))

            # Pair mentees with the fewest number of possible mentors first
            for mentee_name in sorted_mentees:
                possible_mentors = possible_pairs[mentee_name]
                for mentor in mentors:
                    if [mentor[0], mentor[2]] in possible_mentors:
                        pairs[mentee_name] = [mentor[0], mentor[2]]
                    elif [mentor[0], mentor[3]] in possible_mentors:
                        pairs[mentee_name] = [mentor[0], mentor[3]]
                    mentors.remove(mentor)
                    unpaired_mentees.remove(next(mentee for mentee in mentees if mentee[0] == mentee_name))
                    break

            # print the pairs
            for mentee, matched_mentors in pairs.items():
                pairing_list.append([matched_mentors[1], mentee, matched_mentors[0]])

            # pairing_list = [
            #     ['Science', 'Mentor Ken', 'John Doe'],
            #     ['Geography', 'Jordon John', 'Kendra Joe']
            # ]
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
            mentor_grades = [32, 50, 20, 19]
            mentee_grades = [12, 80, 30, 19]

            # Auxilium Mentor Log Form (Responses)
            SHEET_ID = '1bSgXuY5LTnIRVculTn6yAEhloYE-WGMjA2gzNTYyVfk'
            SHEET_NAME = 'Form%20Responses%201'
            url = f'https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={SHEET_NAME}'
            df = pd.read_csv(url)

            # Header
            # print(df.columns.values.tolist())
            raw_logs = []
            for index, row in df.iterrows():
                raw_logs.append([row["Email Address"], row["What is your full name?"],
                                row["How much time did you spend mentoring in total this week? Can include work on the side relating to Auxilium (including prep time, making lesson plans, communication, etc.)"]])

            members = [32, 50]
            mentor_grades = [32, 50, 20, 19]
            mentee_grades = [12, 80, 30, 19]

            def calculateHours(time):
                """
                Calculates the time that was added in a given log
                :param time (str): raw input of time --> H:MM:SS
                :return (float)
                """
                h = time.split(":")
                hours = int(h[0])
                minutes = int(h[1])
                if minutes >= 60:
                    hours += minutes // 60
                    minutes = minutes % 60
                return roundToNearest(hours, minutes)

            def roundToNearest(hours, minutes):
                """
                Function that rounds a mentor's hours for a given week to the nearest 15 minutes.
                :param hours: int
                :param minutes: int
                :return: float that represents their rounded logging hours (ie: 1.5 --> 1 hour 30 minutes)
                """
                if 0 <= minutes < 7.5:
                    return float(hours)
                elif minutes < 22.5:
                    return float(str(hours)+".25")
                elif minutes < 37.5:
                    return float(str(hours)+".5")
                elif minutes < 52.5:
                    return float(str(hours)+".75")
                else:
                    return float(hours+1)

            processed_logs = {}
            existing_mentors = []
            hour_logs = []

            for entry in raw_logs:
                email, name, time = entry[0], entry[1], entry[2]
                # Checks exclusively name for duplicates --> if there is name duplicate check for [email, name] in existing_mentors
                if name in existing_mentors:
                    processed_logs[name] += calculateHours(time)
                else:
                    processed_logs[name] = calculateHours(time)
                    existing_mentors.append(name)

            for i in processed_logs:
                hour_logs.append([i, processed_logs[i]])
            kwargs['members'] = members
            kwargs['mentor_grades'] = mentor_grades
            kwargs['mentee_grades'] = mentee_grades
            kwargs['hour_logs'] = hour_logs
            return super(ReportPage, self).get(request, *args, **kwargs)
        except:
            messages.error(
                request, f'Show edit profile error - {sys.exc_info()}')
            return redirect('pairing')
