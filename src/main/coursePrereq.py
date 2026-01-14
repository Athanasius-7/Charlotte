import json
from  seleniumwire.utils import decode as decode_sw
import logging

logger = logging.getLogger(__name__)

requisites_data = {}

def prerecHandler(request):
    print("Inside prerecHandler")
    print(request.url)

    if "PostSearchCriteria" in request.url:
        try:
            # Decode the response body
            data = decode_sw(request.response.body, request.response.headers.get('Content-Encoding', 'identity'))
            response = json.loads(data.decode('utf-8'))

            # Get the CourseFullModels list
            course_full_models = response.get("CourseFullModels", [])
            print(f"Number of courses: {len(course_full_models)}")

            # Iterate over the courses
            for i in range(len(course_full_models)):
                print(f"index {i}")

                # Safely access the course data
                course = course_full_models[i]

                cousre_id = 0

                course_id = course.get("Id")
                course_requisites = course.get("CourseRequisites", [])

                # Check if requisites exist
                if not course_requisites:
                    print(f"No requisites found for Course ID: {course_id}")
                    requisites_data[course_id] = None
                    continue

                # Extract the first requisite's DisplayText
                requisities = course_requisites[0].get("DisplayText", "No Requisite")

                print(f"Course ID: {course_id}")
                print(f"Requisites: {requisities}")

                # Store the data
                requisites_data[course_id] = {
                    "Requisites": requisities
                }

        except KeyError as e:
            logger.error(f"Missing key in response: {e}")
        except IndexError as e:
            logger.error(f"Index error while processing courses: {e}")
        except Exception as e:
            logger.error(f"Unexpected error processing request: {e}")