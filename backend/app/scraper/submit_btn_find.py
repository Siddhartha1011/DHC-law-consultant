import logging

from selenium.webdriver.common.by import By

class SubmitButtonFinder:

    def __init__(self,driver):
        self.driver=driver
        self.logger=logging.getLogger(__name__)

    def find_submit_button(self):
        try:
            submit_button=self.driver.find_element(
                By.ID,
                "search"
            )

            if (
                submit_button.is_displayed()
                and submit_button.is_enabled()
            ):
                
                self.logger.info(
                    "Submit button found - SUCCESS"
                )

                return submit_button
            
            self.logger.warning(
                "Submit button found but is not displayed or enabled"
            )

            return None
        
        except Exception as e:

            self.logger.error(
                f"Submit button not found: {e}"
            )

            return None