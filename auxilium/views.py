"""
views
ICS4U
Kenneth Chen
June 2023
Description: Sets up views and handlers for webpages. Handles HTTP requests and generates responses, also rendering HTML templates.
- Home
- Programs
- Resources
- Registration
- Log Hours
- About
- Pairing
- Report
"""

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
"""INCLUDE ONLY WHEN TESTING LOCAL DEVELOPMENT; REMOVE IN PRODUCTION CODE"""
# if (not os.environ.get('PYTHONHTTPSVERIFY', '') and
#         getattr(ssl, '_create_unverified_context', None)):
#     ssl._create_default_https_context = ssl._create_unverified_context

class HomePage(generic.TemplateView):
    """View for Home Page"""
    template_name = 'home.html' # Renders Home HTML template


class ProgramsPage(generic.TemplateView):
    """View for Programs Page"""
    template_name = 'programs.html' # Renders Programs HTML template


class ResourcesPage(generic.TemplateView):
    """View for Resources Page"""
    template_name = 'resources.html' # Renders Resources HTML template


class RegistrationPage(generic.TemplateView):
    """View for Registration Page"""
    template_name = 'registration.html' # Renders Registration HTML template


class LogHoursPage(generic.TemplateView):
    """View for Log Hours Page"""
    template_name = 'log_hours.html' # Renders Log Hours HTML template


class AboutPage(generic.TemplateView):
    template_name = 'about.html' #Renders about.html
    http_method_names = ['get', 'post'] #Handles both GET and POST requests

    def get(self, request, *args, **kwargs):
        """
        Handles GET requests for the about page. Retrieves an instance of the ContactForm and renders the about page template.
        Args:
            request: The HTTP request object.
            *args
            **kwargs
        Returns:
            HttpResponse: The HTTP response object.
        """
        try:
            kwargs['contact_form'] = forms.ContactForm() #NOTE: Contact form not yet rendered in HTML template
            return super(AboutPage, self).get(request, *args, **kwargs)
        except:
            messages.error(request, f'Show about error - {sys.exc_info()}')
            return redirect('home')

    def post(self, request, *args, **kwargs):
        """
        Handles POST requests for the about page. Processes the submitted ContactForm, validates the reCAPTCHA response, sends an email if validation is successful, and displays appropriate messages.
        Args:
            request: The HTTP request object.
            *args
            **kwargs
        Returns:
            HttpResponseRedirect: The HTTP response redirecting to '/about'.
        """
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
    """
    Class-based view to show profile of logged-in user
    Inherits:
        LoginRequiredMixin: Makes sure user is logged in
        generic.TemplateView: Renders template
    Attr:
        template_name (str): a string representing the name of template being loaded
        http_method_names (list): a list with possible HTTP requests for template
    """    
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
                    """
                    Initializes the Mentor Class
                    Args:
                        name (str): Mentor's name
                        email (str): Mentor's email
                        school (str): Mentor's school (not used)
                        grade (int): Mentor's grade
                        subj1 (str): Mentor's most preferred subject to teach
                        subj2 (str): Mentor's second most preferred subject to teach
                        num_mentee (int): The number of mentees each Mentor wants (only one right now)
                        possible_mentees (str --> list): a list of all possible mentees for the Mentor
                        paired_mentee (str --> Mentee object): the Mentor's assigned mentee
                    """
                    self.name = name
                    self.email = email
                    self.school = school
                    self.grade = int(grade.split()[1])
                    self.subj1 = subj1
                    self.subj2 = subj2
                    self.num_mentees = int(num_mentees)
                    self.possible_mentees = ""
                    self.paired_mentee = ""

                # @staticmethod
                # def __str__(self):
                #     return "Mentor" + self.name + self.grade + self.subj1 + self.subj2

                def subjChecker(self, mentee):
                    """
                    Checks if the Mentor object and Mentee object have at least one common preferred subject.
                    Args:
                        mentee (Mentee object): Mentee object whose subject is being checked
                    Returns:
                        (bool): a boolean representing whether or not Mentor and Mentee have a common preferred subject
                    """
                    # Temporarily keep structure so can easily change method to give point values in future to optimize
                    if self.subj1 == mentee.subj1:
                        return True
                    elif self.subj1 == mentee.subj2:
                        return True
                    elif self.subj2 == mentee.subj1:
                        return True
                    elif self.subj2 == self.subj2:
                        return True
                    else:
                        return False

                def findPairingSubj(self, mentee):
                    """
                    Finds the most suitable matching subject for a Mentor/Mentee pair.
                    Args:
                        mentee (Mentee object): the mentee object that is being paired
                    Returns:
                        (str): a string representing the subject that will be associated with the pair
                    """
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
                    curr_possible_mentees = []
                    for mentee in lst_mentees:
                        isPossible = Mentor.checkPossibleMentee(self, mentee)
                        if isPossible:
                            curr_possible_mentees.append([mentee, Mentor.findPairingSubj(self, mentee)])
                    return curr_possible_mentees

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
                    else:
                        return False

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
                    curr_possible_mentors: A 2D list --> [mentor, pairingSubj]
                    """
                    curr_possible_mentors = []
                    for mentor in lst_mentors:
                        isPossible = Mentee.checkPossibleMentor(self, mentor)
                        if isPossible:
                            curr_possible_mentors.append([mentor, Mentee.findPairingSubj(self, mentor)])
                    return curr_possible_mentors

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
                """
                Function that finds index of a mentor/mentee name in the pre-existing, sorted mentor/mentee list. Used to efficiently check whether or not the given mentor/mentee is in another pair already.
                --> Will only be applied when the number of mentors is greater than 40
                Args:
                    L (list): the list being searched through (either list of Mentor or Mentee objects)
                    x (str): the target string --> Mentor/Mentee name being found
                Returns:
                    (int): either index of target string, or -1 if string is not found
                """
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
                Pairs mentors and mentee by pairing each mentor with the mentee with the lowest number of possible mentees. Then, 
                Args:
                    mentors (list): list of mentor objects (sorted)
                    mentees (lost): list of mentee objects (sorted)
                Returns:
                    pairs (2D list): 2D list of all pairs --> 1D list in form [mentor name, mentee name, subject]
                """
                pairs = []
                already_paired = []

                for mentor in mentors:
                    index = 0
                    if len(mentors) < 25: # If there are fewer than 30 mentors, program will not use binary search for efficiency reasons
                        while mentor.possible_mentees[index][0].paired_mentor == "":
                            setattr(mentor.possible_mentees[index][0], "paired_mentor", mentor)
                            setattr(mentor, "paired_mentee", mentor.possible_mentees[index][0])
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
                            setattr(mentor, "paired_mentee", mentor.possible_mentees[index][0])
                            pairs.append([mentor, mentor.possible_mentees[index][0], mentor.possible_mentees[index][1]])
                            already_paired.append(mentor.possible_mentees[index][0].name)
                            already_paired.sort()

                return pairs


            # Process mentor and mentee information into objects
            mentors_list = []
            mentees_list = []

            for mentor in mentors:
                mentors_list.append(Mentor(mentor[0], "email", "school", mentor[1], mentor[2], mentor[3], "1"))

            for mentee in mentees:
                mentees_list.append(Mentee(mentee[0], mentee[1], mentee[2], mentee[3]))

            for mentor in mentors_list:
                # for mentee in mentees_list:
                #     isPossible = mentee.checkPossibleMentor(mentor)
                #     if isPossible:
                #         possible_mentees.append([mentee, mentee.findPairingSubj(mentor)])
                possible_mentees = mentor.findPossibleMentees(mentees_list)
                mentor.setPossibleMenteesAttr(possible_mentees)

            for mentee in mentees_list:
                possible_mentors = mentee.findPossibleMentors(mentors_list)
                mentee.setPossibleMentorsAttr(possible_mentors)

            # For each mentor, sort their possible_mentees list, in the order of least to most possible mentors
            # That way, the mentees that have the fewest possible mentors are paired first, more likely to lead to a global optimum
            for mentor in mentors_list:
                setattr(mentor, "possible_mentees", mentor.sortPossibleMentees(mentor.possible_mentees))
            # Likewise vice versa
            for mentee in mentees_list:
                setattr(mentee, "possible_mentors", mentee.sortPossibleMentors(mentee.possible_mentors))

            paired_list = pair_mentors_and_mentees(mentors_list, mentees_list)

            # Create final pairing list
            pairing_list = []
            for i in paired_list:
                pairing_list.append([i[2], i[0].name, i[1].name])

            # Finds unpaired mentees --> adminstator should go to spreadsheet and manually highlight unpaired mentees
            unpaired_mentees = []
            print("Unpaired Mentees:")
            for mentee in mentees_list:
                if mentee.paired_mentor == "":
                    unpaired_mentees.append(mentee.name)

            # Finds unpaired mentors --> adminstator should go to spreadsheet and manually highlight unpaired mentors
            unpaired_mentors = []
            print("Unpaired Mentors")
            for mentor in mentors_list:
                if mentor.paired_mentee == "":
                    unpaired_mentors.append(mentor.name)

            #UPDATE TO DISPLAY UNPAIRED MENTORS AND UNPAIRED MENTEES AT THE BOTTOM OF THE PAGE
            kwargs['pairing_list'] = pairing_list
            kwargs['unpaired_mentors'] = unpaired_mentors
            kwargs['unpaired_mentees'] = unpaired_mentees
            return super(PairingPage, self).get(request, *args, **kwargs)
        except:
            messages.error(
                request, f'Pairing page error - {sys.exc_info()}')
            return redirect('pairing')


# class ReportPage(generic.TemplateView):
class ReportPage(LoginRequiredMixin, generic.TemplateView):
    template_name = 'report.html'
    http_method_names = ['get']

    def get(self, request, *args, **kwargs):
        try:
            user = request.user
            # Auxilium Registration Form (Responses)
            SHEET_ID = '1lW2umi03rYrF_lIBN0QtQcYVJwd5STlpZWDxqRkyI70'
            SHEET_NAME = 'Form%20Responses%201'
            url = f'https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={SHEET_NAME}'
            df = pd.read_csv(url)

            members = [0, 0]
            mentor_grades = [0, 0, 0, 0]
            mentee_grades = [0, 0, 0, 0]

            raw_reg = []
            for index, row, in df.iterrows():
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
                                row[
                                    "How much time did you spend mentoring in total this week? Can include work on the side relating to Auxilium (including prep time, making lesson plans, communication, etc.)"],
                                row["What is the name of your mentee?"]])


            def binarySearchString(L, x):
                """
                Does a binary search through a list to determine index of a string. Used in program to find mentor name location in database.
                Args:
                    L (list): list of strings being searched through --> mentor names
                    x (str): the target string to be found
                Returns:
                    (int): index of target string, -1 if not found
                """
                if len(L) == 0:
                    return -1
                low = 0
                high = len(L) - 1
                while low <= high:

                    mid = low + (high - low) // 2

                    if L[mid] == x:
                        return mid

                    elif L[mid] < x:
                        low = mid + 1

                    else:
                        high = mid - 1
                return -1


            class Log:
                """A class representing a specific Mentor Log (one row on spreadsheet)"""
                def __init__(self, email, mentor_name, time, mentee_name):
                    """
                    Initializes instance of Log class
                    Args:
                        email (str): email indicated in the log
                        mentor_name (str): mentor name indicated in log
                        time (str): time logged HH:MM:SS
                        mentee_name (str): mentee name indicated in log
                    """
                    self.email = email
                    self.mentor_name = mentor_name
                    self.time = time
                    self.mentee_name = mentee_name


            class Mentor:
                """A class representing a specific Mentor that has logged their hours (multiple Logs can relate to one Mentor)"""
                def __init__(self, mentor_name, email, time, mentee_name):
                    """
                    Initializes instance of Mentor class
                    Args:
                        mentor_name (str): the name of the mentor
                        email (str): the mentor's email
                        time (str): the time in HH:MM:SS, which will then be rounded to nearest 15 mins, and assigned as attribute as a float
                        mentee_name (str): the name of the mentee paired with the mentor
                    """
                    self.mentor_name = mentor_name
                    self.email = email
                    self.time = calculateHours(time)
                    self.mentee_name = mentee_name
                    self._num_logs = 0  # Also track the number of logs a mentor has to check for errors

                def __str__(self):
                    """
                    Magic method for printing out Mentor object
                    Returns:
                        (str): a string that clearly indicates mentor name, mentee name, and email
                    """
                    return ("Mentor: " + self.mentor_name + " Mentee: " + self.mentee_name + " Email: " + self.email)
                
                def updateTime(self, log):
                    """
                    Updates the time attribute of a Mentor instance
                    Args:
                        log: instance of Log
                    """
                    self.time += calculateHours(log.time)

                def updateNumLogs(self):
                    """
                    Updates the number of logs a mentor has inputted (to keep track of likely misinputs)
                    """
                    self._num_logs += 1

            def processName(name):
                """
                Formats name to make it easy to compare
                Args:
                    name (str): either mentor or mentee name to be formatted
                Returns:
                    (str): the string all lowercase and no whitespace
                """
                return name.lower().replace(" ","")

            def duplicateChecker(all_mentors, log):
                """
                Function that does a comprehensive check to see whether or not mentor already is in database. Formats all names by getting rid of spaces and uppercases.
                1. Checks whether or not mentor name matches with another mentor in database
                2. Checks whether or not mentee name matches with a corresponding mentee already in database
                3. Checks whether or not the email matches with another email already in database (emails will be case-sensitive)
                Args:
                    all_mentors (list): a list of all unique mentor objects which exist right now
                    log (Log object): the current log being processed
                Returns:
                    (str) A string representing the type of match that is found
                    mentor_obj (Mentor object): the matching pre-existing mentor object
                """
                if len(all_mentors) == 0:
                    return False, None
                for mentor_obj in all_mentors: #Loops through all mentor objects in existing databse of mentors
                    if processName(mentor_obj.mentor_name) == processName(log.mentor_name):
                        return "Mentor", mentor_obj
                    elif processName(mentor_obj.mentee_name) == processName(log.mentee_name):
                        return "Mentee", mentor_obj
                    elif mentor_obj.email == log.email:
                        return "Email", mentor_obj
                else: # Returns False and None if no match is found
                    return False, None


            def calculateHours(time):
                """
                Calculates the time that was added in a given log
                Args:
                    time (str): raw input of time --> H:MM:SS
                Returns:
                    (float): a decimal that represents the new calculated amount of time a mentor has logged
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
                Args:
                    hours (int): the number of hours that mentor has logged
                    minutes (int): the number of number that mentor has logged
                Returns:
                    (float): a decimal that represents their rounded logging hours (ie: 1.5 --> 1 hour 30 minutes)
                """
                if 0 <= minutes < 7.5:
                    return float(hours)
                elif minutes < 22.5:
                    return float(str(hours) + ".25")
                elif minutes < 37.5:
                    return float(str(hours) + ".5")
                elif minutes < 52.5:
                    return float(str(hours) + ".75")
                else:
                    return float(hours + 1)


            def flagLikelyErrors(mentor):
                """
                Flags mentors with extremely low number of logs (likely to be misinputs)
                Args:
                    mentor (instance of Mentor): the mentor that is being looked over
                Returns:
                    (bool): a boolean indicating whether or not the mentor is likely to be incorrect information
                """
                return mentor._num_logs <= 1

            # Main driver code
            existing_mentors = []
            hour_logs = []

            # Adds each log into a list where they become objects of Log class instead
            for entry in raw_logs:
                email, mentor_name, time, mentee_name = entry[0], entry[1], entry[2], entry[
                    3]
                obj_entry = Log(email, mentor_name, time, mentee_name)
                matchType, matchingValue = duplicateChecker(existing_mentors, obj_entry)
                # Writing code structure in this form to leave easy room for future adjustments
                if matchType == "Mentor":
                    matchingValue.updateTime(obj_entry)
                    matchingValue.updateNumLogs()
                elif matchType == "Mentee":
                    matchingValue.updateTime(obj_entry)
                    matchingValue.updateNumLogs()
                elif matchType == "Email":
                    matchingValue.updatedTime(obj_entry)
                    matchingValue.updateNumLogs()
                else:
                    existing_mentors.append(Mentor(mentor_name, email, time, mentee_name))

            # Loops through each mentor to flag whether or not they are likely to be a misinput or typo
            flagged_mentors = []
            print("Flagged mentors:")
            for mentor in existing_mentors: 
                hour_logs.append([mentor.mentor_name, mentor.time])
                if flagLikelyErrors(mentor):
                    flagged_mentors.append("Mentor: "+ mentor.mentor_name+ ", Mentee: "+ mentor.mentee_name)
                    print(mentor) # Object overloading here
            #Prepare to export information to report.html where data will be charted
            kwargs['members'] = members
            kwargs['mentor_grades'] = mentor_grades
            kwargs['mentee_grades'] = mentee_grades
            kwargs['hour_logs'] = hour_logs
            kwargs['flagged_mentors'] = flagged_mentors

            return super(ReportPage, self).get(request, *args, **kwargs)
        except:
            messages.error(
                request, f'Report page error - {sys.exc_info()}')
            return redirect('pairing')