from sqlalchemy.engine import URL
from sqlalchemy import func, create_engine, text
import pyodbc
import pandas as pd
import os
from dotenv import load_dotenv
import matplotlib.pyplot as plt
import datetime
import matplotlib.dates as mdates
import matplotlib.ticker as ticker
import numpy as np

# Database setup
DATABASE_NAME = ["ScrapedColleges", "TestArea"]
index = 1

# Load environment variables
load_dotenv(dotenv_path='../../.env')
UID = os.getenv("UID")
PWD = os.getenv("PASS")

if UID is None or PWD is None:
    raise ValueError("Please set UID and PWD in .env file")

UID = "LOBOSMPC\\" + UID
DRIVER = "ODBC DRIVER 17 FOR SQL SERVER"
SERVER = "WILBUR"
DATABASE = DATABASE_NAME[index]

# Connect to SQL Server
cnxn = pyodbc.connect(
    Trusted_Connection="Yes",
    Driver="ODBC DRIVER 17 FOR SQL SERVER",
    Server=SERVER,
    Database=DATABASE
)

# Query data 

# Query for STEM Classes
request = """
SELECT SECTION_NAME, 
	   CAST(M1_CLASSTIMESTART AS TIME(0)) AS START_TIME, 
	   ENROLLMENTS, 
	   M1_CLASSLOCATIONS,
       CAPACITY
FROM harttest
WHERE
(
	SECTION_NAME LIKE 'ART-%'
	OR SECTION_NAME LIKE 'PHL-%'
	OR SECTION_NAME LIKE 'TAC-%'
	OR SECTION_NAME LIKE 'PHO-%'
	OR SECTION_NAME LIKE 'SPA-%'
	OR SECTION_NAME LIKE 'ASL-%'
	OR SECTION_NAME LIKE 'ENGL-%'
	OR SECTION_NAME LIKE 'ENG-%'
	OR SECTION_NAME LIKE 'ENGM-%'
)
AND M1_CLASSTIMESTART IS NOT NULL 
AND M1_CLASSTIMESTART <> ' '
AND ENROLLMENTS IS NOT NULL 
AND ENROLLMENTS <> ' '
AND M1_CLASSLOCATIONS NOT LIKE '%High School'
ORDER BY START_TIME; 
"""

df = pd.read_sql(request, cnxn)
df['FILL_RATE'] = df['ENROLLMENTS']/df['CAPACITY']
# print("Classes:", df['SECTION_NAME'].unique()) --> query now able to access all classes 
# TODO - x - axis hour increments from 8 - 6, y axis class types (grouped by department), scatter plot 

# Extracting hour from START_TIME
df['START_HOUR'] = df['START_TIME'].apply(lambda t: t.hour)
df['DEPARTMENT'] = df['SECTION_NAME'].str.split('-').str[0]
#df['START_DATETIME'] = df['START_TIME'].apply(lambda t: datetime.datetime.combine(datetime.date.today(), t))

# 3. Plot
plt.figure(figsize=(12, 8))
sc = plt.scatter(
    df['START_HOUR'],       
    df['FILL_RATE'],     
    c=df['ENROLLMENTS'],  
    cmap='viridis',
    s=70
)

# Format x-axis to be readable 
hour_labels = [f'{h % 12 or 12} {"AM" if h < 12 else "PM"}' for h in range(6, 21)]
plt.xticks(ticks=range(6, 21), labels=hour_labels)

plt.xlabel('Class Start Hour')
plt.ylabel('Departments')
plt.title('Enrollment by Class Hour and Study')
plt.colorbar(sc, label='Enrollment')
plt.tight_layout()

# Graphing Linear Regression 
#m, b = np.polyfit(df['START_HOUR'], df['DEPARTMENT'], 1)
#plt.plot(df['START_HOUR'], m*df['START_HOUR'] + b, color = 'red', label = 'Regression Line')
plt.show()


