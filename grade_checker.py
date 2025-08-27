"""
Poway Unified School District Grade Portal Checker
Automates grade checking for student portals using Playwright
"""

import asyncio
import os
from typing import List, Dict, Any
from datetime import datetime
from pathlib import Path
import yaml
from dotenv import load_dotenv
from playwright.async_api import async_playwright, Page
import pandas as pd
from tabulate import tabulate

# Load environment variables
load_dotenv()

class PowayGradeChecker:
    def __init__(self, config_file='config.yaml'):
        # Load YAML configuration
        self.config = self.load_config(config_file)
        
        # Load credentials from .env
        self.username = os.getenv('POWAY_USERNAME')
        self.password = os.getenv('POWAY_PASSWORD')
        
        # Portal URLs
        self.base_url = "https://sis.powayusd.com"
        self.login_url = f"{self.base_url}/PXP2_Login_Student.aspx"
        
        # Load student information from config
        self.students = self.config.get('students', [])
        if not self.students:
            raise ValueError("No students configured in config.yaml")
        
        if not self.username or not self.password:
            raise ValueError("Please set POWAY_USERNAME and POWAY_PASSWORD in .env file")
    
    def load_config(self, config_file):
        """Load configuration from YAML file"""
        config_path = Path(config_file)
        if not config_path.exists():
            print(f"Config file '{config_file}' not found. Using 'config.example.yaml' as template.")
            config_path = Path('config.example.yaml')
            if not config_path.exists():
                raise ValueError("Neither config.yaml nor config.example.yaml found")
        
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    
    async def login(self, page: Page) -> bool:
        """Handle the login process"""
        try:
            print("Navigating to login page...")
            await page.goto(self.login_url, wait_until='networkidle')
            
            # Wait for login form
            await page.wait_for_selector('#Username', timeout=10000)
            
            print("Entering credentials...")
            # Fill in username
            await page.fill('#Username', self.username)
            
            # Fill in password
            await page.fill('#Password', self.password)
            
            # Click login button
            print("Logging in...")
            await page.click('button[type="submit"], input[type="submit"], #LoginButton')
            
            # Wait for navigation or specific element that appears after login
            await page.wait_for_load_state('networkidle')
            
            # Check if login was successful by looking for logout button or user menu
            try:
                await page.wait_for_selector('#Logout, .user-menu, #UserName', timeout=5000)
                print("Login successful!")
                return True
            except:
                print("Login may have failed - continuing anyway...")
                return True
                
        except Exception as e:
            print(f"Login error: {e}")
            return False
    
    async def extract_grades(self, page: Page, student: Dict) -> Dict[str, Any]:
        """Extract grade information from a student's grade page"""
        try:
            student_name = student.get('name', 'Unknown Student')
            url = student.get('grade_url')
            print(f"\nNavigating to {student_name} grades...")
            await page.goto(url, wait_until='networkidle')
            
            # Wait for grade table to load
            await page.wait_for_selector('.grade-table, .gradebook-table, table', timeout=10000)
            
            grades_data = {
                'student': student_name,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'courses': []
            }
            
            # Try multiple possible selectors for grade tables
            selectors = [
                'table.gradebook-table tr',
                'table.grade-table tr',
                '.course-grade-row',
                'table tr.course-row',
                'table tbody tr'
            ]
            
            rows = None
            for selector in selectors:
                rows = await page.query_selector_all(selector)
                if rows:
                    print(f"Found {len(rows)} grade rows using selector: {selector}")
                    break
            
            if not rows:
                print("Could not find grade table rows")
                return grades_data
            
            # Extract grade information from each row
            for row in rows:
                try:
                    # Try to extract course name and grade
                    course_name = await row.evaluate(
                        '''(el) => {
                            const td = el.querySelector('td:nth-child(1), .course-name, td.course');
                            return td ? td.textContent.trim() : null;
                        }'''
                    )
                    
                    grade = await row.evaluate(
                        '''(el) => {
                            const td = el.querySelector('td:nth-child(2), .grade, td.grade-cell, td:last-child');
                            return td ? td.textContent.trim() : null;
                        }'''
                    )
                    
                    if course_name and grade:
                        # Skip header rows
                        if course_name.lower() not in ['course', 'class', 'subject']:
                            grades_data['courses'].append({
                                'course': course_name,
                                'grade': grade,
                                'percentage': self.extract_percentage(grade)
                            })
                
                except Exception as e:
                    continue
            
            print(f"Extracted {len(grades_data['courses'])} courses for {student_name}")
            return grades_data
            
        except Exception as e:
            student_name = student.get('name', 'Unknown Student')
            print(f"Error extracting grades for {student_name}: {e}")
            return {
                'student': student_name,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'courses': [],
                'error': str(e)
            }
    
    def extract_percentage(self, grade_text: str) -> float:
        """Extract percentage from grade text"""
        import re
        # Look for percentage patterns like "95%", "95.5%", "A (92%)"
        match = re.search(r'(\d+\.?\d*)%', grade_text)
        if match:
            return float(match.group(1))
        
        # Convert letter grades to approximate percentages
        letter_grades = {
            'A+': 97, 'A': 93, 'A-': 90,
            'B+': 87, 'B': 83, 'B-': 80,
            'C+': 77, 'C': 73, 'C-': 70,
            'D+': 67, 'D': 63, 'D-': 60,
            'F': 55
        }
        
        for letter, percent in letter_grades.items():
            if letter in grade_text.upper():
                return percent
        
        return 0
    
    def generate_summary(self, all_grades: List[Dict]) -> None:
        """Generate and print a summary table of grades"""
        print("\n" + "="*60)
        print("GRADE SUMMARY REPORT")
        print("="*60)
        print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        for student_data in all_grades:
            print(f"\n{student_data['student'].upper()}")
            print("-" * 40)
            
            if student_data.get('error'):
                print(f"Error: {student_data['error']}")
                continue
            
            if not student_data['courses']:
                print("No grades found")
                continue
            
            # Create DataFrame for better formatting
            df = pd.DataFrame(student_data['courses'])
            
            # Calculate GPA estimate (simplified)
            if 'percentage' in df.columns:
                avg_percentage = df['percentage'].mean()
                gpa_estimate = self.calculate_gpa(avg_percentage)
                
                # Display table
                table = tabulate(
                    df[['course', 'grade', 'percentage']],
                    headers=['Course', 'Grade', 'Percentage'],
                    tablefmt='grid',
                    showindex=False
                )
                print(table)
                
                print(f"\nAverage Percentage: {avg_percentage:.1f}%")
                print(f"Estimated GPA: {gpa_estimate:.2f}")
            else:
                # Display without percentage if not available
                table = tabulate(
                    df[['course', 'grade']],
                    headers=['Course', 'Grade'],
                    tablefmt='grid',
                    showindex=False
                )
                print(table)
        
        print("\n" + "="*60)
    
    def calculate_gpa(self, percentage: float) -> float:
        """Convert percentage to GPA (4.0 scale)"""
        if percentage >= 93:
            return 4.0
        elif percentage >= 90:
            return 3.7
        elif percentage >= 87:
            return 3.3
        elif percentage >= 83:
            return 3.0
        elif percentage >= 80:
            return 2.7
        elif percentage >= 77:
            return 2.3
        elif percentage >= 73:
            return 2.0
        elif percentage >= 70:
            return 1.7
        elif percentage >= 67:
            return 1.3
        elif percentage >= 63:
            return 1.0
        elif percentage >= 60:
            return 0.7
        else:
            return 0.0
    
    async def run(self):
        """Main execution function"""
        print("Starting Poway USD Grade Checker...")
        print(f"Checking grades for {len(self.students)} student(s)")
        
        # Configure browser from config file
        browser_settings = self.config.get('browser', {})
        
        async with async_playwright() as p:
            # Launch browser
            browser = await p.chromium.launch(
                headless=browser_settings.get('headless', False)
            )
            
            try:
                # Create new page
                page = await browser.new_page()
                
                # Login
                if not await self.login(page):
                    print("Failed to login. Please check credentials.")
                    return
                
                # Extract grades for each student
                all_grades = []
                grade_settings = self.config.get('grade_checking', {})
                delay = grade_settings.get('delay_between_students', 2)
                
                for student in self.students:
                    grades = await self.extract_grades(page, student)
                    all_grades.append(grades)
                    
                    # Delay between requests
                    if student != self.students[-1]:  # Don't delay after last student
                        await asyncio.sleep(delay)
                
                # Generate summary
                self.generate_summary(all_grades)
                
                # Save to CSV if enabled
                if grade_settings.get('save_csv', True):
                    self.save_to_csv(all_grades)
                
            except Exception as e:
                print(f"Error during execution: {e}")
            
            finally:
                await browser.close()
                print("\nGrade checking complete!")
    
    def save_to_csv(self, all_grades: List[Dict]) -> None:
        """Save grades to CSV files"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        grade_settings = self.config.get('grade_checking', {})
        csv_dir = Path(grade_settings.get('csv_directory', './grades'))
        
        # Create directory if it doesn't exist
        csv_dir.mkdir(exist_ok=True)
        
        for student_data in all_grades:
            if student_data['courses']:
                filename = csv_dir / f"grades_{student_data['student'].replace(' ', '_')}_{timestamp}.csv"
                df = pd.DataFrame(student_data['courses'])
                df.to_csv(filename, index=False)
                print(f"Saved grades to {filename}")

async def main():
    """Main entry point"""
    # Use config.yaml if exists, otherwise fall back to config.example.yaml
    config_file = 'config.yaml' if Path('config.yaml').exists() else 'config.example.yaml'
    checker = PowayGradeChecker(config_file=config_file)
    await checker.run()

if __name__ == "__main__":
    asyncio.run(main()