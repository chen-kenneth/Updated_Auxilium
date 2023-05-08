import sys
import requests
import pandas as pd
import os
import ssl
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render, redirect
from django.http import HttpResponseRedirect
from django.utils.translation import gettext as _
from django.views import generic

from . import forms
from .utils import SendEmail

# Remove SSL verification certificate for HTTPS connections
if (not os.environ.get('PYTHONHTTPSVERIFY', '') and
        getattr(ssl, '_create_unverified_context', None)):
    ssl._create_default_https_context = ssl._create_unverified_context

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
            SHEET_ID = '1lW2umi03rYrF_lIBN0QtQcYVJwd5STlpZWDxqRkyI70'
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
                    mentors.append([row['Full Name'], row['Mentor Grade'], row[
                        "Which subject is your FIRST preference to teach? (must have an 85% or higher in related course)"], row[
                                        "Which subject is your SECOND preference to teach? (must have an 85% or higher in related course)"]])
                if row['Are you applying to be a mentor or mentee?'] == "Mentee":
                    mentees.append(
                        [row['Full Name'], row['Mentee Grade'], row["Which subject would be your FIRST choice to study?"],
                        row["Which subject would be your SECOND choice to study?"]])


            class Mentor:
                def __init__(self, name, email, school, grade, subj1, subj2, num_mentees):
                    self.name = name
                    self.email = email
                    self.school = school
                    self.grade = int(grade.split()[1])
                    self.subj1 = subj1
                    self.subj2 = subj2
                    self.num_mentees = int(num_mentees)
                    self.possible_mentees = ""

                # @staticmethod
                # def __str__(self):
                #     return "Mentor" + self.name + self.grade + self.subj1 + self.subj2

                def subjChecker(self, mentee):
                    # Temporarily keep structure so can easily change method to give point values in future to optimize
                    if self.subj1 == mentee.subj1:
                        return True
                    elif self.subj1 == mentee.subj2:
                        return True
                    elif self.subj2 == mentee.subj1:
                        return True
                    elif self.subj2 == self.subj2:
                        return True

                def findPairingSubj(self, mentee):
                    if self.subj1 == mentee.subj1:
                        return self.subj1
                    elif self.subj1 == mentee.subj2:
                        return self.subj1
                    elif self.subj2 == mentee.subj1:
                        return self.subj2
                    elif self.subj2 == self.subj2:
                        return self.subj2

                def checkPossibleMentee(self, mentee):
                    return self.grade - mentee.grade >= 2 and Mentor.subjChecker(self, mentee)

                def findPossibleMentees(self, lst_mentees):
                    """
                    Finds all possible mentees for a given mentor
                    Args:
                    lst_mentees: a list of all mentees
                    Returns:
                    possible_mentees: A 2D list --> [mentee, pairingSubj]
                    """
                    for mentee in lst_mentees:
                        possible_mentees = []
                        isPossible = Mentor.checkPossibleMentee(self, mentee)
                        if isPossible:
                            possible_mentees.append([mentee, Mentor.findPairingSubj(self, mentee)])
                    return possible_mentees

                def setPossibleMenteesAttr(self, possible_mentees):
                    """
                    Void function that assigns a new attribute (.possible_mentees) to a mentor object
                    Args:
                    possible_mentees (list): A list of possible mentees (mentee objects) for a mentor
                    """
                    setattr(self, "possible_mentees", possible_mentees)

                def sortPossibleMentees(self, possible_mentees):
                    """
                    Function that sorts a list of potential mentees for a mentor
                    Args:
                    possible_mentees: A list of possible mentees for a mentor
                    Returns:
                    sorted_possible_mentees: A sorted list of possible mentees for a mentor (sorted according to most niche as well as most prioritized)
                    """
                    return sorted(possible_mentees, key=lambda x: len(x[0].possible_mentors))


            class Mentee:
                def __init__(self, name, grade, subj1, subj2):
                    self.name = name
                    self.grade = int(grade.split()[1])
                    self.subj1 = subj1
                    self.subj2 = subj2
                    self.possible_mentors = ""
                    self.paired_mentor = ""

                # @staticmethod
                # def __str__(self):
                #     return "Mentee" + self.name + self.grade + self.subj1 + self.subj2

                def subjChecker(self, mentor):
                    if mentor.subj1 == self.subj1:
                        return True
                    elif mentor.subj1 == self.subj2:
                        return True
                    elif mentor.subj2 == self.subj1:
                        return True
                    elif mentor.subj2 == self.subj2:
                        return True

                def findPairingSubj(self, mentor):
                    if mentor.subj1 == self.subj1:
                        return mentor.subj1
                    elif mentor.subj1 == self.subj2:
                        return mentor.subj1
                    elif mentor.subj2 == self.subj1:
                        return mentor.subj2
                    elif mentor.subj2 == self.subj2:
                        return mentor.subj2

                def checkPossibleMentor(self, mentor):
                    return mentor.grade - self.grade >= 2 and Mentee.subjChecker(self, mentor)

                def findPossibleMentors(self, lst_mentors):
                    """
                    Finds all possible mentors for a given mentee
                    Args:
                    lst_mentors: a list of all mentors
                    Returns:
                    possible_mentors: A 2D list --> [mentor, pairingSubj]
                    """
                    for mentor in lst_mentors:
                        possible_mentors = []
                        isPossible = Mentee.checkPossibleMentor(self, mentor)
                        if isPossible:
                            possible_mentors.append([mentor, Mentee.findPairingSubj(self, mentor)])
                    return possible_mentors

                def setPossibleMentorsAttr(self, possible_mentors):
                    """
                    Void function that assigns a new attribute (.possible_mentors) to a mentee object
                    Args:
                    possible_mentors (list): A list of possible mentors (mentor objects) for a mentee
                    """
                    setattr(self, "possible_mentors", possible_mentors)

                def sortPossibleMentors(self, possible_mentors):
                    """
                    Function that sorts a list of potential mentors for a mentee
                    Args:
                    possible_mentors: A list of possible mentors for a mentee
                    Returns:
                    sorted_possible_mentors: A sorted list of possible mentors for a mentee (sorted according to least niche)
                    """
                    return sorted(possible_mentors, key=lambda x: len(x[0].possible_mentees))


            def binarySearchString(L, x):
                if len(L) == 0:
                    return -1
                low = 0
                high = len(L) - 1
                # Repeat until the pointers low and high meet each other
                while low <= high:

                    mid = low + (high - low)//2

                    if L[mid] == x:
                        return mid

                    elif L[mid] < x:
                        low = mid + 1

                    else:
                        high = mid - 1
                return -1

            def pair_mentors_and_mentees(mentors, mentees):
                """
                Args:
                    mentors: list of mentor objects (sorted)
                    mentees: list of mentee objects (sorted)
                """
                pairs = []
                already_paired = []

                for mentor in mentors:
                    index = 0
                    if len(mentors) < 40:
                        while mentor.possible_mentees[index][0].paired_mentor == "":
                            setattr(mentor.possible_mentees[index][0], "paired_mentor", mentor)
                            pairs.append([mentor, mentor.possible_mentees[index][0], mentor.possible_mentees[index][1]])
                        else:
                            index += 1
                    else:
                        while binarySearchString(already_paired, mentor.possible_mentees[index][0].name) != -1:
                            index += 1
                            if len(mentor.possible_mentees) <= index:
                                break
                        else:
                            setattr(mentor.possible_mentees[index][0], "paired_mentor", mentor)  # set as attribute just in case and for ease of access later on
                            pairs.append([mentor, mentor.possible_mentees[index][0], mentor.possible_mentees[index][1]])
                            already_paired.append(mentor.possible_mentees[index][0].name)
                            already_paired.sort()

                return pairs



                # for mentor in mentors:
                #     possible_mentees = mentor.findPossibleMentees(mentees)
                #
                #     if len(possible_mentees) == 0:
                #         continue
                #
                #     possible_mentees.sort(key=lambda x: mentor.subjChecker(x[0]), reverse=True)
                #     possible_mentees.sort(key=lambda x: mentor.grade - x[0].grade, reverse=True)
                #
                #     for mentee in possible_mentees:
                #         if len(mentee[0].possible_mentors) == 0:
                #             pair = [mentor, mentee[0], mentee[1]]
                #             pairs.append(pair)
                #             mentor.num_mentees += 1
                #             mentee[0].num_mentors += 1
                #             break
                #
                # return pairs


            # Process data
            mentors_list = []
            mentees_list = []

            for mentor in mentors:
                mentors_list.append(Mentor(mentor[0], "email", "school", mentor[1], mentor[2], mentor[3], "1"))

            for mentee in mentees:
                mentees_list.append(Mentee(mentee[0], mentee[1], mentee[2], mentee[3]))

            for mentor in mentors_list:
                possible_mentees = []
                for mentee in mentees_list:
                    isPossible = mentee.checkPossibleMentor(mentor)
                    if isPossible:
                        possible_mentees.append([mentee, mentee.findPairingSubj(mentor)])
                mentor.setPossibleMenteesAttr(possible_mentees)

            for mentee in mentees_list:
                possible_mentors = []
                for mentor in mentors_list:
                    isPossible = mentee.checkPossibleMentor(mentor)
                    if isPossible:
                        possible_mentors.append([mentor, mentee.findPairingSubj(mentor)])
                mentee.setPossibleMentorsAttr(possible_mentors)

            for mentor in mentors_list:
                setattr(mentor, "possible_mentees", mentor.sortPossibleMentees(mentor.possible_mentees))

            for mentee in mentees_list:
                setattr(mentee, "possible_mentors", mentee.sortPossibleMentors(mentee.possible_mentors))

            pairing_list_objects = pair_mentors_and_mentees(mentors_list, mentees_list)
            pairing_list = []
            for i in pairing_list_objects:
                pairing_list.append([i[0].name, i[1].name, i[2]])
            # pairing_list = [
            #     ['Science', 'Mentor Ken', 'John Doe'],
            #     ['Geography', 'Jordon John', 'Kendra Joe']
            # ]
            kwargs['pairing_list'] = pairing_list
            return super(PairingPage, self).get(request, *args, **kwargs)
        except:
            print("ERROR HERE")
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
            #Auxilium Registration Form (Responses)
            SHEET_ID = '1lW2umi03rYrF_lIBN0QtQcYVJwd5STlpZWDxqRkyI70'
            SHEET_NAME = 'Form%20Responses%201'
            url = f'https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={SHEET_NAME}'
            df = pd.read_csv(url)

            members = [0,0]
            mentor_grades = [0,0,0,0]
            mentee_grades = [0,0,0,0]

            raw_reg = []
            for index, row, in df.iterrows():
                print(row["Are you applying to be a mentor or mentee?"])
                if row["Are you applying to be a mentor or mentee?"] == "Mentor":
                    members[0] += 1
                    if row["Mentor Grade"] == "Grade 9":
                        mentor_grades[0] += 1
                    elif row["Mentor Grade"] == "Grade 10":
                        mentor_grades[1] += 1
                    elif row["Mentor Grade"] == "Grade 11":
                        mentor_grades[2] += 1
                    elif row["Mentor Grade"] == "Grade 12":
                        mentor_grades[3] += 1
                if row["Are you applying to be a mentor or mentee?"] == "Mentee":
                    members[1] += 1
                    if row["Mentee Grade"] == "Grade 7":
                        mentee_grades[0] += 1
                    elif row["Mentee Grade"] == "Grade 8":
                        mentee_grades[1] += 1
                    elif row["Mentee Grade"] == "Grade 9":
                        mentee_grades[2] += 1
                    elif row["Mentee Grade"] == "Grade 10":
                        mentee_grades[3] += 1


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


            # members = [32, 50]
            # mentor_grades = [32, 50, 20, 19]
            # mentee_grades = [12, 80, 30, 19]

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