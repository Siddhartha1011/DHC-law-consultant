import logging
import time

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

from app.scraper.submit_btn_find import SubmitButtonFinder


class SearchSubmitter:

    def __init__(self, driver):
        self.driver = driver
        self.logger = logging.getLogger(__name__)
        self.submit_button = SubmitButtonFinder(driver)

    def submit(self) -> bool:
        try:
            old_url = self.driver.current_url

            button = self.submit_button.find_submit_button()

            if not button:
                self.logger.error("Search button unavailable")
                return False

            button.click()

            self.logger.info("Search button clicked successfully")

            time.sleep(3)

            try:
                WebDriverWait(self.driver, 30).until(
                    EC.any_of(
                        EC.presence_of_element_located(
                            (By.TAG_NAME, "table")
                        ),
                        EC.presence_of_element_located(
                            (By.CLASS_NAME, "result")
                        ),
                        EC.presence_of_element_located(
                            (By.XPATH, "//div[contains(@class, 'case-detail')]")
                        ),
                        EC.url_changes(old_url)
                    )
                )

                self.logger.info("Possible search results detected")
                return True

            except TimeoutException:
                self.logger.warning("No recognizable results appeared")
                return False

        except Exception as e:
            self.logger.exception("Search submission failed: %s", e)
            return False
