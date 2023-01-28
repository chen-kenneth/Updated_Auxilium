import os
import ssl
import pandas as pd

if (not os.environ.get('PYTHONHTTPSVERIFY', '') and
        getattr(ssl, '_create_unverified_context', None)):
    ssl._create_default_https_context = ssl._create_unverified_context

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
    #print(index, row['Email Address'], row['Full Name'])
    if row['Are you applying to be a mentor or mentee?'] == "Mentor":
        mentors.append([row['Full Name'], row['Mentor Grade'], row["Which subject is your FIRST preference to teach? (must have an 85% or higher in related course)"], row["Which subject is your SECOND preference to teach? (must have an 85% or higher in related course)"]])
    if row['Are you applying to be a mentor or mentee?'] == "Mentee":
        mentees.append([row['Full Name'], row['Mentee Grade'], row["Which subject would be your FIRST choice to study?"], row["Which subject would be your SECOND choice to study?"]])



#Not considering each mentor having multiple mentees and vice versa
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
        if [mentor[0],mentor[2]] in possible_mentors:
            pairs[mentee_name] = [mentor[0],mentor[2]]
        elif [mentor[0],mentor[3]] in possible_mentors:
            pairs[mentee_name] = [mentor[0],mentor[3]]
        mentors.remove(mentor)
        unpaired_mentees.remove(next(mentee for mentee in mentees if mentee[0] == mentee_name))
        break


# print the pairs
for mentee, matched_mentors in pairs.items():
    pairing_list.append([matched_mentors[1], mentee, matched_mentors[0]])
print(pairing_list)