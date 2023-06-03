"""
Documents/Pairing
ICS4U
Kenneth Chen
June 
Code file to test and debug Pairing algorithm
"""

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
        pairs ()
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
    print([i[2], i[0].name, i[1].name])

# Finds unpaired mentees --> adminstator should go to spreadsheet and manually highlight unpaired mentees
unpaired_mentees = []
print("Unpaired Mentees:")
for mentee in mentees_list:
    if mentee.paired_mentor == "":
        unpaired_mentees.append(mentee.name)
        print(mentee.name)

# Finds unpaired mentors --> adminstator should go to spreadsheet and manually highlight unpaired mentors
unpaired_mentors = []
print("Unpaired Mentors")
for mentor in mentors_list:
    if mentor.paired_mentee == "":
        unpaired_mentors.append(mentor.name)
        print(mentor.name)