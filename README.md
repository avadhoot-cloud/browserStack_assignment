# El Pais Automation & Analysis

Automated Selenium script to scrape El Pais Opinion articles, translate headers, and analyze word frequency. Designed for local and BrowserStack execution.

## Prerequisites

- Python 3.10+
- Chrome (for local execution) or BrowserStack credentials

## Installation

1.  Clone the repository.
2.  Set up a virtual environment:
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: .\venv\Scripts\Activate.ps1
    ```
3.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
4.  Configure Environment:
    - Copy `.env.example` to `.env`
    - Fill in `BROWSERSTACK_USERNAME` and `BROWSERSTACK_ACCESS_KEY`

## Usage

### Local Execution (Headless Chrome)
Runs the scraper locally on your machine.
```bash
python runner.py
```

### BrowserStack Execution (Parallel)
Runs 5 parallel threads on BrowserStack's cloud infrastructure.
```bash
python runner.py --browserstack --parallel 5
```

### Run Tests
Executes unit and integration tests.
```bash
pytest tests/
```

## Project Structure

- `scraper.py`: Selenium logic for El Pais.
- `translator.py`: Text translation service.
- `analyzer.py`: Word frequency analysis.
- `runner.py`: Orchestration script.
- `tests/`: Unit and integration tests.
