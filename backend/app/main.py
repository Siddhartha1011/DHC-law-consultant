import logging

from app.scraper.browser import Browser
from app.scraper.dhc_crawler import DelhiHighCourtScraper

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

def choose(prompt, items):
    """Show a numbered list and return the index of the user's choice."""
    for index, label in enumerate(items, start=1):
        print(f"{index}. {label}")

    while True:
        try:
            choice = int(input(f"\n{prompt}: "))

            if 1 <= choice <= len(items):
                return choice - 1

            print("Invalid selection. Try again.")

        except ValueError:
            print("Please enter a number.")

def main():
    browser = Browser(headless=False)

    try:
        scraper = DelhiHighCourtScraper(browser.driver)

        if not scraper.open_search_page():
            print("Could not load Delhi High Court search page.")
            return

        # Get available case types and years
        case_types, years = scraper.get_case_types_and_years()

        if not case_types or not years:
            print("Could not retrieve case types or years.")
            return

        # User selects case type
        print("\n========== SELECT CASE TYPE ==========")

        case_type_list = list(case_types.items())
        index = choose("Choose case type", [name for _, name in case_type_list])
        case_type = case_type_list[index][0]

        # User enters case number
        print("\n========== ENTER CASE NUMBER ==========")

        while True:
            case_number = input("Case number: ").strip()

            if case_number:
                break

            print("Case number cannot be empty.")

        # User selects year
        print("\n========== SELECT CASE YEAR ==========")

        case_year = years[choose("Choose year", years)]

        # Submit search (CAPTCHA is read from the page and entered automatically)
        print("\n========== SUBMITTING SEARCH ==========")

        success = scraper.submit_search(
            case_type=case_type,
            case_number=case_number,
            case_year=case_year
        )

        if success:
            print("\nSearch submitted. Check the browser for results.")
            print("Current URL:", scraper.get_current_url())
        else:
            print("\nSearch failed or no recognizable results appeared.")

    finally:
        browser.close()


if __name__ == "__main__":
    main()