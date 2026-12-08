import logging
import time

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

from app.config import Config
from app.scraper.case_options import CaseOptions
from app.scraper.captcha_find import CaptchaFinder
from app.scraper.captcha_code import CaptchaCode
from app.scraper.search_fields import SearchFields
from app.scraper.captcha_entry import CaptchaEntry
from app.scraper.search_submitter import SearchSubmitter
from app.scraper.case_table_finder import CaseTableFinder


class DelhiHighCourtScraper:
    BASE_URL = Config.BASE_URL
    SEARCH_PATH = Config.SEARCH_PATH

    def __init__(self, driver):
        self.driver = driver
        self.logger = logging.getLogger(__name__)

        self.last_request_time = 0

        self.case_options = CaseOptions(driver)
        self.captcha_finder = CaptchaFinder(driver)
        self.captcha_code = CaptchaCode(driver)
        self.search_fields = SearchFields(driver)
        self.captcha_entry = CaptchaEntry(driver)
        self.search_submitter = SearchSubmitter(driver)
        self.case_table_finder = CaseTableFinder()

    def respect_rate_limit(self):
        elapsed = time.time() - self.last_request_time

        if elapsed < Config.RATE_LIMIT_SECONDS:
            sleep_time = Config.RATE_LIMIT_SECONDS - elapsed

            self.logger.info(
                f"Rate limiting: sleeping {sleep_time:.2f} seconds"
            )

            time.sleep(sleep_time)

        self.last_request_time = time.time()

    def open_search_page(self):

        self.respect_rate_limit()

        full_url = f"{self.BASE_URL}{self.SEARCH_PATH}"

        self.logger.info(
            f"Opening search page:{full_url}"
        )

        self.driver.get(full_url)

        try:

            WebDriverWait(
                self.driver,
                Config.FORM_WAIT_TIMEOUT
            ).until(
                EC.presence_of_element_located(
                    (By.ID, "case_type")
                )
            )

            self.logger.info(
                "Delhi High Court search form loaded - SUCCESS"
            )

            return True

        except TimeoutException:
            self.logger.warning(
                "Delhi High Court search form loaded - FAILED [within time limit]"
            )

            return False

    def get_case_types_and_years(self):
        return self.case_options.get_case_types_and_years()

    def find_captcha_input(self):
        return self.captcha_finder.find_captcha_input()

    def find_captcha_text(self):
        return self.captcha_code.find_captcha_text()

    def enter_captcha(self, captcha_text: str) -> bool:
        return self.captcha_entry.enter_captcha(captcha_text)

    def fill_search_fields(
        self,
        case_type: str,
        case_number: str,
        case_year: str
    ) -> bool:

        return self.search_fields.fill_search_fields(
            case_type=case_type,
            case_number=case_number,
            case_year=case_year
        )

    def submit_search(
        self,
        case_type: str,
        case_number: str,
        case_year: str,
        captcha_text: str | None = None
    ) -> bool:

        try:
            self.logger.info("Starting Delhi High Court case search")

            # Step 1: Fill case type, number and year
            fields_filled = self.fill_search_fields(
                case_type=case_type,
                case_number=case_number,
                case_year=case_year
            )

            if not fields_filled:
                self.logger.error(
                    "Failed to fill one or more case search fields"
                )
                return False

            # Step 2: Enter CAPTCHA
            captcha_text = self.find_captcha_text()

            if not captcha_text:
                self.logger.error("Could not read CAPTCHA from page")
                return False

            self.logger.info("CAPTCHA read from page: %s", captcha_text)

            if not self.enter_captcha(captcha_text):
                self.logger.error("CAPTCHA entry failed")
                return False

            # Step 3: Submit search and wait for results
            submitted = self.search_submitter.submit()

            if not submitted:
                self.logger.error("Case search submission failed")
                return False

            self.logger.info("Case search completed")

            return True

        except Exception as e:
            self.logger.exception(
                "Unexpected error during case search: %s", e
            )
            return False

    def find_case_table(self):
        html = self.get_page_source()
        return self.case_table_finder.find_and_parse_table(html)

    def get_current_url(self):
        return self.driver.current_url

    def get_page_title(self):
        return self.driver.title

    def get_page_source(self):
        return self.driver.page_source