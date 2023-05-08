import os
import ssl
import pandas as pd

if (not os.environ.get('PYTHONHTTPSVERIFY', '') and
        getattr(ssl, '_create_unverified_context', None)):
    ssl._create_default_https_context = ssl._create_unverified_context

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
# hour_logs = [
#     ['Mentor Ken', 15],
#     ['Jordon John', 25]
# ]
# Iterate rows
# for index, row in df.iterrows():
#     #print(index, row['Email Address'], row['What is your full name?'])
#     print(row['What is your full name?'])

print(members)
print(mentor_grades)
print(mentee_grades)
print(hour_logs)
