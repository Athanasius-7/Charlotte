import pandas as pd
import sqlite3
from pandasql import sqldf
df = pd.read_csv("harttest.csv")
query = '''
WITH a AS (
    SELECT
        ENROLLMENTS,
        TERM,
        SCRAPE_DT,
        ROW_NUMBER() OVER (PARTITION BY SECTION_NAME, STRFTIME('%Y-%m', SCRAPE_DT) ORDER BY SCRAPE_DT ASC) AS rn,
        *
    FROM df
    where CAPACITY < 200
    AND M1_CLASSLOCATIONS <> 'Online Course' AND M1_CLASSTIMESTART IS NOT NULL
    AND M1_CLASSTIMEEND IS NOT NULL AND M1_DAYSOFTHEWEEK IS NOT NULL
    AND MODALITY1 LIKE "Lecture - in Person" 
)
SELECT *
FROM a
WHERE rn = 1
ORDER BY ENROLLMENTS DESC;
'''
df = sqldf(query)
df['SCRAPE_DT'] = pd.to_datetime(df["SCRAPE_DT"])
df['year'] = df['SCRAPE_DT'].dt.year
df['month'] = df['SCRAPE_DT'].dt.month
first_occurrences_by_month = df.drop_duplicates(subset=['SECTION_NAME', 'year', 'month'], keep='first')
df.dropna(how='any')
columns = ['rn','ROW_ID', 'SECTIONS_REQ','MODALITY']
df.drop(columns=['rn','ROW_ID', 'SECTIONS_REQ', 'MODALITY2','M2_DAYSOFTHEWEEK','M2_DATESTART','M2_DATEEND','M2_CLASSTIMESTART','M2_CLASSTIMEEND','M2_CLASSLOCATIONS','M2_INSTRUCTOR','MODALITY3','M3_DAYSOFTHEWEEK','M3_DATESTART','M3_DATEEND','M3_CLASSTIMESTART','M3_CLASSTIMEEND','M3_CLASSLOCATIONS','M3_INSTRUCTOR','MODALITY4','M4_DAYSOFTHEWEEK','M4_DATESTART','M4_DATEEND','M4_CLASSTIMESTART','M4_CLASSTIMEEND','M4_CLASSLOCATIONS','M4_INSTRUCTOR'
], axis=1, inplace=True)
conn = sqlite3.connect("chronos.db")
df.to_sql('harttest', conn, if_exists="replace")

