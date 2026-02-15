import json
import logging
import os
from pathlib import Path
from typing import TypedDict, Dict, Optional

from app.services import pdf_service
from app.db import cik_file_reader
from datetime import datetime
from sec_client import SECAPIClient

logger = logging.getLogger(__name__)

client = SECAPIClient()
_company_data = None
CACHE_FILE = "company_tickers.json"


class Company(TypedDict, total=False):
    cik_str: str
    ticker: str
    title: str


CompanyData = Dict[str, Company]


def load_company_data() -> Optional[CompanyData]:
    global _company_data
    if _company_data is None:
        refresh_company_data()
    return _company_data


def refresh_company_data() -> None:
    """Fetch latest companies file data from SEC and save."""
    global _company_data
    try:
        print(f"[{datetime.now()}] Fetching company tickers from SEC...")
        _company_data = client.get_company_tickers()

        # Save to file
        with open(CACHE_FILE, 'w') as f:
            json.dump(_company_data, f, indent=2)
        print(f"[{datetime.now()}] Successfully updated {len(_company_data)} companies")
    except Exception as e:
        print(f"[{datetime.now()}] Error fetching data: {e}")
        # Try loading from cache file if fetch fails
        if os.path.exists(CACHE_FILE):
            print(f"[{datetime.now()}] Loading data from cache file...")
            with open(CACHE_FILE, 'r') as f:
                _company_data = json.load(f)
        else:
            raise FileNotFoundError(f"[{datetime.now()}] Company tickers is the application bread and butter :-( ")


def fetch_company_data_by_ticker(ticker: str) -> Optional[Company]:
    """
    Fetch company by ticker symbol
    Args:
        ticker: Stock ticker symbol (e.g., 'AAPL', 'MSFT')
    Returns:
        dict: Company data with keys: ticker, cik_str, title
        None: If ticker not found
    """
    data = load_company_data()
    ticker_upper = ticker.upper()

    for company in data.values():
        if company.get("ticker", "").upper() == ticker_upper:
            logger.info(f"Ticker '{ticker}' found: {company.get('title')}")
            return company

    logger.warning(f"Ticker '{ticker}' not found in SEC database.")
    return None


def get_company_count() -> int:
    return len(_company_data or {})


def get_latest_10k(cik: str) -> Optional[str]:
    """
    Get latest 10-K filing information for a company by ticker.
    Args:
        cik: Valid Central Index Key from SEC company list
    Returns:
        dict: Filing data with keys: ticker, cik, filing_date, accession_number, 
              primary_document, url, index_url
        None: If ticker not found or no 10-K filing available
        :param cik:
    """
    pdf_content = None

    if not cik:
        logger.error(f"CIK is required {cik}")
        return None

    # Check if PDF already exists locally
    if cik_file_reader.file_exists(cik):
        logger.info(f"PDF already exists for CIK {cik}, reading from local file")
        return cik_file_reader.get_file_by_cik(cik)

    try:
        logger.info(f"Fetching latest 10-K for (CIK: {cik})")
        filing_data = client.get_latest_10k(cik)

        if filing_data:
            logger.info(f"Found 10-K for CIK {cik}: {filing_data.get('primary_document')}")
            html_content = client.get_primary_document_html(filing_data)
            pdf_name = f"{cik}_{Path(filing_data['primary_document']).with_suffix('.pdf').name}"
            pdf_content = pdf_service.html_to_pdf(html_content, pdf_name)
        else:
            logger.warning(f"No 10-K filing found for {cik}")

        return pdf_content
    except Exception as e:
        logger.error(f"Error fetching 10-K html for {cik}: {e}")
        return None
