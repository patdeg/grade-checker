# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with this repository.

## Project Overview

GradeBot Pro is an AI-powered grade checking automation tool for school portals. It uses browser-use with OpenAI's GPT-4 to intelligently navigate web portals, extract student grades, and generate comprehensive reports.

## Setup & Commands

### Initial Setup
```bash
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Configure credentials
cp .env.example .env
cp config.example.yaml config.yaml
# Edit .env with POWAY_USERNAME, POWAY_PASSWORD, and OPENAI_API_KEY
# Edit config.yaml with student names and their grade URLs
```

### Run Grade Checker
```bash
python grade_checker.py
```

### Test Run (with visible browser)
Set `headless: false` in config.yaml to see the browser in action

## Architecture

The application uses a two-phase AI approach:

1. **Login Phase**: AI agent navigates to portal and handles authentication
2. **Grade Extraction Phase**: AI visits each student's page and extracts grades

### Key Components

- **grade_checker.py**: Main application with PowayGradeChecker class
- **config.yaml**: Student URLs and browser settings (gitignored)
- **.env**: Credentials storage (gitignored)
- **grades/**: Output directory for CSV exports

### Core Technologies

- **browser-use**: AI-first browser automation framework
- **OpenAI GPT-4**: Intelligent page navigation and data extraction
- **Playwright**: Underlying browser control
- **Pandas/Tabulate**: Data processing and formatting

## Security Considerations

- **NEVER** commit .env or config.yaml files
- Credentials are loaded from environment variables
- Student names and URLs are in config.yaml (also gitignored)
- All sensitive data stays local

## Common Customizations

### Adding New Students
Edit config.yaml:
```yaml
students:
  - name: "Student Name"
    grade_url: "URL from portal's grade page"
```

### Changing Output Format
Modify `generate_summary()` and `save_to_csv()` methods in grade_checker.py

### Supporting Different School Portals
1. Update login URL in `__init__`
2. Adjust AI task descriptions in `run()` method
3. Modify grade parsing logic if needed

## Debugging Tips

- Set `headless: false` to watch the browser
- Check AI agent output in console
- Raw grade extraction shown before parsing
- CSV files saved with timestamps for comparison

## AI Agent Behavior

The agent is instructed to:
- Handle special characters in passwords carefully
- Retry login if initial attempt fails
- Extract all visible grades from tables
- Format output consistently for parsing

## Future Enhancements

Potential improvements to consider:
- Email/SMS notifications for grade changes
- Historical grade tracking and trends
- Support for more school districts
- Grade drop alerts
- Assignment due date tracking