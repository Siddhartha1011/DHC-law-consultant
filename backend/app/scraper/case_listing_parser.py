import logging
from typing import Dict, List, Optional

from app.config import Config
from app.scraper.case_document_link_extractor import CaseDocumentExtractor

class CaseRowParser:

    def __init__(self):
        self.logger = logging.getLogger(__name__)

        self.document_extractor = CaseDocumentExtractor(
            Config.BASE_URL
        )

    def parse_table_row(self, cells) -> Optional[Dict]:
        """Parse a single table row from the case results table."""

        try:
            case_info = {
                'case_number': '',
                'parties': {
                    'petitioner': '',
                    'respondent': ''
                },
                'next_hearing_date': '',
                'last_hearing_date': '',
                'case_status': '',
                'court_number': '',
                'orders_judgments': []
            }

            # Column 1: Case Number and Status
            if len(cells) > 1:

                case_cell = cells[1]
                case_text = case_cell.get_text(strip=True)

                lines = case_text.split('\n')

                if lines:
                    first_line = lines[0].strip()
                    case_number = first_line.replace(' - ', '/').strip()
                    case_info['case_number'] = case_number

                status_element = (
                    case_cell.find('font', {'color': 'red'})
                    or case_cell.find(
                        string=lambda text: text and '[' in text and ']' in text
                    )
                )

                if status_element:

                    if hasattr(status_element, 'get_text'):
                        status = status_element.get_text(strip=True)
                    else:
                        status = str(status_element).strip()

                    case_info['case_status'] = (
                        status.replace('[', '').replace(']', '').strip()
                    )

            # Column 2: Parties
            if len(cells) > 2:

                parties_cell = cells[2]

                parties_text = parties_cell.get_text(
                    separator='\n',
                    strip=True
                )

                vs_patterns = [
                    'VS.', 'Vs.', 'vs.',
                    'V/S', 'v/s',
                    'VS', 'Vs', 'vs'
                ]

                parties_split = None

                for pattern in vs_patterns:
                    if pattern in parties_text:
                        parties_split = parties_text.split(pattern, 1)
                        break

                if parties_split and len(parties_split) == 2:

                    case_info['parties']['petitioner'] = (
                        parties_split[0].strip()
                    )

                    case_info['parties']['respondent'] = (
                        parties_split[1].strip()
                    )

                else:
                    lines = parties_text.split('\n')

                    if len(lines) >= 2:

                        case_info['parties']['petitioner'] = (
                            lines[0].strip()
                        )

                        for line in lines[1:]:
                            if line.strip():
                                case_info['parties']['respondent'] = (
                                    line.strip()
                                )
                                break

            # Column 3: Dates and Court Information
            if len(cells) > 3:

                date_cell = cells[3]

                date_text = date_cell.get_text(
                    separator='\n',
                    strip=True
                )

                lines = date_text.split('\n')

                for line in lines:

                    line = line.strip()

                    if line.startswith('NEXT DATE:'):

                        next_date = line.replace(
                            'NEXT DATE:', ''
                        ).strip()

                        if next_date and next_date != 'NA':
                            case_info['next_hearing_date'] = next_date

                    elif line.startswith('Last Date:') or line.startswith('LAST DATE:'):

                        last_date = (
                            line.replace('Last Date:', '')
                            .replace('LAST DATE:', '')
                            .strip()
                        )

                        case_info['last_hearing_date'] = last_date

                    elif line.startswith('COURT NO:') or line.startswith('Court No:'):

                        court_no = (
                            line.replace('COURT NO:', '')
                            .replace('Court No:', '')
                            .strip()
                        )

                        case_info['court_number'] = court_no

            # Extract document links using separate class
            case_info['orders_judgments'] = (
                self.document_extractor.extract_row_document_links(cells)
            )

            return case_info

        except Exception as e:
            self.logger.error(
                "Error parsing table row: %s", e
            )
            return None