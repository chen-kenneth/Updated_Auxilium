import os
import ssl
import pandas as pd

if (not os.environ.get('PYTHONHTTPSVERIFY', '') and
        getattr(ssl, '_create_unverified_context', None)):
    ssl._create_default_https_context = ssl._create_unverified_context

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
    def __init__(self, email, mentor_name, time, mentee_name):
        self.email = email
        self.mentor_name = mentor_name
        self.time = time
        self.mentee_name = mentee_name


class Mentor:
    def __init__(self, mentor_name, email, time, mentee_name):
        self.mentor_name = mentor_name
        self.email = email
        self.time = calculateHours(time)
        self.mentee_name = mentee_name
        self.num_logs = 0  # Also track the number of logs a mentor has to check for errors

    def updateTime(self, log):
        self.time += calculateHours(log.time)

    def updateNumLogs(self):
        self.num_logs += 1

def processName(name):
    """Formats name to make it easy to compare"""
    return name.lower().replace(" ","")

def duplicateChecker(all_mentors, log):
    """
    Function that does a comprehensive check to see whether or not mentor already is in database
    Args:
        all_mentors (list): a list of all unique mentor objects which exist right now
        log (Log object): the current log being processed
    Returns:
        (str) A string representing the type of match that is found, and its specified value

    """
    if len(all_mentors) == 0:
        return False, None
    for mentor_obj in all_mentors:
        if processName(mentor_obj.mentor_name) == processName(log.mentor_name):
            return "Mentor", mentor_obj
        elif processName(mentor_obj.mentee_name) == processName(log.mentee_name):
            return "Mentee", mentor_obj
        elif mentor_obj.email == log.email:
            return "Email", mentor_obj
    else:
        return False, None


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
    """
    if mentor.num_logs <= 1:
        return "Mentor: " + mentor.mentor_name + " Mentee: " + mentor.mentee_name


processed_logs = {}
existing_mentors = []
hour_logs = []
class_lst_log = []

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

for mentor in existing_mentors:
    hour_logs.append([mentor.mentor_name, mentor.time])
    print(flagLikelyErrors(mentor))

# for entry in raw_logs:
#     email, mentor_name, time, mentee_name = entry[0], entry[1], entry[2], entry[3]
#     # Checks exclusively name for duplicates --> if there is name duplicate check for [email, name] in existing_mentors
#     if name in existing_mentors:
#         processed_logs[name] += calculateHours(time)
#     else:
#         processed_logs[name] = calculateHours(time)
#         existing_mentors.append(name)

# for i in processed_logs:
#     hour_logs.append([i, processed_logs[i]])


print(members)
print(mentor_grades)
print(mentee_grades)
print(hour_logs)
