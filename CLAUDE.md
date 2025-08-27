# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Python-based grade checking automation tool for the Poway USD student portal. It uses Playwright and browser-use to automate browser interactions for extracting student grades from the portal.

## Setup & Commands

### Initial Setup
```bash
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
cp .env.example .env
# Configure .env with POWAY_USERNAME and POWAY_PASSWORD
```

### Run Grade Checker
```bash
python3 grade_checker.py
```

### Run Tests (if implemented)
No test suite currently exists. Consider adding pytest for testing non-browser logic.

### Debugging Mode
Run with browser visible: Set `headless=False` in BrowserConfig (line 259)

## Architecture

The codebase consists of a single main module `grade_checker.py` containing:

- **PowayGradeChecker class**: Main orchestrator handling login, grade extraction, and report generation
- **Async/await pattern**: All browser operations use async functions with Playwright
- **Browser automation**: Uses browser-use Agent with Playwright for web scraping
- **Data processing**: Pandas and tabulate for formatting grade reports
- **Output**: Generates console reports and CSV files with timestamps

## Key Implementation Details

- Student grade URLs are hardcoded in the `__init__` method (lines 28-31)
- Login credentials come from environment variables via `.env` file
- The script extracts grades for multiple students and generates both console summaries and CSV exports
- Grade extraction uses multiple fallback selectors to handle varying HTML structures
- Letter grades are converted to percentages for GPA calculation
- Browser runs in non-headless mode by default (visible window) for debugging
- CSV files are saved with timestamp format: `grades_Student_X_YYYYMMDD_HHMMSS.csv`

## Common Customizations

- **Headless mode**: Change `headless=False` to `True` in BrowserConfig (line 259)
- **Add students**: Modify `student_urls` list in `__init__` method
- **Adjust timeouts**: Update timeout values in wait_for_selector calls
- **Change selectors**: Update selector strings in `extract_grades` method if portal HTML changes