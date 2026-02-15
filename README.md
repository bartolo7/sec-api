# SEC API Client

A Python REST API service for fetching SEC company data and 10-K reports. 
Features include company ticker search, automated data refresh, and HTML-to-PDF conversion for SEC filings.

## Features

- REST API with Flask for company ticker lookup and search
- Automated 10-K report fetching and PDF generation
- Local PDF caching by CIK for performance
- Daily automated data refresh (7:00 AM)
- HTML-to-PDF conversion using Playwright
- SEC rate limit compliance (10 requests/second)

## Prerequisites

- Python 3.8+
- pip (Python package manager)

## Installation

### 1. Clone the repository

```bash

git clone <repository-url>
cd sec-api
```

### 2. Create virtual environment (recommended)

```bash

python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Python dependencies

```bash

python3 -m pip install -r requirements.txt
```

### 4. Install Playwright browsers

Playwright requires browser binaries for PDF generation:

```bash

playwright install chromium
```

## Running the Application

### Start the API Server

```bash

python3 main.py
```

The API will start on `http://localhost:5000`

On first startup, the application will:
1. Fetch company ticker data from SEC
2. Cache it to `company_tickers.json`
3. Schedule daily refresh at 7:00 AM

## API Endpoints

### Health Check

```
GET /api/health
```

**Example:**
```bash

curl http://localhost:5000/api/health
```

### Get Company by Ticker

```
GET /api/ticker/<ticker>
```

**Example:**
```bash

curl http://localhost:5000/api/ticker/AAPL
```

**Response:**
```json
{
  "success": true,
  "data": {
    "cik_str": 320193,
    "ticker": "AAPL",
    "title": "Apple Inc."
  }
}
```

### Get 10-K Report PDF

```
GET /api/report/10k?ticker=<ticker>
```

**Parameters:**
- `ticker` (optional): Stock ticker symbol

**Examples:**
```bash

# Download to file
curl http://localhost:5000/api/report/10k?ticker=AAPL -o aapl_10k.pdf

# Open in browser
open http://localhost:5000/api/report/10k?ticker=AAPL
```

**Response:**
- Returns PDF file with `application/pdf` content type
- If ticker provided, validates it exists
- Uses cached PDF if available (by CIK)
- Falls back to fetching from SEC if not cached
- Returns 404 if ticker not found or filing unavailable

**Note:** First request for a ticker may take longer as it fetches and converts HTML to PDF.

## Python Client Usage

The `sec_client.py` module can be used directly in your Python code:

### Run as Standalone Script

```bash

python3 sec_client.py
```

This fetches company tickers and saves them to `company_tickers.json`.

## Testing

Currently, no automated tests are implemented. The `tests/` directory is empty.

### Manual Testing

Test the API endpoints using curl:

```bash

# Start the server
python3 main.py

# In another terminal, test endpoints
curl http://localhost:5000/api/health
curl http://localhost:5000/api/ticker/AAPL
curl http://localhost:5000/api/search?query=microsoft&limit=5
curl http://localhost:5000/api/report/10k?ticker=AAPL -o test_report.pdf
```

## Data Files

- `company_tickers.json`: Cached company ticker data from SEC (auto-generated)
- `filings/10_k_pdf/`: Directory containing cached 10-K PDF files
  - Format: `{CIK}_{ticker}-{date}.pdf` (e.g., `320193_aapl-20250927.pdf`)

## SEC Data Source

Data is fetched from: https://www.sec.gov/files/company_tickers.json

SEC API rate limit: 10 requests per second (automatically enforced by client)


