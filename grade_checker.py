"""
Poway Unified School District Grade Portal Checker
Uses browser-use with secure credential handling
"""

import asyncio
import os
from typing import List, Dict, Any
from datetime import datetime
from pathlib import Path
import yaml
from dotenv import load_dotenv
import pandas as pd
from tabulate import tabulate
from browser_use import Agent

# Load environment variables
load_dotenv()

class PowayGradeChecker:
    def __init__(self, config_file='config.yaml'):
        # Load YAML configuration
        self.config = self.load_config(config_file)
        
        # Load credentials from .env
        self.username = os.getenv('POWAY_USERNAME')
        self.password = os.getenv('POWAY_PASSWORD')
        self.openai_api_key = os.getenv('OPENAI_API_KEY')
        
        # Portal URLs
        self.base_url = "https://sis.powayusd.com"
        self.login_url = f"{self.base_url}/PXP2_Login_Student.aspx"
        
        # Load student information from config
        self.students = self.config.get('students', [])
        if not self.students:
            raise ValueError("No students configured in config.yaml")
        
        if not self.username or not self.password:
            raise ValueError("Please set POWAY_USERNAME and POWAY_PASSWORD in .env file")
        
        if not self.openai_api_key:
            print("WARNING: No OpenAI API key found. Browser-use will try to use default settings.")
        
        # Show credential info (safely)
        print(f"Username: {self.username}")
        print(f"Password: {'*' * len(self.password)} ({len(self.password)} characters)")
        if '$' in self.password or '*' in self.password or '!' in self.password:
            print("Note: Password contains special characters - will handle carefully")
    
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
    
    def parse_grades_result(self, result: str) -> Dict[str, List[Dict]]:
        """Parse the grades from agent result into a dictionary by student"""
        all_student_grades = {}
        lines = result.split('\n')
        current_student = None
        
        for line in lines:
            # Check if this line contains a student name
            for student in self.students:
                if student['name'].lower() in line.lower():
                    current_student = student['name']
                    all_student_grades[current_student] = []
                    break
            
            # If we have a current student and the line looks like a grade
            if current_student and (':' in line or '-' in line):
                # Try to extract course name and grade
                line = line.strip()
                if not line:
                    continue
                    
                # Try colon separator first
                if ':' in line:
                    parts = line.split(':', 1)
                elif '-' in line:
                    parts = line.split('-', 1)
                else:
                    continue
                
                if len(parts) >= 2:
                    course = parts[0].strip()
                    grade = parts[1].strip() if len(parts) > 1 else ''
                    
                    # Clean up course name - remove bullets, numbers, etc.
                    course = course.lstrip('•-*0123456789. ')
                    
                    # Skip if course name is empty or looks like a header
                    if course and course.lower() not in ['course', 'class', 'subject', 'grade', 'score', '']:
                        all_student_grades[current_student].append({
                            'course': course,
                            'grade': grade,
                            'percentage': self.extract_percentage(grade)
                        })
        
        return all_student_grades
    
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
            if 'percentage' in df.columns and df['percentage'].sum() > 0:
                avg_percentage = df[df['percentage'] > 0]['percentage'].mean()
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
        print("\nStarting Poway USD Grade Checker with AI Agent...")
        print(f"Checking grades for {len(self.students)} student(s)\n")
        
        all_grades = []
        
        try:
            # Create the task with careful credential handling
            # We'll use a two-phase approach: login first, then grades
            
            print("Phase 1: Logging into the portal...")
            login_task = f"""
            Navigate to this URL: {self.login_url}
            
            Find and fill the login form:
            1. Locate the username/email input field (might have id="Username" or similar)
            2. Type this username exactly: {self.username}
            3. Locate the password input field (might have id="Password" or similar)  
            4. Type the password character by character. The password has {len(self.password)} characters.
            5. Find and click the login/submit button
            
            After clicking login, wait for the page to load completely.
            Verify you are logged in by checking if the page has changed from the login page.
            
            If login fails, try again with the exact credentials provided.
            """
            
            # Create agent for login
            print("Launching browser agent for login...")
            agent = Agent(
                task=login_task,
                max_actions_per_step=20,
            )
            
            login_result = await agent.run()
            print(f"Login phase completed: {login_result[:200]}...")
            
            # Now extract grades
            print("\nPhase 2: Extracting grades for each student...")
            
            grades_task = """
            You are already logged into the student portal.
            Now visit each of these student grade URLs and extract their grades:
            
            """
            
            for student in self.students:
                grades_task += f"""
            Student: {student['name']}
            URL: {student['grade_url']}
            - Navigate to this URL
            - Find the grade table (usually contains course names and letter grades)
            - Extract all courses and their grades
            - Format as "Course Name: Grade" (one per line)
            
            """
            
            grades_task += """
            Return all results organized by student name.
            Make sure to get grades for ALL students listed above.
            """
            
            print("Extracting grades from portal...")
            agent = Agent(
                task=grades_task,
                max_actions_per_step=30,
            )
            
            result = await agent.run()
            
            print("\n" + "="*60)
            print("GRADES EXTRACTED:")
            print("="*60)
            print(result)
            print("="*60 + "\n")
            
            # Parse the results
            student_grades = self.parse_grades_result(result)
            
            # Create structured data for each student
            for student in self.students:
                student_name = student['name']
                grades = student_grades.get(student_name, [])
                
                all_grades.append({
                    'student': student_name,
                    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'courses': grades,
                    'error': None if grades else 'No grades found in output'
                })
            
            # Generate summary
            self.generate_summary(all_grades)
            
            # Save to CSV if enabled
            grade_settings = self.config.get('grade_checking', {})
            if grade_settings.get('save_csv', True):
                self.save_to_csv(all_grades)
            
        except Exception as e:
            print(f"Error during execution: {e}")
            import traceback
            traceback.print_exc()
        
        finally:
            print("\nGrade checking complete!")
    
    def save_to_csv(self, all_grades: List[Dict]) -> None:
        """Save grades to CSV files"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        grade_settings = self.config.get('grade_checking', {})
        csv_dir = Path(grade_settings.get('csv_directory', './grades'))
        
        # Create directory if it doesn't exist
        csv_dir.mkdir(exist_ok=True)
        
        for student_data in all_grades:
            if student_data.get('courses'):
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
    asyncio.run(main())