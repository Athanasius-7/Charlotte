from sqlalchemy import create_engine, Column, String, Integer, SmallInteger, Date,DateTime, Time
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.engine import URL
from sqlalchemy import func
import pyodbc
import os
from dotenv import load_dotenv
import datetime
# Generate Base for A-SQL.
Base = declarative_base()


DATABASE_NAME = ["ScrapedColleges", "TestArea"]
index = 1

class Section(Base):

    #This line is a attribute of SQLAlchemy that tells it that this class will not be mapped to a speicifc DB table,
    # instead serves as a base class for the subclass Hart_Sect and Cab_Sect.
    __abstract__ = True

    # Define all Columns for Hartnell & Cabrillo.
    row_id = Column("ROW_ID", Integer, primary_key=True, autoincrement = True)
    term = Column("TERM", String(20))
    section_name = Column("SECTION_NAME", String(100), nullable = False)
    section_req = Column("SECTIONS_REQ", String(2000), nullable = True)
    description = Column("DESCRIPTION", String(1000), nullable = True)
    avail_seats = Column("AVAIL_SEATS", Integer, nullable = False)
    enrolls = Column("ENROLLMENTS", Integer, nullable = False)
    capac = Column("CAPACITY", Integer, nullable = False)
    wait_list = Column("WAITLIST", Integer, nullable = False)
    # Modality 1.
    m1 = Column("Modality1", String(100), nullable = True)
    m1_days = Column("M1_DAYSOFTHEWEEK", String(10), nullable = True)
    m1_startdate = Column("M1_DATESTART", String(30), nullable = True)
    m1_enddate = Column("M1_DATEEND", String(30), nullable = True)
    m1_starttime = Column("M1_CLASSTIMESTART", String(30), nullable = True)
    m1_endtime = Column("M1_CLASSTIMEEND", String(30), nullable = True)
    m1_location = Column("M1_CLASSLOCATIONS", String(400), nullable = True)
    m1_instructor = Column("M1_INSTRUCTOR", String(400), nullable = True)
    # Modality 2.
    m2 = Column("Modality2", String(100), nullable = True)
    m2_days = Column("M2_DAYSOFTHEWEEK", String(10), nullable = True)
    m2_startdate = Column("M2_DATESTART", String(30), nullable = True)
    m2_enddate = Column("M2_DATEEND", String(30), nullable = True)
    m2_starttime = Column("M2_CLASSTIMESTART", String(30), nullable = True)
    m2_endtime = Column("M2_CLASSTIMEEND", String(30), nullable = True)
    m2_location = Column("M2_CLASSLOCATIONS", String(400), nullable = True)
    m2_instructor = Column("M2_INSTRUCTOR", String(400), nullable = True)
    # Modality 3.
    m3 = Column("Modality3", String(100), nullable = True)
    m3_days = Column("M3_DAYSOFTHEWEEK", String(10), nullable = True)
    m3_startdate = Column("M3_DATESTART", String(30), nullable = True)
    m3_enddate = Column("M3_DATEEND", String(30), nullable = True)
    m3_starttime = Column("M3_CLASSTIMESTART", String(30), nullable = True)
    m3_endtime = Column("M3_CLASSTIMEEND", String(30), nullable = True)
    m3_location = Column("M3_CLASSLOCATIONS", String(400), nullable = True)
    m3_instructor = Column("M3_INSTRUCTOR", String(400), nullable = True)
    # Modality 4.
    m4 = Column("Modality4", String(100), nullable = True)
    m4_days = Column("M4_DAYSOFTHEWEEK", String(10), nullable = True)
    m4_startdate = Column("M4_DATESTART", String(30), nullable = True)
    m4_enddate = Column("M4_DATEEND", String(30), nullable = True)
    m4_starttime = Column("M4_CLASSTIMESTART", String(30), nullable = True)
    m4_endtime = Column("M4_CLASSTIMEEND", String(30), nullable = True)
    m4_location = Column("M4_CLASSLOCATIONS", String(400), nullable = True)
    m4_instructor = Column("M4_INSTRUCTOR", String(400), nullable = True)
    # Scrape Date.
    date_of_scrape = Column("SCRAPE_DT", DateTime(timezone=True), default=datetime.datetime.now(), nullable=False)

    # Class Constructor.
    def __init__(self, term, section_name, section_req, description, avail_seats, enrolls, capac, wait_list,
                 m1, m1_days, m1_startdate, m1_enddate, m1_starttime, m1_endtime, m1_location, m1_instructor,
                 m2, m2_days, m2_startdate, m2_enddate, m2_starttime, m2_endtime, m2_location, m2_instructor,
                 m3, m3_days, m3_startdate, m3_enddate, m3_starttime, m3_endtime, m3_location, m3_instructor,
                 m4, m4_days, m4_startdate, m4_enddate, m4_starttime, m4_endtime, m4_location, m4_instructor, date_of_scrape):
        # Section basics.
        self.term = term
        self.section_name = section_name
        self.section_req = section_req
        self.description = description
        self.avail_seats = avail_seats
        self.enrolls = enrolls
        self.capac = capac
        self.wait_list = wait_list
        # Modality 1.
        self.m1 = m1
        self.m1_days = m1_days
        self.m1_startdate = m1_startdate
        self.m1_enddate = m1_enddate
        self.m1_starttime = m1_starttime
        self.m1_endtime = m1_endtime
        self.m1_location = m1_location
        self.m1_instructor = m1_instructor
        # Modality 2.
        self.m2 = m2
        self.m2_days = m2_days
        self.m2_startdate = m2_startdate
        self.m2_enddate = m2_enddate
        self.m2_starttime = m2_starttime
        self.m2_endtime = m2_endtime
        self.m2_location = m2_location
        self.m2_instructor = m2_instructor
        # Modality 3.
        self.m3 = m3
        self.m3_days = m3_days
        self.m3_startdate = m3_startdate
        self.m3_enddate = m3_enddate
        self.m3_starttime = m3_starttime
        self.m3_endtime = m3_endtime
        self.m3_location = m3_location
        self.m3_instructor = m3_instructor
        # Modality 4.
        self.m4 = m4
        self.m4_days = m4_days
        self.m4_startdate = m4_startdate
        self.m4_enddate = m4_enddate
        self.m4_starttime = m4_starttime
        self.m4_endtime = m4_endtime
        self.m4_location = m4_location
        self.m4_instructor = m4_instructor
        # Scrape Date.
        self.date_of_scrape = date_of_scrape


# Section Class for Hartnell.

class Hart_Sect(Section):
    __tablename__= "Hartnell"
    # Define all Columns for Hartnell.


# Section Class for Cabrillo.
class Cab_Sect(Section):
    __tablename__= "Cabrillo"
    # Define all Columns for Cabrillo.

# Retrieve UID and PWD from .env.
load_dotenv(dotenv_path='../../.env')
UID = os.getenv("UID")
PWD = os.getenv("PASS")

#check to see if my .env file is in the same directory as my script
if UID is None or PWD is None:
    raise ValueError("Please set UID and PWD in .env file")

UID = "LOBOSMPC\\" + os.getenv("UID")
DRIVER = "ODBC DRIVER 17 FOR SQL SERVER"
SERVER = "WILBUR"
#Change this to "TestArea" when testing output to a database.
DATABASE = "TestArea"
engine = create_engine('mssql+pyodbc://@' + SERVER + '/' + DATABASE +
                           '?trusted_connection=yes&driver=ODBC+Driver+17+for+SQL+Server')
# Connect to engine to our SQL Server.
Base.metadata.create_all(bind=engine)
# Create session and link it to our engine.
Session = sessionmaker(bind=engine)
session = Session()
