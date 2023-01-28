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
print(df.columns.values.tolist())

pairing_list = []
# Iterate rows
for index, row in df.iterrows():
    print(index, row['Email Address'], row['Full Name'])


# Auxilium Mentor Log Form (Responses)
# SHEET_ID = '1bSgXuY5LTnIRVculTn6yAEhloYE-WGMjA2gzNTYyVfk'
# SHEET_NAME = 'Form%20Responses%201'
# url = f'https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={SHEET_NAME}'
# df = pd.read_csv(url)

# # Header
# print(df.columns.values.tolist())

# members = [32, 50]
# # Grade 7, 8, 9, 10, 11, 12
# grades = [32, 50, 20, 19, 26, 63]
# hour_logs = [
#     {'Name': 'Mentor Ken', 'hours': 15},
#     {'Name': 'Jordon John', 'hours': 25}
# ]
# # Iterate rows
# for index, row in df.iterrows():
#     print(index, row['Email Address'], row['What is your full name?'])
