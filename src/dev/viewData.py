import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import pandas as pd
import matplotlib.pyplot as plt




### - start of comments - ####
# This script connects to a SQL Server database using SQLAlchemy and retrieves data from a specified table.

load_dotenv()
DATABASE_NAME = ["ScrapedColleges", "TestArea"]
DATABASE_TABLE_NAME = ["Cabrillo", "Hartnell"]
index_Name = 0
index_Table = 1

UID = "LOBOSMPC\\" + os.getenv("UID")
DRIVER = "ODBC DRIVER 17 FOR SQL SERVER"
SERVER = "WILBUR"

#[index_name]
DATABASE = "TestArea"

print("Connecting to database: " + DATABASE)
print("Connecting to table: " + DATABASE_TABLE_NAME[index_Table])
#Create an engine to connect to the MySQL database
engine = create_engine('mssql+pyodbc://@' + SERVER + '/' + DATABASE +
                           '?trusted_connection=yes&driver=ODBC+Driver+17+for+SQL+Server')

#FUTURE ROBERT: Remove WHREE TERM LIKE .... since i am just comfiming taht the table is correct.
query = f"SELECT ENROLLMENTS, SCRAPE_DT  FROM {DATABASE_TABLE_NAME[index_Table]} WHERE TERM LIKE '2025 SPRING%'"

# Execute the query and fetch the results into a DataFrame
df = pd.read_sql(query, engine)

#For testing purposes, print the first few rows of the DataFrame
print(df.head())


#### - end of comments - ####

### - start of comments - ###
# PLAY AROUND With MatPLOTLIB

df['SCRAPE_DT'] = pd.to_datetime(df['SCRAPE_DT'])

import matplotlib.pyplot as plt

plt.figure
plt.plot(df['SCRAPE_DT'], df['ENROLLMENTS'], color='blue', label='Enrollment')
plt.title('Enrollment Over Time')
plt.xlabel('Scrape Date')
plt.ylabel('Enrollment')
plt.legend()
plt.grid(True)
plt.xticks(rotation=45)
plt.show()

print(df.columns.tolist())
