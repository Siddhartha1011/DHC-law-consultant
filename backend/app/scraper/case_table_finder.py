import logging
from bs4 import BeautifulSoup

from app.scraper.case_listing_parser import CaseRowParser


class CaseTableFinder:

    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.row_parser = CaseRowParser()

    def find_and_parse_table(self, html: str) -> list:
        try:
            soup = BeautifulSoup(html, "html.parser")

            table = (
                soup.find("table", id="caseTable")
                or soup.find("table", class_="table")
            )

            if not table:
                self.logger.warning("Case results table not found")
                return []

            tbody = table.find("tbody")

            if not tbody:
                self.logger.warning("Table body not found")
                return []

            cases = []

            for row in tbody.find_all("tr"):
                cells = row.find_all("td")

                if len(cells) < 4:
                    continue

                try:
                    case_info = self.row_parser.parse_table_row(cells)

                    if case_info:
                        cases.append(case_info)

                except Exception as e:
                    self.logger.error("Error parsing table row: %s", e)

            self.logger.info("Successfully parsed %d cases", len(cases))
            return cases

        except Exception as e:
            self.logger.exception("Error finding case results table: %s", e)
            return []