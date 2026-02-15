import json
import logging
import threading
import time
from pathlib import Path
from typing import Dict, Optional

import requests

logger = logging.getLogger(__name__)


class SECAPIClient:
    """Client for fetching SEC data."""

    BASE_URL = "https://www.sec.gov"

    def __init__(self, user_agent: Optional[str] = None):
        """
        Initialize SEC API client.
        """
        self.user_agent = user_agent or "MyCompany david.bartolome@aol.com"
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": self.user_agent,
            "Accept": "application/json"
        })
        self._last_request_time = 0
        self._lock = threading.Lock()
        self._min_interval = 0.12  # 10 RPS = 0.12 seconds between requests

    def get_company_tickers(self) -> Dict:
        """
        Fetch company tickers from SEC.
        Returns:
            Dict containing company ticker data
        """
        try:
            url = f"{self.BASE_URL}/files/company_tickers.json"
            response = self.session.get(url)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            raise Exception(f"Failed to fetch company tickers from SEC api: {str(e)}")

    def save_company_tickers(self, filepath: str = "company_tickers.json") -> None:
        """
        Fetch and save company tickers to a file.
        Args:
            filepath: Path to save the JSON file
        """
        data = self.get_company_tickers()
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=4)
        logger.info(f"Company tickers saved to {filepath}")

    def _throttle(self):
        """Ensure requests do not exceed 10 RPS."""
        with self._lock:
            current_time = time.monotonic()
            time_since_last = current_time - self._last_request_time
            if time_since_last < self._min_interval:
                time.sleep(self._min_interval - time_since_last)
            self._last_request_time = time.monotonic()

    def get_latest_10k(self, cik: str):
        self._throttle()

        cik_padded = str(cik).zfill(10)

        url = f"https://data.sec.gov/submissions/CIK{cik_padded}.json"

        response = self.session.get(url)
        response.raise_for_status()
        data = response.json()

        filings = data["filings"]["recent"]

        for i, form in enumerate(filings["form"]):
            if form == "10-K":
                accession = filings["accessionNumber"][i]
                primary_document = filings["primaryDocument"][i]
                ticker = primary_document.split("-")[0]

                # URL to the actual 10-K HTM file (e.g., aapl-20250927.htm)
                accession_no_dash = accession.replace("-", "")
                filing_url = (
                    f"{self.BASE_URL}/Archives/edgar/data/"
                    f"{int(cik)}/{accession_no_dash}/{primary_document}"
                )

                # URL to the index page
                index_url = (
                    f"{self.BASE_URL}/Archives/edgar/data/"
                    f"{int(cik)}/{accession}/{accession}-index.htm"
                )

                return {
                    "ticker": ticker,
                    "cik": cik,
                    "filing_date": filings["filingDate"][i],
                    "accession_number": accession,
                    "primary_document": primary_document,
                    "url": filing_url,
                    "index_url": index_url
                }

        return None

    def get_primary_document_html(self, filing_data: Dict) -> str:
        """
        Download the primary document html from SEC filing data.
        Args:
            filing_data: Dictionary returned from get_latest_10k() containing
            'url' which point to the filling url and 'primary_document'
        Returns:
            str: HTML content of the primary document
        """
        if not filing_data:
            raise ValueError("No filing data provided")

        filling_url = filing_data.get("url")
        primary_document = filing_data.get("primary_document")

        if not filling_url or not primary_document:
            raise ValueError("Filing data must contain 'url' and 'primary_document'")

        self._throttle()

        try:
            response = self.session.get(filling_url)
            response.raise_for_status()

            html_content = response.text

            logger.info(f"Downloaded {primary_document} (HTML length: {len(html_content)} chars)")
            return html_content

        except requests.RequestException as e:
            raise Exception(f"Failed to download primary document: {str(e)}")

    def __download_primary_document(self, filing_data: Dict, *, output_dir: str = "./filings") -> str:
        """
        TESTING FUNCTION: Download the primary 10-K document from SEC filing data.
        
        Args:
            filing_data: Dictionary returned from get_latest_10k() containing 'url' and 'primary_document'
            output_dir: Directory to save the downloaded file (default: current directory)
            
        Returns:
            str: Path to the downloaded file
        """
        if not filing_data:
            raise ValueError("No filing data provided")

        url = filing_data.get('url')
        primary_document = filing_data.get('primary_document')

        if not url or not primary_document:
            raise ValueError("Filing data must contain 'url' and 'primary_document'")

        self._throttle()

        # Create output directory if it doesn't exist
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # Full path for the output file
        output_file = output_path / primary_document

        try:
            response = self.session.get(url)
            response.raise_for_status()

            # Save the HTML content
            output_file.write_text(response.text, encoding="utf-8")

            logger.info(f"Downloaded {primary_document} to {output_file}")
            return str(output_file)

        except requests.RequestException as e:
            raise Exception(f"Failed to download primary document: {str(e)}")


if __name__ == "__main__":
    # Example usage
    client = SECAPIClient()

    # Fetch and print company tickers
    tickers = client.get_company_tickers()
    print(f"Fetched {len(tickers)} companies")

    # Save to file
    client.save_company_tickers()

    # Get latest 10K for Apple (CIK: 0000320193)
    form_10k = client.get_latest_10k('0000320193')
    print(f"Latest 10K for {form_10k['primary_document']}")
