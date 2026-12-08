import logging
from datetime import datetime

class CaseDocumentExtractor:

    def __init__(self, base_url):
        self.BASE_URL = base_url
        self.logger = logging.getLogger(__name__)

    def extract_row_document_links(self, cells):
        """Extract document links from a case result table row."""

        documents = []
        seen_urls = set()

        try:
            for cell in cells:
                for anchor in cell.find_all('a', href=True):

                    href = anchor['href'].strip()
                    text = anchor.get_text(strip=True)

                    if not href or href == '#' or not text:
                        continue

                    if href.startswith('http'):
                        url = href
                    else:
                        url = f"{self.BASE_URL}/{href.lstrip('/')}"

                    if url in seen_urls:
                        continue

                    seen_urls.add(url)

                    doc_type = 'document'
                    text_lower = text.lower()

                    if 'judgment' in text_lower or 'judgement' in text_lower:
                        doc_type = 'judgment'

                    elif 'order' in text_lower:
                        doc_type = 'order'

                    elif 'notice' in text_lower:
                        doc_type = 'notice'

                    elif 'pdf' in text_lower or url.lower().endswith('.pdf'):
                        doc_type = 'pdf'

                    documents.append({
                        'url': url,
                        'title': text,
                        'type': doc_type,
                        'fetched_at': datetime.utcnow().isoformat()
                    })

        except Exception as e:
            self.logger.error(
                "Error extracting document links from row: %s", e
            )

        return documents