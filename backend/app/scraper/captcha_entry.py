import logging

from app.scraper.captcha_find import CaptchaFinder


class CaptchaEntry:
    def __init__(self, driver):
        self.driver = driver
        self.logger = logging.getLogger(__name__)
        self.captcha_finder = CaptchaFinder(driver)

    def enter_captcha(self, captcha_text: str) -> bool:
        try:
            if not captcha_text or not captcha_text.strip():
                self.logger.warning("CAPTCHA text was not provided")
                return False

            captcha_input = self.captcha_finder.find_captcha_input()

            if not captcha_input:
                return False

            captcha_input.clear()
            captcha_input.send_keys(captcha_text.strip())

            if captcha_input.get_attribute("value") != captcha_text.strip():
                self.logger.warning("CAPTCHA value mismatch")
                return False

            self.logger.info("CAPTCHA entered successfully")
            return True

        except Exception as e:
            self.logger.error("Could not enter CAPTCHA: %s", e)
            return False
