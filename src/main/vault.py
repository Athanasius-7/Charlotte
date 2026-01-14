import sqlite3
# Initalize connection.
conn = sqlite3.connect("chronos.db")
crsr = conn.cursor()
"""
Don't execute the following code as the database already contains cabrillo clean data, 
however you can also you it for hartnell later.
"""
# crsr.execute("""CREATE TABLE cabtest (TERM, SECTION_NAME, DESCRIPTION,
#              AVAIL_SEATS, ENROLLMENTS,CAPACITY,WAITLIST,MODALITY1,
#              M1_DAYSOFTHEWEEK,M1_DATESTART,M1_DATEEND,M1_CLASSTIMESTART,
#              M1_CLASSTIMEEND,M1_CLASSLOCATIONS,M1_INSTRUCTOR,SCRAPE_DT);""")
# crsr.execute("Select * from cabrillo")
# Print top row, matches top row in csv.
# crsr.execute("PRAGMA table_info(chat_history)")
# """
# [(0, 'id', 'INTEGER', 0, None, 1), (1, 'timestamp', 'TEXT', 0, None, 0), (2, 'user_input', 'TEXT', 0, None, 0), (3, 'response', 'TEXT', 0, None, 0), (4, 'feedback', 'INTEGER', 0, None, 0), (5, 'session_id', 'TEXT', 0, None, 0)]
# """
crsr.execute("select * from cabtest where SECTION_NAME like '%MATH%'")
print(len(crsr.fetchall()))

conn.close()
