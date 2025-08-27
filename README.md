# Poway USD Grade Checker

Automatic grade checking tool for the Poway USD student portal using Python, Playwright, and browser automation.

## TL;DR
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m playwright install chromium
cp .env.example .env
# Edit .env with your credentials
cp config.example.yaml config.yaml
# Edit config.yaml with the students URLs
python3 grade_checker.py
```

## Prerequisites
- Python 3.8 or higher
- Chrome or Chromium browser installed

## Installation Steps

### 1. Clone or Create Project Directory
```bash
git clone <repository-url> grade-checker
cd grade-checker
```

### 2. Create Virtual Environment
```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On Mac/Linux:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Install Playwright Browsers
```bash
playwright install chromium
# Or install all browsers:
playwright install
```

### 5. Configure Credentials
```bash
cp .env.example .env
# Edit .env and add your Poway USD portal credentials:
# POWAY_USERNAME=your_actual_username
# POWAY_PASSWORD=your_actual_password
```

### 6. Run the Script
```bash
python grade_checker.py
```

## Features

- **Automatic Login**: Securely logs into the Poway USD portal using credentials from .env file
- **Grade Extraction**: Extracts grades from multiple student profiles
- **Summary Report**: Generates formatted tables showing all courses and grades
- **GPA Calculation**: Estimates GPA based on grade percentages
- **CSV Export**: Saves grade data to timestamped CSV files for record-keeping
- **Error Handling**: Robust error handling for network issues or page changes

## Output

The script generates:
1. **Console Output**: Formatted grade summary table with course names, grades, and percentages
2. **CSV Files**: `grades_Student_X_YYYYMMDD_HHMMSS.csv` for each student
3. **Summary Statistics**: Average percentage and estimated GPA (4.0 scale)

## Customization

### Headless Mode
To run without showing the browser window, edit `grade_checker.py`:
```python
browser_config = BrowserConfig(
    headless=True,  # Changed from False
)
```

### Additional Students
To add more student URLs, edit the `student_urls` list in `grade_checker.py`:
```python
self.student_urls = [
    "url_for_student_1",
    "url_for_student_2",
    "url_for_student_3",  # Add more as needed
]
```

## Troubleshooting

### Login Issues
- Verify credentials in .env file are correct
- Check if the portal requires additional security (2FA, captcha)
- Run with `headless=False` to see what's happening in the browser

### Grade Extraction Issues
If grades aren't being extracted:
1. Run with `headless=False` to see the page
2. Inspect the HTML to find the correct selectors
3. Update the selectors in the `extract_grades` method

### Common Selector Adjustments
Look for these elements in the browser's developer tools:
- Grade table: Usually has class like `gradebook-table`, `grade-table`
- Course names: Often in first column or has class `course-name`
- Grades: Usually in a column with class `grade` or similar

## Security Notes

- **Never commit the .env file to version control** (already in .gitignore)
- The script stores credentials only in memory during execution
- Consider using a password manager for credential storage

## Schedule Automation (Optional)

### Windows (Task Scheduler)
Create a batch file `run_grades.bat`:
```batch
cd C:\path\to\grade-checker
venv\Scripts\activate && python grade_checker.py
```

### Mac/Linux (Cron)
Add to crontab (`crontab -e`):
```bash
0 7 * * * cd /path/to/grade-checker && ./venv/bin/python grade_checker.py
```
This example runs daily at 7:00 AM.

## Support

If the portal structure changes and the script stops working:
1. Update the login selectors in the `login` method
2. Update the grade table selectors in the `extract_grades` method
3. Adjust wait times for slow-loading pages
4. Check browser console for any JavaScript errors

