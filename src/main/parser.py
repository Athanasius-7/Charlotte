from models import Hart_Sect, Cab_Sect, session
import datetime 
def parser(json_dict, section_class, requisites_data):
    # Format for Section Dates.
    format = "%Y/%m/%d"
    # Number of sections for course.
    sections = len(json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"])
    section_objects = []
    for i in range(sections):
        # Section Term.
        sect_term = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Term"]["Description"]
        # Section requisites.
        sect_Id_key = json_dict["SectionsRetrieved"]["Course"].get("Id")
        
        sect_requisites = requisites_data.get(sect_Id_key, None)

        if sect_requisites is not None and not isinstance(sect_requisites, str):
            sect_requisites = str(sect_requisites)

        # Section name.
        sect_name = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["SectionNameDisplay"]
        # Section description.
        sect_desc = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["SectionTitleDisplay"]
        # Number of available seats.
        sect_avlb = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["Available"]
        # Number of section capacity.
        sect_cap = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["Capacity"]
        # Number of enrolled.
        sect_enrl = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["Enrolled"]
        # Number of waitlisted.
        sect_wait = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["Waitlisted"]

        # Class Modality 1 and its details. None by default in order to maintain program.
        sect_m1 = None
        try:
            sect_m1 = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["FormattedMeetingTimes"][0]["InstructionalMethodDisplay"]
        except:
            pass
        m1_days = None
        m1_starttime = None
        m1_endtime = None
        m1_startdate = None
        m1_enddate = None
        m1_location = None
        m1_instructor = None
        if sect_m1 is not None:
            try:
                m1_days = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["FormattedMeetingTimes"][0]["DaysOfWeekDisplay"]
            except:
                pass
            try:
                m1_starttime = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["FormattedMeetingTimes"][0]["StartTimeDisplay"]
                print(m1_starttime)
            except:
                pass
            try:
                m1_endtime = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["FormattedMeetingTimes"][0]["EndTimeDisplay"]
            except:
                pass
            try:
                m1_startdate = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["StartDateDisplay"]
            except:
                pass
            try:
                m1_enddate = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["EndDateDisplay"]
            except:
                pass
            try:
                m1_location = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["LocationDisplay"]
            except:
                pass
            try:
                m1_instructor = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["InstructorDetails"][0]["FacultyName"]
            except:
                pass

        # Class Modality 2 and its details. None by default in order to maintain program.
        sect_m2 = None
        try:
            sect_m2 = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["FormattedMeetingTimes"][1]["InstructionalMethodDisplay"]
        except:
            pass
        m2_days = None
        m2_starttime = None
        m2_endtime = None
        m2_startdate = None
        m2_enddate = None
        m2_location = None
        m2_instructor = None
        if sect_m2 is not None:
            try:
                m2_days = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["FormattedMeetingTimes"][1]["DaysOfWeekDisplay"]
            except:
                pass
            try:
                m2_starttime = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["FormattedMeetingTimes"][1]["StartTimeDisplay"]
            except:
                pass
            try:
                m2_endtime = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["FormattedMeetingTimes"][1]["EndTimeDisplay"]
            except:
                pass
            try:
                m2_startdate = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["StartDateDisplay"]
            except:
                pass
            try:
                m2_enddate = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["EndDateDisplay"]
            except:
                pass
            try:
                m2_location = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["LocationDisplay"]
            except:
                pass
            try:
                m2_instructor = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["InstructorDetails"][0]["FacultyName"]
            except:
                pass

        # Modality 3 and its details. None by default in order to maintain program.
        sect_m3 = None
        try:
            sect_m3 = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["FormattedMeetingTimes"][2]["InstructionalMethodDisplay"]
        except:
            pass
        m3_days = None
        m3_starttime = None
        m3_endtime = None
        m3_startdate = None
        m3_enddate = None
        m3_location = None
        m3_instructor = None
        if sect_m3 is not None:
            try:
                m3_days = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["FormattedMeetingTimes"][2]["DaysOfWeekDisplay"]
            except:
                pass
            try:
                m3_starttime = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["FormattedMeetingTimes"][2]["StartTimeDisplay"]
            except:
                pass
            try:
                m3_endtime = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["FormattedMeetingTimes"][2]["EndTimeDisplay"]
            except:
                pass
            try:
                m3_startdate = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["StartDateDisplay"]
            except:
                pass
            try:
                m3_enddate = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["EndDateDisplay"]
            except:
                pass
            try:
                m3_location = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["LocationDisplay"]
            except:
                pass
            try:
                m3_instructor = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["InstructorDetails"][0]["FacultyName"]
            except:
                pass

        # Modality 4 and its details. None by default in order to maintain program.
        sect_m4 = None
        try:
            sect_m4 = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["FormattedMeetingTimes"][3]["InstructionalMethodDisplay"]
        except:
            pass
        m4_days = None
        m4_starttime = None
        m4_endtime = None
        m4_startdate = None
        m4_enddate = None
        m4_location = None
        m4_instructor = None
        if sect_m4 is not None:
            try:
                m4_days = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["FormattedMeetingTimes"][3]["DaysOfWeekDisplay"]
            except:
                pass
            try:
                m4_starttime = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["FormattedMeetingTimes"][3]["StartTimeDisplay"]
            except:
                pass
            try:
                m4_endtime = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["FormattedMeetingTimes"][3]["EndTimeDisplay"]
            except:
                pass
            try:
                m4_startdate = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["StartDateDisplay"]
            except:
                pass
            try:
                m4_enddate = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["EndDateDisplay"]
            except:
                pass
            try:
                m4_location = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["Section"]["LocationDisplay"]
            except:
                pass
            try:
                m4_instructor = json_dict["SectionsRetrieved"]["TermsAndSections"][0]["Sections"][i]["InstructorDetails"][0]["FacultyName"]
            except:
                pass

        # Create Hart_Sect object and add to session
        sect_obj = section_class(
            sect_term, sect_name, sect_requisites, sect_desc, sect_avlb, sect_enrl, sect_cap, sect_wait,
            sect_m1, m1_days, m1_startdate, m1_enddate, m1_starttime, m1_endtime, m1_location, m1_instructor,
            sect_m2, m2_days, m2_startdate, m2_enddate, m2_starttime, m2_endtime, m2_location, m2_instructor,
            sect_m3, m3_days, m3_startdate, m3_enddate, m3_starttime, m3_endtime, m3_location, m3_instructor,
            sect_m4, m4_days, m4_startdate, m4_enddate, m4_starttime, m4_endtime, m4_location, m4_instructor,
            datetime.datetime.now())
        section_objects.append(sect_obj)
        print(sect_obj)
        session.add(sect_obj)
    return section_objects
