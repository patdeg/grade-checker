# 🎓 GradeBot Pro - AI-Powered Academic Dashboard

> **Transform the tedious task of checking grades into an automated, intelligent experience.** No more logging into portals multiple times a day. Let AI do the heavy lifting while you focus on what matters - learning!

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![AI Powered](https://img.shields.io/badge/AI-Powered-green)
![License](https://img.shields.io/badge/License-MIT-yellow)
![Automation](https://img.shields.io/badge/Automation-100%25-orange)

## 🚀 The Problem This Solves

Remember the daily ritual? 
- Log into the student portal ✓
- Click through multiple pages ✓
- Check each kid's grades ✓
- Repeat tomorrow... and tomorrow... and tomorrow...

**What if you could just run one command and get everything?**

## ✨ Features That Make Parents Smile

- **🤖 AI-Powered Navigation** - Uses OpenAI's GPT-4 to intelligently navigate any school portal
- **👨‍👩‍👧‍👦 Multi-Student Support** - Check all your kids' grades in one go
- **📊 Beautiful Reports** - Get formatted grade summaries with GPA calculations
- **💾 CSV Export** - Track grade trends over time with automatic data exports
- **🔐 Secure Credential Handling** - Your login info never leaves your machine
- **⚡ Lightning Fast** - What takes 10 minutes manually takes 30 seconds here
- **🎯 Smart Grade Parsing** - Handles letter grades, percentages, and weighted scores

## 🎬 See It In Action

```bash
$ python grade_checker.py

Starting Poway USD Grade Checker with AI Agent...
Checking grades for 2 student(s)

Phase 1: Logging into the portal...
✓ Login successful!

Phase 2: Extracting grades...
✓ Found 7 courses for Student 1
✓ Found 6 courses for Student 2

============================================================
GRADE SUMMARY REPORT
============================================================

STUDENT 1
----------------------------------------
+------------------+--------+------------+
| Course           | Grade  | Percentage |
+------------------+--------+------------+
| AP Calculus BC   | A      | 93.0       |
| English 11       | A-     | 90.0       |
| Chemistry        | B+     | 87.0       |
| US History       | A      | 93.0       |
| Spanish III      | A-     | 91.0       |
| PE               | A      | 95.0       |
| Computer Science | A+     | 97.0       |
+------------------+--------+------------+

Average Percentage: 92.3%
Estimated GPA: 3.85
============================================================
```

## 🛠️ Quick Start Guide

### Prerequisites

- Python 3.8+
- An OpenAI API key (for the AI agent)
- Your school portal credentials

### 1. Clone & Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/grade-checker.git
cd grade-checker

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Your Credentials

```bash
# Copy the example files
cp .env.example .env
cp config.example.yaml config.yaml

# Edit .env with your credentials
POWAY_USERNAME=your_username
POWAY_PASSWORD=your_password
OPENAI_API_KEY=sk-your-openai-key

# Edit config.yaml with your students' info
students:
  - name: "Your Student's Name"
    grade_url: "URL from the portal's grade page"
```

### 3. Run the Magic ✨

```bash
python grade_checker.py
```

## 🔧 Configuration Options

### Browser Settings (config.yaml)
```yaml
browser:
  headless: false  # Set to true to run invisibly
  timeout: 30000   # Milliseconds to wait for pages
```

### Grade Tracking (config.yaml)
```yaml
grade_checking:
  save_csv: true           # Auto-save grades to CSV
  csv_directory: "./grades"  # Where to store the files
  delay_between_students: 2   # Seconds between checks
```

## 🏗️ Architecture & How It Works

```mermaid
graph LR
    A[Start] --> B[Load Credentials]
    B --> C[AI Agent Launch]
    C --> D[Navigate to Portal]
    D --> E[Smart Login]
    E --> F[Extract Grades]
    F --> G[Parse & Format]
    G --> H[Generate Report]
    H --> I[Save CSV]
    I --> J[Display Summary]
```

The magic happens through:

1. **Browser Automation**: Uses Playwright/browser-use to control a real browser
2. **AI Intelligence**: GPT-4 understands page layouts and adapts to changes
3. **Smart Parsing**: Extracts and normalizes grades regardless of format
4. **Data Pipeline**: Processes, calculates GPAs, and exports for tracking

## 🎯 Supported School Systems

Currently optimized for:
- **Poway Unified School District** (fully tested)

But easily adaptable to ANY portal that uses:
- Web-based grade viewing
- Login authentication
- Table-based grade displays

## 📊 Data Export Format

Grades are automatically saved as CSV files:

```csv
course,grade,percentage
AP Calculus BC,A,93.0
English 11,A-,90.0
Chemistry,B+,87.0
```

Perfect for:
- 📈 Creating grade trend charts
- 📉 Tracking improvements/concerns
- 📊 End-of-year analysis
- 🎯 Goal setting with your students

## 🔒 Security & Privacy

**Your data is YOUR data:**
- ✅ All credentials stored locally (never transmitted except to school portal)
- ✅ Uses environment variables for sensitive information
- ✅ `.gitignore` configured to prevent accidental commits
- ✅ No analytics or tracking
- ✅ Open source - audit the code yourself!

## 🤝 Contributing

Got ideas? Found a bug? Want to add your school district?

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

MIT License - see [LICENSE](LICENSE) file for details

## 🙏 Acknowledgments

- Built with [browser-use](https://github.com/browser-use/browser-use) - The AI-first browser automation framework
- Powered by OpenAI's GPT-4 for intelligent navigation
- Inspired by parents who just want to stay informed without the hassle

## ⚠️ Disclaimer

This tool is for personal use to check your own children's grades. Always respect your school's terms of service and use responsibly. Not affiliated with any school district.

---

**Built with ❤️ by a parent who got tired of daily portal logins**

*Star ⭐ this repo if it saves you time!*