import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# Module-level base path
_BASE_PATH = Path(__file__).parent.parent.parent / "filings" / "10_k_pdf"


def get_file_by_cik(cik: str) -> Optional[Path]:
    """
    Get the first file matching the given CIK.
    Args:
        cik: The CIK number as a string (e.g., '320193')
    Returns:
        Path object to the file, or None if not found
    """
    if not _BASE_PATH.exists():
        logger.error(f"Path does not exist: {_BASE_PATH}")
        return None

    for file in _BASE_PATH.glob(f"{cik}_*.pdf"):
        return file
    return None


def file_exists(cik: str) -> bool:
    """
    Check if a file exists for the given CIK.
    Args:
        cik: The CIK number as a string (e.g., '320193')
    Returns:
        True if file exists, False otherwise
    """
    return get_file_by_cik(cik) is not None
