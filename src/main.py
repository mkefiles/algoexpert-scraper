"""
Author: Mike Files
Desc: Scrape AlgoExpert challenges
Requirements:
    - EditThisCookie extension
Note:
    - Use the EditThisCookie extension to save logged-in session to JSON file
    - In the `cookies.json`, 'sameSite' was updated to 'Lax'
    - It is NOT required to switch language on each run (do it once beforehand)
Resources:
    - https://www.w3.org/TR/webdriver1/#cookies
"""

# region [Upfront Modifications (PRIOR TO RUNNING)]

# TODO :: BEFORE RUNNING - Ensure cookies are up to date

# TODO :: BEFORE RUNNING - Ensure name for 'Solutions File' is correct
solutions_language: str = "typescript"
solutions_file_name: str = "solutions-" + solutions_language + ".md"

# TODO :: BEFORE RUNNING - Ensure proper 'mode'
running_in_production: bool = True
questions_file_name: str = "./../question-links.csv"
if not running_in_production:
    questions_file_name: str = "./../question-links-temp.csv"

# endregion

# region [Imports :: For the Project]

import logging
import json
from selenium import webdriver
import time
import pandas as pd
import os
import sys

from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from bs4 import BeautifulSoup, ResultSet, Tag
from selenium.webdriver.remote.webelement import WebElement

# endregion

# region [Custom Logger Configuration]

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
formatter = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(formatter)
logger.addHandler(console_handler)

# endregion

# region [Function Declarations]

def solution_scrape_and_scroll(
        solution_pane: WebElement, scroll_pane: WebElement,
        line_pane: WebElement
) -> dict:
    # DESC :: Retrieve the value of the top and overall height
    scroll_top_value: int = int(
        driver.execute_script("return arguments[0].scrollTop;",
                              scroll_pane))
    scroll_height_value: int = int(
        driver.execute_script("return arguments[0].scrollHeight;",
                              scroll_pane))

    # DESC :: Ensure that 'scroll_pane' starts at top
    driver.execute_script("arguments[0].scrollTop = 0;", scroll_pane)

    line_and_code: dict = {}

    while scroll_top_value <= scroll_height_value:

        line_count_content = driver.execute_script(
            "return arguments[0].innerHTML;", line_pane)
        line_count_soup = BeautifulSoup(line_count_content, "html.parser")
        line_count_items: ResultSet[Tag] = line_count_soup.find_all(
            class_="cm-gutterElement")
        list_of_line_numbers = [int(el.text) for el in line_count_items]
        logger.debug(f"Length of Line Count :: {len(line_count_items)}")

        solutions_content = driver.execute_script(
            "return arguments[0].innerHTML;", solution_pane)
        solutions_soup = BeautifulSoup(solutions_content, "html.parser")
        solutions_items: ResultSet[Tag] = solutions_soup.find_all(
            class_="cm-line")
        list_of_solution_code = [el.text for el in solutions_items]
        logger.debug(f"Length of Solutions :: {len(solutions_items)}")

        if len(list_of_line_numbers) > len(list_of_solution_code):
            list_of_line_numbers.pop(0)

        for (line, code_snippet) in zip(list_of_line_numbers,
                                        list_of_solution_code):
            line_and_code[line] = code_snippet

        scroll_top_value = scroll_top_value + (19 * len(list_of_solution_code))
        driver.execute_script(f"arguments[0].scrollTop = {scroll_top_value}",
                              scroll_pane)
        time.sleep(1)

    return line_and_code

def output_solution_to_file(language: str, file_name: str,
                            output_content: dict, challenge: str) -> None:
    number_of_lines: int = len(output_content)

    # DESC :: Remove the dud entry of '999'
    if number_of_lines < 999 and 999 in output_content:
        del output_content[999]
        number_of_lines = number_of_lines - 1

    if number_of_lines < 99 and 99 in output_content:
        del output_content[99]
        number_of_lines = number_of_lines - 1

    if number_of_lines == 99:
        logger.warning(f"Solution for the {challenge} MAY be inaccurate")

    with open(file_name, "a") as file:
        file.write(f"\n```{language}\n")
        for i in range(1, (number_of_lines + 1)):
            file.write(output_content[i] + "\n")
        file.write("\n```\n")

    return None

# endregion

# region [Ingest AlgoExpert Cookie Data]

logger.debug("Ingesting the session cookies...")
with open("cookies.json", "r", encoding="utf-8") as json_file:
    cookies = json.load(json_file)

# endregion

# region [Initialize Browser and Login]

logger.debug("Initializing browser...")
driver = webdriver.Firefox()
driver.maximize_window()
driver.get("https://www.algoexpert.io/")

logger.debug("Adding cookies to browser to establish session...")
time.sleep(5)
for cookie in cookies:
    driver.add_cookie(cookie)
driver.refresh()
time.sleep(5)

# endregion

# region [Ingest AlgoExpert Data]

logger.debug("Reading AlgoExpert challenge-data into memory...")
question_details = pd.read_csv(
    filepath_or_buffer=questions_file_name, header=0
)

# endregion

# region [Establish and Change Into Working Directory]

logger.debug("Establishing directory for scraped data...")
os.chdir("../")
if "scrapings" not in os.listdir():
    os.mkdir("scrapings")
os.chdir("scrapings")
logger.debug("WORKING DIRECTORY :: " + os.getcwd())

# endregion

# region [Initialize Scraping]

logger.info("Initializing the scraping process...")
for index, row in question_details.iterrows():
    category_title: str = row["Category"]
    challenge_title: str = row["Challenge"]
    challenge_order: str = str(row["Challenge-Order"]).zfill(3)
    challenge_directory: str = challenge_order + "--" + challenge_title
    challenge_link: str = row["Challenge-Link"]
    logger.info(
        "Working on " + challenge_title + "--" + challenge_order + "...")

    logger.debug("Creating necessary directories...")
    if category_title not in os.listdir():
        os.mkdir(category_title)
    os.chdir(category_title)

    if challenge_directory not in os.listdir():
        os.mkdir(challenge_directory)
    os.chdir(challenge_directory)

    logger.debug("Navigating to URL...")
    driver.get(challenge_link)
    time.sleep(5)

    # TODO :: Comment / uncomment if completing full scraping
    # region [Removed for Subsequent Code-Language Scraping(s)]

    # print("Retrieving contents from the Prompt pane...")
    # prompt_pane_xpath: str = "/html/body/div[2]/div[1]/div[3]/div[2]/div/div[1]/div/div[1]/div/div[2]/div[2]/div"
    # prompt_pane = driver.find_element(By.XPATH, prompt_pane_xpath)
    # prompt_pane_html = prompt_pane.get_attribute("innerHTML")
    # prompt_soup = BeautifulSoup(prompt_pane_html, "html.parser")
    # prompt_text = prompt_soup.get_text(separator=" ", strip=True)
    # with open("prompt.md", "w") as file:
    #     file.write(prompt_text)
    #
    # print("Retrieving contents from the Tests pane...")
    # test_pane_xpath: str = "/html/body/div[2]/div[1]/div[3]/div[2]/div/div[1]/div/div[3]/div/div[2]/div[3]/div"
    # test_pane = driver.find_element(By.XPATH, test_pane_xpath)
    # test_pane_html = test_pane.get_attribute("innerHTML")
    # test_soup = BeautifulSoup(test_pane_html, "html.parser")
    # test_text = test_soup.get_text(separator=" ", strip=True)
    # with open("test_scenarios.md", "w") as file:
    #     file.write(test_text)

    # endregion

    logger.debug("Clicking on Solutions pane...")
    try:
        solutions_btn_xpath: str = "/html/body/div[2]/div[1]/div[3]/div[2]/div/div[1]/div/div[1]/div/div[1]/button[3]"
        element = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.XPATH, solutions_btn_xpath))
        )
        element.click()
    except:
        logger.error("ERROR :: Unable to locate / click the Solutions button.")
        driver.quit()
        sys.exit()

    logger.debug("Locating number of Solutions buttons...")
    solution_buttons_xpath = "/html/body/div[2]/div[1]/div[3]/div[2]/div/div[1]/div/div[1]/div/div[2]/div[3]/div/div[2]/button"
    solution_buttons = driver.find_elements(By.XPATH, solution_buttons_xpath)
    number_of_solutions = len(solution_buttons)

    logger.debug("Scraping each of the provided solutions...")
    current_solution_index = 1
    for solution_button in solution_buttons:
        specific_button_xpath = (
                solution_buttons_xpath + "[" + str(
            current_solution_index) + "]"
        )
        solutions_pane_xpath = "/html/body/div[2]/div[1]/div[3]/div[2]/div/div[1]/div/div[1]/div/div[2]/div[3]/div/div[2]/div/div/div[2]/div[2]"
        back_button_xpath = "/html/body/div[2]/div[1]/div[3]/div[2]/div/div[1]/div/div[1]/div/div[2]/div[3]/div/div[1]/div/button[1]"
        scrollable_region_xpath = "/html/body/div[2]/div[1]/div[3]/div[2]/div/div[1]/div/div[1]/div/div[2]/div[3]/div/div[2]/div/div/div[2]"
        gutter_line_count_xpath = "/html/body/div[2]/div[1]/div[3]/div[2]/div/div[1]/div/div[1]/div/div[2]/div[3]/div/div[2]/div/div/div[2]/div[1]/div[1]"

        logger.debug("Retrieving solution(s) data...")
        if current_solution_index == number_of_solutions:
            try:
                element = WebDriverWait(driver, 10).until(
                    EC.visibility_of_element_located(
                        (By.XPATH, specific_button_xpath)
                    )
                )
                element.click()
            except:
                logger.error(
                    "ERROR :: Unable to locate / click the Solutions "
                    + str(current_solution_index) + " button"
                )
                driver.quit()
                sys.exit()
            time.sleep(3)

            solutions_pane: WebElement = driver.find_element(By.XPATH,
                                                             solutions_pane_xpath)
            scrollable_region: WebElement = driver.find_element(By.XPATH,
                                                                scrollable_region_xpath)
            line_count_gutter_pane: WebElement = driver.find_element(By.XPATH,
                                                                     gutter_line_count_xpath)

            solution_dict = solution_scrape_and_scroll(solutions_pane,
                                                       scrollable_region,
                                                       line_count_gutter_pane)

            logger.debug(solution_dict)

            output_solution_to_file(solutions_language, solutions_file_name,
                                    solution_dict, challenge_title)
        else:
            try:
                element = WebDriverWait(driver, 10).until(
                    EC.visibility_of_element_located(
                        (By.XPATH, specific_button_xpath)
                    )
                )
                element.click()
            except:
                logger.error(
                    "ERROR :: Unable to locate / click the Solutions "
                    + str(current_solution_index) + " button"
                )
                driver.quit()
                sys.exit()
            time.sleep(3)

            solutions_pane = driver.find_element(By.XPATH,
                                                 solutions_pane_xpath)
            scrollable_region = driver.find_element(By.XPATH,
                                                    scrollable_region_xpath)
            line_count_gutter_pane = driver.find_element(By.XPATH,
                                                         gutter_line_count_xpath)

            solution_dict = solution_scrape_and_scroll(solutions_pane,
                                                       scrollable_region,
                                                       line_count_gutter_pane)

            logger.debug(solution_dict)

            output_solution_to_file(solutions_language, solutions_file_name,
                                    solution_dict, challenge_title)

            try:
                element = WebDriverWait(driver, 10).until(
                    EC.visibility_of_element_located(
                        (By.XPATH, back_button_xpath))
                )
                element.click()
            except:
                logger.error("ERROR :: Unable to locate / click back-button")
                driver.quit()
                sys.exit()

        current_solution_index += 1

    os.chdir("../../")
    time.sleep(10)

# endregion

driver.quit()
sys.exit()
