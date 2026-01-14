# Import necessary modules.
from seleniumwire import webdriver
from selenium.webdriver.support.ui import Select
from seleniumwire.utils import decode as decode_sw
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options
import time
import json
import concurrent.futures
from models import session, Cab_Sect, Hart_Sect
from parser import parser  # Import the parser function
from Artwork import charlotteXCabArt, charlotteXHarnellArt
# Import the prerequisite handler function
from coursePrereq import prerecHandler, requisites_data
import logging
from itertools import repeat

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Proxy function for multi-threaded response collection.
def clicker(selection):
    selection.click()
    return


def factory(request, Base_Sect):
    # Filter request by response type.
    if 'Sections' in request.url and request.headers['Content-Type'] == 'application/json, charset=utf-8':
        try:
            # Decode response and then load it as a JSON dictionary.
            data = decode_sw(request.response.body, request.response.headers.get(
                'Content-Encoding', 'identity'))
            response = json.loads(data.decode('utf-8'))
            # Create a new sections list, passing in our previous parameters to the function.
            new_sections = parser(response, Base_Sect, requisites_data)
            # Print sections to ensure network-quality and then add said sections to our SQL database.
            for section in new_sections:
                print(section)
                session.add(section)
        except Exception as e:
            logger.error(f"Error processing request: {e}")
    return
# Print Art according to corresponding section.


def base(Base_Sect):
    logger.info("Starting main function.")

    if (Base_Sect == Hart_Sect):
        # Display Hartnell Art.
        charlotteXHarnellArt()
    elif (Base_Sect == Cab_Sect):
        # Display Cabrillo Art.
        charlotteXCabArt()

    # Driver Options.
    options = Options()
    options.add_argument("--headless")

    # Setup Driver and URL.
    driver = webdriver.Firefox(options=options)

    # Filter by college.
    if (Base_Sect == Hart_Sect):
        driver.get('https://stuserv.hartnell.edu/Student/Courses/')
    elif (Base_Sect == Cab_Sect):
        driver.get('https://success.cabrillo.edu/Student/Courses')
    # Filter Cabrillo by Catalog.

    # For Cabrillo, filter by Catalog.
    if (Base_Sect == Cab_Sect):
        filter = driver.find_element(
            'id', 'course-catalog-result-view-type-course-label')
        filter.click()

    # Select by Newest terms .
    filter = driver.find_element('id', 'submit-search-form')

    filter.click()
    # Wait for Elements to Load.
    time.sleep(3)
    # Find the max pages for our current scrape.
    max_pages = int(driver.find_element(
        'id', 'course-results-total-pages').text)

    # Make requests for all sections.
    for i in range(max_pages):
        selection = driver.find_elements(
            By.CLASS_NAME, 'esg-collapsible-group__title')
        next_page = driver.find_element('id', 'course-results-next-page')
        with concurrent.futures.ThreadPoolExecutor() as executor:
            executor.map(clicker, selection)
        time.sleep(3)  # Wait for the page to load after clicking.

        # Click the "Next Page" button to proceed.
        next_page.click()
        time.sleep(3)

    # Parse responses.
    for request in driver.requests:

        if "PostSearchCriteria" in request.url:
            logger.info(
                f"Found PostSearchCriteria in request URL: {request.url}")
            prerecHandler(request)

            logger.info("Processing request for JSON response.")

    # Multi-threaded function execution.
    with concurrent.futures.ThreadPoolExecutor() as executor:
        executor.map(factory, driver.requests, repeat(Base_Sect))

    # Ensure program stabitlity.
    try:
        session.commit()
        print("Commit Successful.")
    except Exception as e:
        logger.error(f"Error committing session: {e}")
    # Exit Driver.
    time.sleep(3)
    driver.quit()
