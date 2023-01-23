import pandas as pd

SHEET_ID = '1V6-h-ANeyXDfBiLzAR4D6mSR4lQgwtdVM6OYit9kjz0'
SHEET_NAME = 'Cases'
url = f'https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={SHEET_NAME}'
df = pd.read_csv(url)

# Header
print(df.columns.values.tolist())

# Iterate rows
for index, row in df.iterrows():
    print(index, row['Region'], row['Cases'])
