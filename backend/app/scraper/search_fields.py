
import logging
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select

class SearchFields:
    def __init__(self, driver):
        self.driver = driver
        self.logger = logging.getLogger(__name__)

    def fill_case_type(self, case_type: str) -> bool:
        try:
            element = WebDriverWait(self.driver, 10).until(
                lambda d: d.find_element(By.NAME, "case_type")
            )
            Select(element).select_by_value(case_type)
            self.logger.info("Case type selected: %s", case_type)
            return True
        except Exception as e:
            self.logger.error("Could not select case type: %s", e)
            return False

    def fill_case_number(self, case_number: str) -> bool:
        try:
            elements = (
                self.driver.find_elements(By.NAME, "case_number")
                or self.driver.find_elements(By.ID, "case_number")
            )

            if not elements:
                self.logger.error("Case number input not found")
                return False

            elements[0].clear()
            elements[0].send_keys(case_number)

            self.logger.info("Case number entered")
            return True
        except Exception as e:
            self.logger.error("Could not enter case number: %s", e)
            return False

    def fill_case_year(self, case_year: str) -> bool:
        try:
            elements = (
                self.driver.find_elements(By.NAME, "case_year")
                or self.driver.find_elements(By.NAME, "year")
                or self.driver.find_elements(By.ID, "case_year")
                or self.driver.find_elements(By.ID, "year")
            )

            if not elements:
                self.logger.error("Case year dropdown not found")
                return False

            Select(elements[0]).select_by_value(case_year)

            self.logger.info("Case year selected: %s", case_year)
            return True
        except Exception as e:
            self.logger.error("Could not select case year: %s", e)
            return False

    def fill_search_fields(
        self,
        case_type: str,
        case_number: str,
        case_year: str
    ) -> bool:
        results = [
            self.fill_case_type(case_type),
            self.fill_case_number(case_number),
            self.fill_case_year(case_year)
        ]

        return all(results)
