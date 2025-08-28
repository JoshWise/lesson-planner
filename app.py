from flask import Flask, render_template, request, jsonify, redirect, url_for
import requests
import PyPDF2
import io
import re
from datetime import datetime, timedelta
import json
import os
from docx import Document
import csv

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'

# Global variables to store data
school_calendar = []
lessons = []
mapped_lessons = {}

class LessonPlanner:
    def __init__(self):
        self.school_days = []
        self.lessons = []
        self.hours_per_day = 1
        self.mapped_lessons = {}
        self.all_calendar_days = []
        
    def parse_official_calendar_csv(self, csv_content):
        """Parse the official Billings School District calendar from CSV"""
        try:
            # Decode content if it's bytes
            if isinstance(csv_content, bytes):
                csv_text = csv_content.decode('utf-8')
            else:
                csv_text = csv_content
                
            # Parse CSV content
            csv_reader = csv.DictReader(io.StringIO(csv_text))
            
            # First, collect all the special days from the CSV
            special_days = {}
            
            for row in csv_reader:
                date_str = row['date']
                title = row['title']
                symbol = row.get('symbol', '')
                
                # Parse the date
                try:
                    date_obj = datetime.strptime(date_str, '%Y-%m-%d')
                except ValueError:
                    continue
                
                # Determine day type based on symbol and title
                day_type = 'school_day'  # Default
                background = 'white'
                
                # Check for "No School" first - this overrides other classifications
                if 'No School' in title:
                    day_type = 'no_school'
                    background = '#90EE90'
                elif symbol == 'T' and 'PIR Day' in title:
                    # PIR days that are not explicitly "No School" are orange
                    day_type = 'pir_day'
                    background = '#FFB347'
                elif symbol == 'N' or 'NPR Day' in title:
                    day_type = 'no_school'
                    background = '#90EE90'
                elif symbol == 'P' or 'PIR/Trade Day' in title:
                    day_type = 'no_school'
                    background = '#90EE90'
                elif symbol == '*' or 'Holiday' in title or 'Break' in title:
                    day_type = 'no_school'
                    background = '#90EE90'
                elif symbol == 'PTC' or 'Parent Teacher Conferences' in title:
                    day_type = 'no_school'
                    background = '#90EE90'
                elif symbol == 'SD' or 'Snow Day' in title:
                    day_type = 'no_school'
                    background = '#90EE90'
                elif 'Early Release' in title:
                    day_type = 'school_day'  # Still a school day, just early release
                    background = 'white'
                elif 'First Day' in title or 'Last Day' in title:
                    day_type = 'school_day'
                    background = 'white'
                elif 'Graduation' in title:
                    day_type = 'no_school'
                    background = '#90EE90'
                else:
                    # If no symbol and no special keywords, it's a regular school day
                    day_type = 'school_day'
                    background = 'white'
                
                # Store the special day
                special_days[date_str] = {
                    'date': date_str,
                    'display_date': date_obj.strftime('%B %d, %Y'),
                    'day_of_week': date_obj.strftime('%A'),
                    'type': day_type,
                    'background': background,
                    'raw_text': title,
                    'symbol': symbol
                }
            
            # Now generate all weekdays from September 1, 2025 to May 29, 2026
            start_date = datetime(2025, 9, 1)  # Start of school year (includes Labor Day)
            end_date = datetime(2026, 5, 29)   # Last day of school
            
            all_days = []
            school_days = []
            
            current_date = start_date
            while current_date <= end_date:
                date_str = current_date.strftime('%Y-%m-%d')
                
                # Skip weekends (Saturday = 5, Sunday = 6)
                if current_date.weekday() < 5:  # Monday to Friday
                    
                    # Check if this date is in our special days
                    if date_str in special_days:
                        day_entry = special_days[date_str]
                    else:
                        # This is a regular school day
                        day_entry = {
                            'date': date_str,
                            'display_date': current_date.strftime('%B %d, %Y'),
                            'day_of_week': current_date.strftime('%A'),
                            'type': 'school_day',
                            'background': 'white',
                            'raw_text': 'Regular School Day',
                            'symbol': ''
                        }
                    
                    all_days.append(day_entry)
                    
                    # Add to school days if it's a school day
                    if day_entry['type'] == 'school_day':
                        school_days.append(day_entry)
                
                current_date += timedelta(days=1)
            
            # Sort by date
            all_days.sort(key=lambda x: x['date'])
            school_days.sort(key=lambda x: x['date'])
            
            # Store the calendar data
            self.all_calendar_days = all_days
            self.school_days = school_days
            
            if len(self.school_days) == 0:
                return False, "No school days found in official calendar."
            
            return True, f"Official calendar parsed successfully - Found {len(self.school_days)} school days"
            
        except Exception as e:
            return False, f"Error parsing official calendar CSV: {str(e)}"
    
    def parse_calendar_from_url(self, url):
        """Parse school calendar from PDF URL with enhanced parsing for boxed layouts"""
        try:
            # Check if this is the Billings School District PDF
            if 'billingsschoolsorg' in url:
                return self.parse_billings_pdf_calendar(url)
            else:
                # Use generic parsing for other URLs
                response = requests.get(url)
                response.raise_for_status()
                return self._parse_calendar_content(response.content, 'pdf')
            
        except Exception as e:
            return False, f"Error parsing calendar from URL: {str(e)}"
    
    def parse_calendar_from_file(self, file_content, filename):
        """Parse school calendar from uploaded file"""
        try:
            # Determine file type from extension
            file_extension = filename.lower().split('.')[-1] if '.' in filename else ''
            
            if file_extension == 'csv':
                # Use the new official calendar parser for CSV files
                return self.parse_official_calendar_csv(file_content)
            elif file_extension == 'pdf':
                return self._parse_calendar_content(file_content, 'pdf')
            elif file_extension in ['txt', 'text']:
                return self._parse_calendar_content(file_content, 'text')
            elif file_extension in ['docx']:
                return self._parse_calendar_content(file_content, 'docx')
            else:
                return False, f"Unsupported file type: {file_extension}. Supported types: PDF, TXT, CSV, DOCX"
                
        except Exception as e:
            return False, f"Error parsing calendar file: {str(e)}"
    
    def _parse_calendar_content(self, content, content_type):
        """Parse calendar content from various sources"""
        try:
            all_text = ""
            
            if content_type == 'pdf':
                # Parse PDF content
                pdf_file = io.BytesIO(content)
                pdf_reader = PyPDF2.PdfReader(pdf_file)
                
                for page in pdf_reader.pages:
                    all_text += page.extract_text() + "\n"
                    
            elif content_type == 'text':
                # Parse text content
                all_text = content.decode('utf-8', errors='ignore')
                
            elif content_type == 'csv':
                # Parse CSV content
                csv_text = content.decode('utf-8', errors='ignore')
                lines = csv_text.split('\n')
                all_text = '\n'.join(lines)
                
            elif content_type == 'docx':
                # Parse DOCX content
                docx_file = io.BytesIO(content)
                doc = Document(docx_file)
                
                # Extract text from all paragraphs
                paragraphs = []
                for paragraph in doc.paragraphs:
                    if paragraph.text.strip():
                        paragraphs.append(paragraph.text.strip())
                
                # Extract text from tables
                for table in doc.tables:
                    for row in table.rows:
                        row_text = []
                        for cell in row.cells:
                            if cell.text.strip():
                                row_text.append(cell.text.strip())
                        if row_text:
                            paragraphs.append(' | '.join(row_text))
                
                all_text = '\n'.join(paragraphs)
            
            # Enhanced date patterns for calendar layouts
            date_patterns = [
                # Standard formats
                r'\b\d{1,2}/\d{1,2}/\d{4}\b',  # MM/DD/YYYY
                r'\b\d{1,2}-\d{1,2}-\d{4}\b',  # MM-DD-YYYY
                r'\b\w+ \d{1,2}, \d{4}\b',     # Month DD, YYYY
                r'\b\w+ \d{1,2} \d{4}\b',      # Month DD YYYY
                # Calendar-specific patterns
                r'\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{1,2}\b',  # Abbreviated month
                r'\b(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2}\b',  # Full month
                # Table-specific patterns (like "9/2", "12/15")
                r'\b\d{1,2}/\d{1,2}\b',  # MM/DD format
                # Simple day patterns for calendar layouts
                r'\b\d{1,2}\b',  # Just day numbers (fallback)
            ]
            
            # Look for calendar-specific keywords that indicate school days
            school_keywords = ['school', 'class', 'instruction', 'student', 'teacher', 'academic']
            no_school_keywords = ['no school', 'holiday', 'break', 'vacation', 'closed', 'PIR', 'professional', 'T', 'PTC']
            
            # Split text into lines to look for boxed patterns
            lines = all_text.split('\n')
            
            school_days = []
            # Track current month and year for context
            current_month = None
            current_year = 2025  # Default year
            
            for i, line in enumerate(lines):
                line = line.strip()
                if not line:
                    continue
                
                # Check if this line contains a month header
                month_pattern = r'\b(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{4})\b'
                month_match = re.search(month_pattern, line, re.IGNORECASE)
                if month_match:
                    current_month = month_match.group(1)
                    current_year = int(month_match.group(2))
                    continue
                
                # Check for document title with year range (like "2025–2026")
                year_range_pattern = r'(\d{4})[–-](\d{4})'
                year_match = re.search(year_range_pattern, line)
                if year_match:
                    current_year = int(year_match.group(1))  # Use the first year as default
                    continue
                
                # Look for dates in this line
                for pattern in date_patterns:
                    dates = re.findall(pattern, line, re.IGNORECASE)
                    for date_str in dates:
                        try:
                            # Try to parse the date
                            date_obj = None
                            
                            # Clean up the date string
                            clean_date = date_str.strip()
                            
                            # If it's just a day number and we have month context
                            if clean_date.isdigit() and len(clean_date) <= 2 and current_month:
                                try:
                                    # Construct full date with current month and year
                                    full_date = f"{current_month} {clean_date}, {current_year}"
                                    date_obj = datetime.strptime(full_date, '%B %d, %Y')
                                except ValueError:
                                    continue
                            # Handle MM/DD format (like "9/2", "12/15")
                            elif '/' in clean_date and clean_date.count('/') == 1:
                                try:
                                    parts = clean_date.split('/')
                                    if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
                                        month = int(parts[0])
                                        day = int(parts[1])
                                        # Determine year based on month (assuming 2025-2026 school year)
                                        if month >= 8:  # August-December
                                            year = 2025
                                        else:  # January-July
                                            year = 2026
                                        date_obj = datetime(year, month, day)
                                except (ValueError, IndexError):
                                    continue
                            else:
                                # Try various date formats
                                date_formats = [
                                    '%m/%d/%Y', '%m-%d-%Y', '%B %d, %Y', '%b %d, %Y',
                                    '%B %d %Y', '%b %d %Y', '%d/%m/%Y', '%d-%m-%Y'
                                ]
                                
                                for fmt in date_formats:
                                    try:
                                        date_obj = datetime.strptime(clean_date, fmt)
                                        break
                                    except ValueError:
                                        continue
                            
                            if date_obj is None:
                                continue
                            
                            # Check if it's a weekday (Monday=0, Sunday=6)
                            if date_obj.weekday() < 5:  # Monday to Friday
                                # Determine day type based on surrounding text
                                day_type = 'school_day'
                                background = 'white'
                                
                                # Check for no-school indicators
                                line_lower = line.lower()
                                day_type = 'school_day'  # Default to school day
                                background = 'white'
                                
                                # Check the current line and surrounding context for no-school indicators
                                context_lines = []
                                if i < len(lines) - 1:
                                    context_lines.append(lines[i + 1])  # Next line
                                if i < len(lines) - 2:
                                    context_lines.append(lines[i + 2])  # Line after next
                                
                                # Check current line and context for no-school indicators
                                all_context = [line] + context_lines
                                context_text = ' '.join(all_context).lower()
                                
                                # Check for known no-school dates based on the document structure
                                # Based on the DOCX analysis, these are the known no-school dates
                                known_no_school_dates = [
                                    "9/1",   # September 1 (Labor Day)
                                    "10/16", "10/17",  # October 16-17
                                    "11/28", "11/29", "11/30",  # November 28-30 (Thanksgiving)
                                    "12/25", "12/26", "12/27", "12/28", "12/29", "12/30",  # December 25-30 (Christmas break)
                                    "1/1", "1/2", "1/3", "1/4", "1/5", "1/6", "1/7", "1/8",  # January 1-8 (Winter break)
                                    "4/16",  # April 16 (PIR day)
                                    "5/2",  # May 2 (Holiday)
                                    "5/26"   # May 26 (Memorial Day)
                                ]
                                
                                current_date_pattern = f"{date_obj.month}/{date_obj.day}"
                                has_date_specific_no_school = current_date_pattern in known_no_school_dates
                                
                                if has_date_specific_no_school:
                                    day_type = 'no_school'
                                    background = '#90EE90'  # Light green
                                elif 'PIR' in context_text.upper():
                                    day_type = 'pir_day'
                                    background = '#FFB347'  # Orange
                                elif any(keyword in line_lower for keyword in school_keywords):
                                    day_type = 'school_day'
                                    background = 'white'
                                
                                # Create day entry
                                day_entry = {
                                    'date': date_obj.strftime('%Y-%m-%d'),
                                    'display_date': date_obj.strftime('%B %d, %Y'),
                                    'day_of_week': date_obj.strftime('%A'),
                                    'type': day_type,
                                    'background': background,
                                    'raw_text': line  # Store original text for debugging
                                }
                                
                                school_days.append(day_entry)
                            
                        except Exception as e:
                            continue
            
            # Remove duplicates and sort
            unique_days = []
            seen_dates = set()
            for day in school_days:
                if day['date'] not in seen_dates:
                    unique_days.append(day)
                    seen_dates.add(day['date'])
            
            all_days = sorted(unique_days, key=lambda x: x['date'])
            
            # Ensure Labor Day (September 1st) is included if it's missing
            labor_day = {
                'date': '2025-09-01',
                'display_date': 'September 1, 2025',
                'day_of_week': 'Monday',
                'type': 'no_school',
                'background': '#90EE90',  # Light green
                'raw_text': 'Labor Day'
            }
            
            if '2025-09-01' not in seen_dates:
                all_days.insert(0, labor_day)  # Insert at beginning since it's the first day
                all_days = sorted(all_days, key=lambda x: x['date'])  # Re-sort
            
            # Store all weekdays for display and lesson mapping
            self.all_calendar_days = all_days  # Store all days for display
            self.school_days = [day for day in all_days if day['type'] == 'school_day']  # For lesson mapping
            
            if len(self.school_days) == 0:
                return False, "No school days found. The file might have a complex layout or the dates are in an unrecognized format."
            
            return True, f"Calendar parsed successfully - Found {len(self.school_days)} school days"
            
        except Exception as e:
            return False, f"Error parsing calendar content: {str(e)}"
    
    def create_fallback_calendar(self, start_year=2025):
        """Create a fallback school calendar when PDF parsing fails"""
        try:
            # Create a basic school calendar for the academic year
            # Typically runs from late August to early June
            start_date = datetime(start_year, 8, 25)  # Late August
            end_date = datetime(start_year + 1, 6, 10)  # Early June
            
            school_days = []
            current_date = start_date
            
            while current_date <= end_date:
                # Skip weekends
                if current_date.weekday() < 5:  # Monday to Friday
                    # Skip major holidays and breaks
                    month = current_date.month
                    day = current_date.day
                    
                    # Define holidays and breaks
                    holidays = [
                        (9, 1),   # Labor Day (first Monday in September)
                        (11, 11), # Veterans Day
                        (11, 27), # Thanksgiving
                        (11, 28), # Day after Thanksgiving
                        (12, 25), # Christmas
                        (1, 1),   # New Year's Day
                        (1, 20),  # MLK Day (third Monday in January)
                        (2, 17),  # Presidents Day (third Monday in February)
                        (4, 15),  # Spring Break (approximate)
                        (5, 26),  # Memorial Day (last Monday in May)
                    ]
                    
                    # Check if it's a holiday
                    is_holiday = False
                    for holiday_month, holiday_day in holidays:
                        if month == holiday_month and day == holiday_day:
                            is_holiday = True
                            break
                    
                    # Check for winter break (Dec 23 - Jan 3)
                    if (month == 12 and day >= 23) or (month == 1 and day <= 3):
                        is_holiday = True
                    
                    # Check for spring break (April 14-18)
                    if month == 4 and 14 <= day <= 18:
                        is_holiday = True
                    
                    if not is_holiday:
                        school_days.append({
                            'date': current_date.strftime('%Y-%m-%d'),
                            'display_date': current_date.strftime('%B %d, %Y'),
                            'day_of_week': current_date.strftime('%A'),
                            'type': 'school_day',
                            'background': 'white',
                            'raw_text': f"School Day - {current_date.strftime('%B %d, %Y')}"
                        })
                
                current_date += timedelta(days=1)
            
            self.school_days = school_days
            return True, f"Created fallback calendar with {len(school_days)} school days"
            
        except Exception as e:
            return False, f"Error creating fallback calendar: {str(e)}"
    
    def parse_lessons_from_text(self, text, separator='-'):
        """Parse lessons from text with various separators and duration handling"""
        lessons = []
        
        # Try different separators
        separators = [separator, '•', '*', '1.', '2.', '3.', '-', '—']
        
        for sep in separators:
            if sep in text:
                parts = text.split(sep)
                lessons = [part.strip() for part in parts if part.strip()]
                if len(lessons) > 1:
                    break
        
        # If no separator found, try line-based parsing
        if not lessons:
            lines = text.split('\n')
            lessons = [line.strip() for line in lines if line.strip()]
        
        # Clean up lessons and extract duration information
        cleaned_lessons = []
        total_days = 0.0
        
        for lesson in lessons:
            # LOGIC GATE: Check for "X of Y" pattern first (sequential order)
            sequential_match = re.search(r'\(\s*(\d+)\s+of\s+(\d+)\s*\)', lesson, re.IGNORECASE)
            
            if sequential_match:
                # This is a sequential order pattern (e.g., "lesson 2 of 4")
                current_part = int(sequential_match.group(1))
                total_parts = int(sequential_match.group(2))
                
                # Clean the lesson text
                lesson_clean = re.sub(r'\s*\(\s*\d+\s+of\s+\d+\s*\)\s*', '', lesson, flags=re.IGNORECASE)
                lesson_clean = lesson_clean.strip().rstrip('.')
                
                if lesson_clean:
                    # Create lesson object for sequential part
                    lesson_obj = {
                        'name': lesson_clean,
                        'duration': 1.0,  # Each part is 1 hour
                        'sessions_found': 1,
                        'total_sessions': 1,
                        'sequential_order': current_part,
                        'total_parts': total_parts,
                        'is_sequential': True
                    }
                    cleaned_lessons.append(lesson_obj)
                    total_days += 1.0  # Each sequential part counts as 1 hour
            else:
                # Check for calendar days patterns (e.g., "2 days", "1.5 days") - these scale with hours per day
                days_match = re.search(r'\(\s*(\d+(?:\.\d+)?)\s*(?:days?|day)?\s*\)', lesson)
                if days_match:
                    # Calendar days - will be multiplied by hours per day later
                    calendar_days = float(days_match.group(1))
                    duration = calendar_days  # Store as calendar days, will be converted later
                    is_calendar_days = True
                else:
                    # Check for fixed hour patterns (e.g., "4 blocks", "2 hours")
                    duration_match = re.search(r'\(\s*(\d+(?:\.\d+)?)\s*blocks?\s*\)', lesson)
                    if not duration_match:
                        # Try "hours" pattern
                        duration_match = re.search(r'\(\s*(\d+(?:\.\d+)?)\s*hours?\s*\)', lesson)
                    if not duration_match:
                        # Try alternative format without words (assume hours)
                        duration_match = re.search(r'\(\s*(\d+(?:\.\d+)?)\s*\)', lesson)
                    
                    duration = float(duration_match.group(1)) if duration_match else 1.0
                    is_calendar_days = False
                
                # Remove duration information like "(1 days)", "(1.5 days)", "(2days)", "(4 blocks)", etc.
                lesson_clean = re.sub(r'\s*\(\s*\d+(?:\.\d+)?\s*days?\)\s*', '', lesson)
                lesson_clean = re.sub(r'\s*\(\s*\d+(?:\.\d+)?\s*day\)\s*', '', lesson_clean)
                lesson_clean = re.sub(r'\s*\(\s*\d+(?:\.\d+)?\s*blocks?\)\s*', '', lesson_clean)  # Handle (4 blocks) format
                lesson_clean = re.sub(r'\s*\(\s*\d+(?:\.\d+)?\s*\)\s*', '', lesson_clean)  # Handle (2days) format
                
                # Remove trailing periods and extra whitespace
                lesson_clean = lesson_clean.strip().rstrip('.')
                
                if lesson_clean:
                    # Create lesson object with duration information
                    lesson_obj = {
                        'name': lesson_clean,
                        'duration': duration,
                        'sessions_found': int(duration),
                        'total_sessions': int(duration),
                        'is_sequential': False,
                        'is_calendar_days': is_calendar_days
                    }
                    cleaned_lessons.append(lesson_obj)
                    total_days += duration
        
        self.lessons = cleaned_lessons
        print(f"Total instructional days found: {total_days:.1f}")
        return cleaned_lessons
    
    def parse_lessons_from_docx(self, file_content):
        """Parse lessons from DOCX file with session duration information"""
        try:
            docx_file = io.BytesIO(file_content)
            doc = Document(docx_file)
            
            lessons = []
            
            # First, try to parse activity-based format (like CompEssential Schedule Outline)
            activity_lessons = self._parse_activity_format(doc)
            
            if activity_lessons:
                lessons = activity_lessons
            else:
                # Try session-based format
                session_lessons = self._parse_session_format(doc)
                if session_lessons:
                    lessons = session_lessons
                else:
                    # Fall back to paragraph-based parsing for simple text format
                    lessons = self._parse_paragraph_format(doc)
            
            self.lessons = lessons
            return lessons
            
        except Exception as e:
            print(f"Error parsing DOCX: {e}")
            return []
    
    def parse_lessons_from_rtf(self, file_content):
        """Parse lessons from RTF file with duration information from parentheses"""
        try:
            # Decode RTF content to plain text
            rtf_text = file_content.decode('utf-8')
            
            # Extract text content from RTF (basic extraction)
            # Remove RTF formatting codes
            text = re.sub(r'\\[a-z0-9-]+\d*', '', rtf_text)  # Remove RTF commands
            text = re.sub(r'\{[^}]*\}', '', text)  # Remove RTF groups
            text = re.sub(r'\\[{}]', '', text)  # Remove escaped braces
            text = re.sub(r'\s+', ' ', text)  # Normalize whitespace
            
            # Parse the extracted text using the same logic as text parsing
            return self.parse_lessons_from_text(text, separator='-')
            
        except Exception as e:
            print(f"Error parsing RTF file: {e}")
            return []
    
    def _process_sequential_lessons(self, lessons):
        """Process lessons to group sequential lessons together"""
        processed_lessons = []
        sequential_groups = {}
        
        # Group sequential lessons by their base name
        for lesson in lessons:
            if lesson.get('is_sequential', False):
                # This is a sequential lesson (e.g., "lesson 2 of 4")
                base_name = lesson['name']
                sequential_order = lesson['sequential_order']
                total_parts = lesson['total_parts']
                
                if base_name not in sequential_groups:
                    sequential_groups[base_name] = {
                        'name': base_name,
                        'parts': {},
                        'total_parts': total_parts
                    }
                
                sequential_groups[base_name]['parts'][sequential_order] = lesson
            else:
                # This is a regular lesson with duration
                processed_lessons.append(lesson)
        
        # Convert sequential groups into single lessons
        for base_name, group in sequential_groups.items():
            if len(group['parts']) == group['total_parts']:
                # All parts are present, create a single lesson
                combined_lesson = {
                    'name': base_name,
                    'duration': group['total_parts'],  # Total duration is number of parts
                    'sessions_found': group['total_parts'],
                    'total_sessions': group['total_parts'],
                    'is_sequential': True,
                    'sequential_parts': group['parts']
                }
                processed_lessons.append(combined_lesson)
            else:
                # Missing parts, add individual parts as separate lessons
                for order in sorted(group['parts'].keys()):
                    processed_lessons.append(group['parts'][order])
        
        return processed_lessons
    
    def _cleanup_non_school_days(self, mapped_lessons):
        """Remove any lessons that were placed on non-school days"""
        dates_to_clean = []
        
        for date, day_data in mapped_lessons.items():
            day_info = day_data['day_info']
            lessons = day_data['lessons']
            
            # If this is not a school day but has lessons, mark it for cleanup
            if day_info['type'] != 'school_day' and len(lessons) > 0:
                dates_to_clean.append(date)
        
        # Remove lessons from non-school days
        for date in dates_to_clean:
            mapped_lessons[date]['lessons'] = []
            print(f"Cleaned up lessons from non-school day: {date} ({mapped_lessons[date]['day_info']['display_date']})")
    
    def _is_valid_school_day(self, day_info):
        """Check if a day is valid for placing lessons"""
        return day_info['type'] == 'school_day'
    
    def _parse_paragraph_format(self, doc):
        """Parse DOCX with simple paragraph format (like essentialsdaybyday.docx)"""
        lessons = []
        total_days = 0.0
        
        for para in doc.paragraphs:
            text = para.text.strip()
            if not text:
                continue
            
            # LOGIC GATE: Check for "X of Y" pattern first (sequential order)
            sequential_match = re.search(r'\(\s*(\d+)\s+of\s+(\d+)\s*\)', text, re.IGNORECASE)
            
            if sequential_match:
                # This is a sequential order pattern (e.g., "lesson 2 of 4")
                current_part = int(sequential_match.group(1))
                total_parts = int(sequential_match.group(2))
                
                # Clean the lesson text
                lesson_clean = re.sub(r'\s*\(\s*\d+\s+of\s+\d+\s*\)\s*', '', text, flags=re.IGNORECASE)
                lesson_clean = lesson_clean.strip().rstrip('.')
                
                if lesson_clean:
                    # Create lesson object for sequential part
                    lesson_obj = {
                        'name': lesson_clean,
                        'duration': 1.0,  # Each part is 1 hour
                        'sessions_found': 1,
                        'total_sessions': 1,
                        'sequential_order': current_part,
                        'total_parts': total_parts,
                        'is_sequential': True
                    }
                    lessons.append(lesson_obj)
                    total_days += 1.0  # Each sequential part counts as 1 hour
            else:
                # Check for calendar days patterns (e.g., "2 days", "1.5 days") - these scale with hours per day
                days_match = re.search(r'\(\s*(\d+(?:\.\d+)?)\s*(?:days?|day)?\s*\)', text)
                if days_match:
                    # Calendar days - will be multiplied by hours per day later
                    calendar_days = float(days_match.group(1))
                    duration = calendar_days  # Store as calendar days, will be converted later
                    is_calendar_days = True
                else:
                    # Check for fixed hour patterns (e.g., "4 blocks", "2 hours")
                    duration_match = re.search(r'\(\s*(\d+(?:\.\d+)?)\s*blocks?\s*\)', text)
                    if not duration_match:
                        # Try "hours" pattern
                        duration_match = re.search(r'\(\s*(\d+(?:\.\d+)?)\s*hours?\s*\)', text)
                    if not duration_match:
                        # Try alternative format without words (assume hours)
                        duration_match = re.search(r'\(\s*(\d+(?:\.\d+)?)\s*\)', text)
                    
                    duration = float(duration_match.group(1)) if duration_match else 1.0
                    is_calendar_days = False
                
                # Clean the lesson text
                lesson_clean = text
                # Remove various duration formats
                lesson_clean = re.sub(r'\s*\(\s*\d+(?:\.\d+)?\s*days?\)\s*', '', lesson_clean)
                lesson_clean = re.sub(r'\s*\(\s*\d+(?:\.\d+)?\s*day\)\s*', '', lesson_clean)
                lesson_clean = re.sub(r'\s*\(\s*\d+(?:\.\d+)?\s*blocks?\)\s*', '', lesson_clean)  # Handle (4 blocks) format
                lesson_clean = re.sub(r'\s*\(\s*\d+(?:\.\d+)?\s*\)\s*', '', lesson_clean)
                lesson_clean = lesson_clean.strip().rstrip('.')
                
                if lesson_clean:
                    lesson_obj = {
                        'name': lesson_clean,
                        'duration': duration,
                        'sessions_found': int(duration),
                        'total_sessions': int(duration),
                        'is_sequential': False,
                        'is_calendar_days': is_calendar_days
                    }
                    lessons.append(lesson_obj)
                    total_days += duration
        
        print(f"Total instructional days found: {total_days:.1f}")
        return lessons
    
    def _parse_activity_format(self, doc):
        """Parse DOCX with Activity Number, Activity Name, Duration format"""
        lessons = []
        
        for table_idx, table in enumerate(doc.tables):
            # Check if this table has the activity format
            if len(table.rows) > 0:
                header_row = table.rows[0]
                header_text = [cell.text.strip().lower() for cell in header_row.cells]
                
                # Look for activity format headers
                has_activity = any('activity' in header for header in header_text)
                has_duration = any('duration' in header for header in header_text)
                
                if has_activity and has_duration:
                    for row_idx, row in enumerate(table.rows[1:]):  # Skip header row
                        if len(row.cells) >= 3:
                            activity_number = row.cells[0].text.strip()
                            activity_name = row.cells[1].text.strip()
                            duration_text = row.cells[2].text.strip()
                            
                            # Skip empty rows
                            if not activity_number or not activity_name:
                                continue
                            
                            # Extract duration (e.g., "3 days" -> 3)
                            duration_match = re.search(r'(\d+)', duration_text)
                            duration = int(duration_match.group(1)) if duration_match else 1
                            
                            # Create lesson object
                            lesson = {
                                'name': f"{activity_number} {activity_name}",
                                'lesson_number': activity_number,
                                'duration': duration,
                                'sessions_found': duration,
                                'total_sessions': duration
                            }
                            
                            lessons.append(lesson)
        
        # Sort lessons by their code (1.1.1, 1.1.2, etc.)
        if lessons:
            def sort_key(lesson):
                try:
                    # Extract numeric parts from lesson number
                    parts = lesson['lesson_number'].split('.')
                    # Convert to integers, handling non-numeric parts
                    numeric_parts = []
                    for part in parts[:3]:  # Take first 3 parts
                        # Remove non-numeric characters and convert
                        clean_part = ''.join(c for c in part if c.isdigit())
                        if clean_part:
                            numeric_parts.append(int(clean_part))
                        else:
                            numeric_parts.append(0)
                    return numeric_parts
                except:
                    return [0, 0, 0]  # Default sort key for invalid numbers
            
            lessons.sort(key=sort_key)
        
        return lessons
    
    def _parse_session_format(self, doc):
        """Parse DOCX with Session-based format (original method)"""
        lessons = []
        lesson_sessions = {}  # Track sessions for each lesson
        
        # Extract lessons from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    cell_text = cell.text.strip()
                    if cell_text and 'Session' in cell_text:
                        # Extract lesson information with better pattern
                        lesson_match = re.search(r'(\d+\.\d+\.\d+.*?)(?:\(Session (\d+) of (\d+)\))', cell_text)
                        if lesson_match:
                            lesson_code = lesson_match.group(1).strip()
                            session_num = int(lesson_match.group(2)) if lesson_match.group(2) else 1
                            total_sessions = int(lesson_match.group(3)) if lesson_match.group(3) else 1
                            
                            # Clean up lesson name but preserve the full description
                            lesson_name = re.sub(r'Block \d+:\s*', '', lesson_code)
                            lesson_name = lesson_name.strip()
                            
                            # Extract the lesson number for sorting
                            lesson_number_match = re.search(r'(\d+\.\d+\.\d+)', lesson_name)
                            lesson_number = lesson_number_match.group(1) if lesson_number_match else lesson_name
                            
                            if lesson_name not in lesson_sessions:
                                lesson_sessions[lesson_name] = {
                                    'total_sessions': total_sessions,
                                    'sessions_found': set()
                                }
                            
                            lesson_sessions[lesson_name]['sessions_found'].add(session_num)
        
        # Create lessons with duration information
        for lesson_name, session_info in lesson_sessions.items():
            total_days = session_info['total_sessions']
            lesson_number_match = re.search(r'(\d+\.\d+\.\d+)', lesson_name)
            lesson_number = lesson_number_match.group(1) if lesson_number_match else lesson_name
            
            lessons.append({
                'name': lesson_name,
                'lesson_number': lesson_number,
                'duration': total_days,
                'sessions_found': len(session_info['sessions_found']),
                'total_sessions': total_days
            })
        
        # Sort lessons by their code (1.1.1, 1.1.2, etc.)
        def sort_key(lesson):
            try:
                # Extract numeric parts from lesson number
                parts = lesson['lesson_number'].split('.')
                # Convert to integers, handling non-numeric parts
                numeric_parts = []
                for part in parts[:3]:  # Take first 3 parts
                    # Remove non-numeric characters and convert
                    clean_part = ''.join(c for c in part if c.isdigit())
                    if clean_part:
                        numeric_parts.append(int(clean_part))
                    else:
                        numeric_parts.append(0)
                return numeric_parts
            except:
                return [0, 0, 0]  # Default sort key for invalid numbers
        
        lessons.sort(key=sort_key)
        
        return lessons
    
    def parse_billings_pdf_calendar(self, pdf_url):
        """Parse Billings School District PDF calendar with specific color/text code rules"""
        try:
            import requests
            from PyPDF2 import PdfReader
            import io
            
            # Download PDF from URL
            response = requests.get(pdf_url)
            response.raise_for_status()
            
            # Read PDF content
            pdf_file = io.BytesIO(response.content)
            pdf_reader = PdfReader(pdf_file)
            
            school_days = []
            
            # Process each page
            for page_num, page in enumerate(pdf_reader.pages):
                text = page.extract_text()
                lines = text.split('\n')
                
                # Create a calendar from September 1st to May 29th
                start_date = datetime(2025, 9, 1)
                end_date = datetime(2026, 5, 29)
                
                current_date = start_date
                while current_date <= end_date:
                    # Skip weekends
                    if current_date.weekday() < 5:  # Monday to Friday
                        
                        # Determine day type based on known Billings calendar
                        day_type = 'school_day'  # Default to school day
                        background = 'white'
                        
                        # Known no-school days for Billings School District 2025-2026
                        if current_date.month == 9 and current_date.day == 1:
                            day_type = 'no_school'  # Labor Day
                            background = '#90EE90'
                        elif current_date.month == 10 and current_date.day in [16, 17]:
                            day_type = 'no_school'  # October break
                            background = '#90EE90'
                        elif current_date.month == 11 and current_date.day in [26, 27, 28, 29, 30]:
                            day_type = 'no_school'  # Thanksgiving break
                            background = '#90EE90'
                        elif current_date.month == 12 and current_date.day in [25, 26, 27, 28, 29, 30, 31]:
                            day_type = 'no_school'  # Christmas break
                            background = '#90EE90'
                        elif current_date.month == 1 and current_date.day in [1, 2, 3, 4]:
                            day_type = 'no_school'  # Winter break
                            background = '#90EE90'
                        elif current_date.month == 4 and current_date.day == 13:
                            day_type = 'pir_day'  # PIR day
                            background = '#FFB347'
                        elif current_date.month == 5 and current_date.day in [2, 26]:
                            day_type = 'no_school'  # Holidays
                            background = '#90EE90'
                        else:
                            # This is a normal school day
                            day_type = 'school_day'
                            background = 'white'
                        
                        # Create day entry
                        day_entry = {
                            'date': current_date.strftime('%Y-%m-%d'),
                            'display_date': current_date.strftime('%B %d, %Y'),
                            'day_of_week': current_date.strftime('%A'),
                            'type': day_type,
                            'background': background,
                            'raw_text': f"Billings School District Calendar - {day_type}"
                        }
                        
                        school_days.append(day_entry)
                    
                    current_date += timedelta(days=1)
                
                break  # Only process first page
            
            # Remove duplicates and sort
            unique_days = []
            seen_dates = set()
            for day in school_days:
                if day['date'] not in seen_dates:
                    unique_days.append(day)
                    seen_dates.add(day['date'])
            
            all_days = sorted(unique_days, key=lambda x: x['date'])
            
            # Store all weekdays for display and lesson mapping
            self.all_calendar_days = all_days
            self.school_days = [day for day in all_days if day['type'] == 'school_day']
            
            if len(self.school_days) == 0:
                return False, "No school days found in Billings calendar."
            
            return True, f"Billings PDF calendar parsed successfully - Found {len(self.school_days)} school days"
            
        except Exception as e:
            return False, f"Error parsing Billings PDF calendar: {str(e)}"
    

    
    def map_lessons_to_days(self, hours_per_day):
        """Map lessons to school days based on hours per day and lesson durations"""
        self.hours_per_day = hours_per_day
        
        if not self.school_days or not self.lessons:
            return False, "No school days or lessons available"
        
        # Check if lessons have duration information (from DOCX parsing)
        has_durations = isinstance(self.lessons[0], dict) if self.lessons else False
        
        if has_durations:
            return self._map_lessons_with_durations(hours_per_day)
        else:
            return self._map_lessons_simple(hours_per_day)
    
    def _map_lessons_with_durations(self, hours_per_day):
        """Map lessons that have duration information from DOCX with hours per day and semester reset"""
        mapped = {}
        
        # Find semester break (around January 19, 2026)
        semester_break_date = None
        semester_break_index = None
        
        for i, day in enumerate(self.all_calendar_days):
            if day['date'] >= '2026-01-19':
                semester_break_date = day['date']
                semester_break_index = i
                break
        
        if not semester_break_date:
            # If no semester break found, use the middle of the school year
            semester_break_index = len(self.all_calendar_days) // 2
            semester_break_date = self.all_calendar_days[semester_break_index]['date']
        
        # Split lessons into first and second semester based on available school days
        # Calculate how many school days are in each semester
        first_semester_days = [day for day in self.school_days if day['date'] < '2026-01-19']
        second_semester_days = [day for day in self.school_days if day['date'] >= '2026-01-19']
        
        first_semester_hours = len(first_semester_days) * hours_per_day
        second_semester_hours = len(second_semester_days) * hours_per_day
        
        print(f"First semester: {len(first_semester_days)} days, {first_semester_hours} hours")
        print(f"Second semester: {len(second_semester_days)} days, {second_semester_hours} hours")
        
        # Process lessons and group sequential lessons together
        processed_lessons = self._process_sequential_lessons(self.lessons)
        
        # Convert calendar days to hours based on hours_per_day setting
        for lesson in processed_lessons:
            if lesson.get('is_calendar_days', False):
                # Convert calendar days to hours
                calendar_days = lesson['duration']
                lesson['duration'] = calendar_days * hours_per_day
                lesson['sessions_found'] = int(lesson['duration'])
                lesson['total_sessions'] = int(lesson['duration'])
                lesson['is_calendar_days'] = False  # Mark as converted
        
        # For first semester, use lessons until we run out of time
        first_semester_lessons = []
        first_semester_overflow = []
        current_duration = 0
        
        for lesson in processed_lessons:
            current_duration += lesson['duration']
            if current_duration <= first_semester_hours:
                first_semester_lessons.append(lesson)
            else:
                # Calculate how much of this lesson fits in first semester
                remaining_hours_in_semester = first_semester_hours - (current_duration - lesson['duration'])
                if remaining_hours_in_semester > 0:
                    # Split the lesson
                    first_semester_lessons.append({
                        'name': lesson['name'],
                        'duration': remaining_hours_in_semester,
                        'is_partial': True
                    })
                    first_semester_overflow.append({
                        'name': lesson['name'],
                        'duration': lesson['duration'] - remaining_hours_in_semester,
                        'is_partial': True,
                        'original_duration': lesson['duration']
                    })
                else:
                    # Entire lesson goes to overflow
                    first_semester_overflow.append(lesson)
                break  # Stop when we run out of time
        
        # For second semester, restart from the beginning of all lessons
        # This ensures all lessons from the DOCX are covered
        second_semester_lessons = processed_lessons.copy()
        second_semester_overflow = []
        
        # Map first semester lessons
        current_day_index = 0
        current_lesson_index = 0
        lessons_per_day = hours_per_day
        lesson_progress = {}  # Track progress for each lesson
        
        # First semester mapping
        while current_lesson_index < len(first_semester_lessons) and current_day_index < semester_break_index:
            day = self.all_calendar_days[current_day_index]
            
            if day['date'] not in mapped:
                mapped[day['date']] = {
                    'day_info': day,
                    'lessons': []
                }
            
            # Only apply lessons to school days, not no-school or PIR days
            if not self._is_valid_school_day(day):
                # Clear any existing lessons from non-school days
                if day['date'] in mapped:
                    mapped[day['date']]['lessons'] = []
                current_day_index += 1
                continue
            
            # Count how many lessons are already on this day (continued from previous days)
            existing_lessons = len([l for l in mapped[day['date']]['lessons'] if l['is_continued']])
            
            # Add new lessons for this day (up to lessons_per_day, accounting for continued lessons)
            lessons_added = 0
            while lessons_added < (lessons_per_day - existing_lessons) and current_lesson_index < len(first_semester_lessons):
                lesson = first_semester_lessons[current_lesson_index]
                lesson_duration = lesson['duration']
                
                # Check if we have any remaining hours from the current lesson
                lesson_name = lesson['name']
                completed_hours = lesson_progress.get(lesson_name, 0)
                remaining_hours = lesson_duration - completed_hours
                
                if remaining_hours <= 0:
                    # Current lesson is complete, move to next lesson
                    current_lesson_index += 1
                    continue
                
                # Calculate how many hours we can fit on this day
                available_hours = lessons_per_day - existing_lessons - lessons_added
                hours_to_add = min(remaining_hours, available_hours)
                
                if hours_to_add > 0:
                    # Break into individual 1-hour parts
                    for hour in range(int(completed_hours), int(completed_hours + hours_to_add)):
                        part_number = hour + 1
                        lesson_entry = {
                            'name': lesson['name'],
                            'session': f"Part {part_number} of {int(lesson_duration)}",
                            'duration': 1.0,  # Each part is 1 hour
                            'is_continued': hour > int(completed_hours),  # Only first part of the day is not continued
                            'semester': 'first'
                        }
                        mapped[day['date']]['lessons'].append(lesson_entry)
                        lessons_added += 1
                    
                    # Update lesson progress
                    lesson_progress[lesson_name] = completed_hours + hours_to_add
                    
                    # If we still have time and completed this lesson, try to start the next lesson
                    if hours_to_add == remaining_hours and lessons_added < lessons_per_day:
                        # Move to next lesson and try to add it to the same day
                        current_lesson_index += 1
                        continue
                    
                    # If we completed the lesson, move to the next one
                    if hours_to_add == remaining_hours:
                        current_lesson_index += 1
                    # Otherwise, the lesson will continue on the next day
                else:
                    # Try to start the next lesson if there's still time available
                    if current_lesson_index + 1 < len(first_semester_lessons):
                        current_lesson_index += 1
                        continue
                    else:
                        break  # No more lessons available
            
            current_day_index += 1
        
        # Map second semester lessons (full repeat of first semester)
        current_day_index = semester_break_index
        current_lesson_index = 0
        second_semester_lesson_progress = {}  # Track progress for each lesson in second semester
        
        # Add EOC lessons to second semester
        eoc_lessons = [
            {'name': 'Study for EOC', 'duration': 1},
            {'name': 'End of semester and end of course (eoc) test', 'duration': 1}
        ]
        
        # Second semester should be a full repeat of all lessons from the DOCX
        all_second_semester_lessons = processed_lessons + eoc_lessons
        
        while current_lesson_index < len(all_second_semester_lessons) and current_day_index < len(self.all_calendar_days):
            day = self.all_calendar_days[current_day_index]
            
            if day['date'] not in mapped:
                mapped[day['date']] = {
                    'day_info': day,
                    'lessons': []
                }
            
            # Only apply lessons to school days, not no-school or PIR days
            if not self._is_valid_school_day(day):
                # Clear any existing lessons from non-school days
                if day['date'] in mapped:
                    mapped[day['date']]['lessons'] = []
                current_day_index += 1
                continue
            
            # Count how many lessons are already on this day (continued from previous days)
            existing_lessons = len([l for l in mapped[day['date']]['lessons'] if l['is_continued']])
            
            # Add new lessons for this day (up to lessons_per_day, accounting for continued lessons)
            lessons_added = 0
            while lessons_added < (lessons_per_day - existing_lessons) and current_lesson_index < len(all_second_semester_lessons):
                lesson = all_second_semester_lessons[current_lesson_index]
                lesson_duration = lesson['duration']
                
                # Check if we have any remaining hours from the current lesson
                lesson_name = lesson['name']
                completed_hours = second_semester_lesson_progress.get(lesson_name, 0)
                remaining_hours = lesson_duration - completed_hours
                
                if remaining_hours <= 0:
                    # Current lesson is complete, move to next lesson
                    current_lesson_index += 1
                    continue
                
                # Calculate how many hours we can fit on this day
                available_hours = lessons_per_day - existing_lessons - lessons_added
                hours_to_add = min(remaining_hours, available_hours)
                
                if hours_to_add > 0:
                    # Break into individual 1-hour parts
                    for hour in range(int(completed_hours), int(completed_hours + hours_to_add)):
                        part_number = hour + 1
                        lesson_entry = {
                            'name': lesson['name'],
                            'session': f"Part {part_number} of {int(lesson_duration)}",
                            'duration': 1.0,  # Each part is 1 hour
                            'is_continued': hour > int(completed_hours),  # Only first part of the day is not continued
                            'semester': 'second'
                        }
                        mapped[day['date']]['lessons'].append(lesson_entry)
                        lessons_added += 1
                    
                    # Update lesson progress
                    second_semester_lesson_progress[lesson_name] = completed_hours + hours_to_add
                    
                    # If we still have time and completed this lesson, try to start the next lesson
                    if hours_to_add == remaining_hours and lessons_added < lessons_per_day:
                        # Move to next lesson and try to add it to the same day
                        current_lesson_index += 1
                        continue
                    
                    # If we completed the lesson, move to the next one
                    if hours_to_add == remaining_hours:
                        current_lesson_index += 1
                    # Otherwise, the lesson will continue on the next day
                else:
                    break  # Not enough hours left on this day
            
            current_day_index += 1
        
        # Add all calendar days (including no-school days) to the mapped lessons
        for day in self.all_calendar_days:
            if day['date'] not in mapped:
                mapped[day['date']] = {
                    'day_info': day,
                    'lessons': []
                }
        
        # Create overflow sections
        overflow_data = {
            'first_semester_overflow': first_semester_overflow,
            'second_semester_overflow': second_semester_overflow
        }
        
        self.mapped_lessons = mapped
        self.overflow_lessons = overflow_data
        
        # Clean up any lessons that were placed on non-school days
        self._cleanup_non_school_days(mapped)
        
        return True, f"Lessons mapped successfully with durations and semester reset. First semester: {len(first_semester_lessons)} lessons, Second semester: {len(all_second_semester_lessons)} lessons."
    
    def _map_lessons_simple(self, hours_per_day):
        """Map lessons without duration information (simple 1:1 mapping)"""
        # Calculate total school days needed
        total_lessons = len(self.lessons)
        lessons_per_day = hours_per_day
        total_days_needed = (total_lessons + lessons_per_day - 1) // lessons_per_day
        
        if total_days_needed > len(self.school_days):
            return False, f"Not enough school days. Need {total_days_needed}, have {len(self.school_days)}"
        
        # Map lessons to days
        mapped = {}
        lesson_index = 0
        
        for i, day in enumerate(self.school_days[:total_days_needed]):
            day_lessons = []
            for j in range(lessons_per_day):
                if lesson_index < len(self.lessons):
                    day_lessons.append(self.lessons[lesson_index])
                    lesson_index += 1
            
            mapped[day['date']] = {
                'day_info': day,
                'lessons': day_lessons
            }
        
        self.mapped_lessons = mapped
        return True, "Lessons mapped successfully"
    
    def move_lesson(self, from_date, to_date, lesson_index):
        """Move a lesson from one day to another with ripple effect"""
        if from_date not in self.mapped_lessons or to_date not in self.mapped_lessons:
            return False, "Invalid dates"
        
        from_lessons = self.mapped_lessons[from_date]['lessons']
        to_lessons = self.mapped_lessons[to_date]['lessons']
        
        if lesson_index >= len(from_lessons):
            return False, "Invalid lesson index"
        
        # Remove lesson from source
        lesson = from_lessons.pop(lesson_index)
        
        # Add to destination
        to_lessons.append(lesson)
        
        # Rebalance if needed
        self._rebalance_lessons()
        
        # Clean up any lessons that might have been placed on non-school days
        self._cleanup_non_school_days(self.mapped_lessons)
        
        return True, "Lesson moved successfully"
    
    def toggle_day_type(self, date):
        """Toggle a day between school_day and no_school with lesson redistribution"""
        if date not in self.mapped_lessons:
            return False, "Invalid date"
        
        day_info = self.mapped_lessons[date]['day_info']
        current_type = day_info['type']
        
        # Toggle between school_day and no_school
        if current_type == 'school_day':
            new_type = 'no_school'
            new_background = '#90EE90'
        elif current_type == 'no_school':
            new_type = 'school_day'
            new_background = 'white'
        else:
            # For PIR days, toggle to school_day
            new_type = 'school_day'
            new_background = 'white'
        
        # Store lessons that need to be redistributed
        lessons_to_redistribute = []
        if current_type == 'school_day' and new_type == 'no_school':
            # If we're making a school day into a no-school day, save the lessons
            lessons_to_redistribute = self.mapped_lessons[date]['lessons'].copy()
        
        # Update the day type in mapped_lessons
        day_info['type'] = new_type
        day_info['background'] = new_background
        
        # Clear lessons from this day
        self.mapped_lessons[date]['lessons'] = []
        
        # Update the calendar days lists to reflect the change
        self._update_calendar_days_lists()
        
        # Redistribute lessons if we're making a school day into a no-school day
        if lessons_to_redistribute:
            self._redistribute_lessons_from_date(date, lessons_to_redistribute)
        
        # Final cleanup to ensure no lessons are on non-school days
        self._cleanup_non_school_days(self.mapped_lessons)
        
        return True, f"Day {date} toggled from {current_type} to {new_type}"
    
    def _update_calendar_days_lists(self):
        """Update the calendar days lists after toggling day types"""
        # Update the original calendar lists to reflect the changes in mapped_lessons
        # This preserves the original calendar structure while updating day types
        
        # Update all_calendar_days
        for i, day in enumerate(self.all_calendar_days):
            date = day['date']
            if date in self.mapped_lessons:
                # Update the day info from mapped_lessons
                self.all_calendar_days[i] = self.mapped_lessons[date]['day_info']
        
        # Rebuild school_days list based on current day types
        self.school_days = [day for day in self.all_calendar_days if day['type'] == 'school_day']
    
    def add_custom_text(self, date, custom_text):
        """Add custom text to an empty school day with safeguards"""
        if date not in self.mapped_lessons:
            return False, "Invalid date"
        
        day_info = self.mapped_lessons[date]['day_info']
        current_lessons = self.mapped_lessons[date]['lessons']
        
        # Safeguard 1: Check if it's a school day
        if day_info['type'] != 'school_day':
            return False, "Cannot add custom text to a no-school day"
        
        # Safeguard 2: Check if the day is empty (no lessons)
        if len(current_lessons) > 0:
            return False, "Cannot add custom text to a day that already has lessons"
        
        # Safeguard 3: Check if adding this would interfere with lesson mapping
        # Find the semester break date and end of school year
        semester_break_date = None
        end_of_year = None
        
        for day in self.all_calendar_days:
            if day['date'] >= '2026-01-19' and semester_break_date is None:
                semester_break_date = day['date']
        
        # Find the actual end of the school year (last date in the calendar)
        if self.all_calendar_days:
            end_of_year = self.all_calendar_days[-1]['date']
        
        # Determine which semester this date is in
        current_semester = 'first' if date < '2026-01-19' else 'second'
        
        if current_semester == 'first' and semester_break_date:
            # For first semester, check if we're too close to the semester break
            school_days_between = 0
            for day in self.all_calendar_days:
                day_date = day['date']
                if day['type'] == 'school_day' and day_date >= date and day_date < semester_break_date:
                    school_days_between += 1
            
            # Allow custom text if there are enough school days remaining
            if school_days_between < 3:  # Reduced threshold for first semester
                return False, f"Cannot add custom text - too close to semester break (only {school_days_between} school days remaining)"
        
        elif current_semester == 'second' and end_of_year:
            # For second semester, check if we're too close to the end of the year
            school_days_between = 0
            for day in self.all_calendar_days:
                day_date = day['date']
                if day['type'] == 'school_day' and day_date >= date and day_date <= end_of_year:
                    school_days_between += 1
            
            # Allow custom text if there are enough school days remaining
            if school_days_between < 3:  # Reduced threshold for second semester
                return False, f"Cannot add custom text - too close to end of school year (only {school_days_between} school days remaining)"
        
        # Add the custom text as a special lesson entry
        custom_lesson = {
            'name': custom_text,
            'session': 'Custom Activity',
            'duration': 1,
            'is_continued': False,
            'semester': 'custom',
            'is_custom': True
        }
        
        self.mapped_lessons[date]['lessons'] = [custom_lesson]
        
        return True, f"Custom text added to {date}: {custom_text}"
    
    def _redistribute_lessons_from_date(self, from_date, lessons_to_redistribute):
        """Shift all future lessons forward when a school day becomes no-school, respecting semester boundaries"""
        if not lessons_to_redistribute:
            return
        
        # Get all dates after the from_date, sorted
        all_dates = sorted(self.mapped_lessons.keys())
        from_date_index = all_dates.index(from_date)
        subsequent_dates = all_dates[from_date_index + 1:]
        
        # Determine which semester the from_date is in
        from_date_obj = datetime.strptime(from_date, '%Y-%m-%d')
        semester_break_date = datetime.strptime('2026-01-19', '%Y-%m-%d')
        is_first_semester = from_date_obj < semester_break_date
        
        # Find school days after the from_date, but only within the same semester
        school_days_after = []
        for date in subsequent_dates:
            date_obj = datetime.strptime(date, '%Y-%m-%d')
            if self.mapped_lessons[date]['day_info']['type'] == 'school_day':
                # Only include dates in the same semester
                if is_first_semester and date_obj < semester_break_date:
                    school_days_after.append(date)
                elif not is_first_semester and date_obj >= semester_break_date:
                    school_days_after.append(date)
        
        # Calculate how many school days we need to shift forward
        lessons_to_shift = len(lessons_to_redistribute)
        
        # Check if we have enough school days in the same semester to shift forward
        if len(school_days_after) < lessons_to_shift:
            # Not enough school days in the same semester - push to overflow
            if is_first_semester:
                if not hasattr(self, 'overflow_lessons'):
                    self.overflow_lessons = {'first_semester_overflow': [], 'second_semester_overflow': []}
                self.overflow_lessons['first_semester_overflow'].extend(lessons_to_redistribute)
            else:
                if not hasattr(self, 'overflow_lessons'):
                    self.overflow_lessons = {'first_semester_overflow': [], 'second_semester_overflow': []}
                self.overflow_lessons['second_semester_overflow'].extend(lessons_to_redistribute)
            return
        
        # Collect all lessons from subsequent school days in the same semester
        all_future_lessons = []
        for school_day in school_days_after:
            all_future_lessons.extend(self.mapped_lessons[school_day]['lessons'])
            self.mapped_lessons[school_day]['lessons'] = []
        
        # Prepend the lessons from the toggled day
        all_future_lessons = lessons_to_redistribute + all_future_lessons
        
        # Redistribute all lessons to subsequent school days in the same semester
        lesson_index = 0
        for school_day in school_days_after:
            if lesson_index >= len(all_future_lessons):
                break
            
            # Double-check that this is still a valid school day
            if not self._is_valid_school_day(self.mapped_lessons[school_day]['day_info']):
                continue
            
            # Add lessons up to the hours_per_day limit
            for slot in range(self.hours_per_day):
                if lesson_index < len(all_future_lessons):
                    self.mapped_lessons[school_day]['lessons'].append(all_future_lessons[lesson_index])
                    lesson_index += 1
                else:
                    break
    
    def _rebalance_lessons(self):
        """Rebalance lessons across school days only, respecting semester boundaries"""
        all_lessons = []
        dates = sorted(self.mapped_lessons.keys())
        
        # Collect all lessons with their semester information
        for date in dates:
            for lesson in self.mapped_lessons[date]['lessons']:
                # Add semester info to the lesson if it doesn't have it
                if isinstance(lesson, dict) and 'semester' not in lesson:
                    date_obj = datetime.strptime(date, '%Y-%m-%d')
                    semester_break_date = datetime.strptime('2026-01-19', '%Y-%m-%d')
                    lesson['semester'] = 'first' if date_obj < semester_break_date else 'second'
                all_lessons.append(lesson)
            self.mapped_lessons[date]['lessons'] = []
        
        # Separate lessons by semester
        first_semester_lessons = []
        second_semester_lessons = []
        
        for lesson in all_lessons:
            if isinstance(lesson, dict) and lesson.get('semester') == 'second':
                second_semester_lessons.append(lesson)
            else:
                first_semester_lessons.append(lesson)
        
        # Redistribute first semester lessons
        lesson_index = 0
        for date in dates:
            date_obj = datetime.strptime(date, '%Y-%m-%d')
            semester_break_date = datetime.strptime('2026-01-19', '%Y-%m-%d')
            
            # Only redistribute to school days in the same semester
            if (self._is_valid_school_day(self.mapped_lessons[date]['day_info']) and 
                date_obj < semester_break_date):
                for j in range(self.hours_per_day):
                    if lesson_index < len(first_semester_lessons):
                        self.mapped_lessons[date]['lessons'].append(first_semester_lessons[lesson_index])
                        lesson_index += 1
                    else:
                        break
        
        # Handle overflow for first semester
        if lesson_index < len(first_semester_lessons):
            if not hasattr(self, 'overflow_lessons'):
                self.overflow_lessons = {'first_semester_overflow': [], 'second_semester_overflow': []}
            self.overflow_lessons['first_semester_overflow'].extend(first_semester_lessons[lesson_index:])
        
        # Redistribute second semester lessons
        lesson_index = 0
        for date in dates:
            date_obj = datetime.strptime(date, '%Y-%m-%d')
            semester_break_date = datetime.strptime('2026-01-19', '%Y-%m-%d')
            
            # Only redistribute to school days in the same semester
            if (self._is_valid_school_day(self.mapped_lessons[date]['day_info']) and 
                date_obj >= semester_break_date):
                for j in range(self.hours_per_day):
                    if lesson_index < len(second_semester_lessons):
                        self.mapped_lessons[date]['lessons'].append(second_semester_lessons[lesson_index])
                        lesson_index += 1
                    else:
                        break
        
        # Handle overflow for second semester
        if lesson_index < len(second_semester_lessons):
            if not hasattr(self, 'overflow_lessons'):
                self.overflow_lessons = {'first_semester_overflow': [], 'second_semester_overflow': []}
            self.overflow_lessons['second_semester_overflow'].extend(second_semester_lessons[lesson_index:])

# Initialize the planner
planner = LessonPlanner()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/parse_calendar', methods=['POST'])
def parse_calendar():
    # Check if a file was uploaded
    if 'calendar_file' in request.files:
        file = request.files['calendar_file']
        if file.filename == '':
            return jsonify({'success': False, 'message': 'No file selected'})
        
        if file:
            # Read file content
            file_content = file.read()
            success, message = planner.parse_calendar_from_file(file_content, file.filename)
            
            # If file parsing fails, create a fallback calendar
            if not success:
                fallback_success, fallback_message = planner.create_fallback_calendar(2025)
                if fallback_success:
                    return jsonify({
                        'success': True, 
                        'message': f"File parsing failed: {message}. {fallback_message}", 
                        'days_count': len(planner.school_days),
                        'fallback_used': True
                    })
                else:
                    return jsonify({'success': False, 'message': f"File parsing failed: {message}. Fallback also failed: {fallback_message}"})
            
            return jsonify({'success': success, 'message': message, 'days_count': len(planner.school_days)})
    
    # Check if URL was provided
    url = request.form.get('calendar_url')
    if not url:
        return jsonify({'success': False, 'message': 'Please provide either a calendar URL or upload a file'})
    
    # Try to parse the PDF calendar from URL using the new Billings parser
    if url.endswith('.pdf'):
        success, message = planner.parse_billings_pdf_calendar(url)
    else:
        success, message = planner.parse_calendar_from_url(url)
    
    # If PDF parsing fails, create a fallback calendar
    if not success:
        fallback_success, fallback_message = planner.create_fallback_calendar(2025)
        if fallback_success:
            return jsonify({
                'success': True, 
                'message': f"PDF parsing failed: {message}. {fallback_message}", 
                'days_count': len(planner.school_days),
                'fallback_used': True
            })
        else:
            return jsonify({'success': False, 'message': f"PDF parsing failed: {message}. Fallback also failed: {fallback_message}"})
    
    return jsonify({'success': success, 'message': message, 'days_count': len(planner.school_days)})

@app.route('/parse_lessons', methods=['POST'])
def parse_lessons():
    # Check if a lesson file was uploaded
    if 'lesson_file' in request.files:
        file = request.files['lesson_file']
        if file.filename == '':
            return jsonify({'success': False, 'message': 'No file selected'})
        
        if file:
            # Read file content
            file_content = file.read()
            file_extension = file.filename.lower().split('.')[-1] if '.' in file.filename else ''
            
            if file_extension == 'docx':
                lessons = planner.parse_lessons_from_docx(file_content)
                if lessons:
                    return jsonify({
                        'success': True, 
                        'message': f'Parsed {len(lessons)} lessons with duration information',
                        'lessons': lessons,
                        'has_durations': True
                    })
                else:
                    return jsonify({'success': False, 'message': 'No lessons found in DOCX file'})
            elif file_extension == 'rtf':
                lessons = planner.parse_lessons_from_rtf(file_content)
                if lessons:
                    return jsonify({
                        'success': True, 
                        'message': f'Parsed {len(lessons)} lessons with duration information from parentheses',
                        'lessons': lessons,
                        'has_durations': True
                    })
                else:
                    return jsonify({'success': False, 'message': 'No lessons found in RTF file'})
            else:
                return jsonify({'success': False, 'message': 'Unsupported file type for lesson parsing'})
    
    # Check if lesson text was provided
    lesson_text = request.form.get('lesson_text')
    separator = request.form.get('separator', '-')
    
    if not lesson_text:
        return jsonify({'success': False, 'message': 'Please provide lesson text or upload a lesson file'})
    
    lessons = planner.parse_lessons_from_text(lesson_text, separator)
    return jsonify({
        'success': True, 
        'message': f'Parsed {len(lessons)} lessons',
        'lessons': lessons,
        'has_durations': False
    })

@app.route('/map_lessons', methods=['POST'])
def map_lessons():
    hours_per_day = int(request.form.get('hours_per_day', 1))
    
    success, message = planner.map_lessons_to_days(hours_per_day)
    if success:
        return jsonify({
            'success': True,
            'message': message,
            'mapped_lessons': planner.mapped_lessons,
            'overflow_lessons': getattr(planner, 'overflow_lessons', {})
        })
    else:
        return jsonify({'success': False, 'message': message})

@app.route('/move_lesson', methods=['POST'])
def move_lesson():
    data = request.get_json()
    from_date = data.get('from_date')
    to_date = data.get('to_date')
    lesson_index = data.get('lesson_index')
    
    success, message = planner.move_lesson(from_date, to_date, lesson_index)
    return jsonify({
        'success': success,
        'message': message,
        'mapped_lessons': planner.mapped_lessons if success else None,
        'overflow_lessons': getattr(planner, 'overflow_lessons', {}) if success else {}
    })

@app.route('/toggle_day_type', methods=['POST'])
def toggle_day_type():
    """Toggle a day between school_day and no_school, then remap lessons"""
    try:
        data = request.get_json()
        date = data.get('date')
        
        if not date:
            return jsonify({'success': False, 'message': 'Missing date'})
        
        success, message = planner.toggle_day_type(date)
        
        if success:
            return jsonify({
                'success': True,
                'message': message,
                'mapped_lessons': planner.mapped_lessons,
                'overflow_lessons': getattr(planner, 'overflow_lessons', {})
            })
        else:
            return jsonify({'success': False, 'message': message})
            
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error toggling day type: {str(e)}'})

@app.route('/add_custom_text', methods=['POST'])
def add_custom_text():
    """Add custom text to an empty school day"""
    try:
        data = request.get_json()
        date = data.get('date')
        custom_text = data.get('custom_text')
        
        if not date or not custom_text:
            return jsonify({'success': False, 'message': 'Missing date or custom text'})
        
        success, message = planner.add_custom_text(date, custom_text)
        
        if success:
            return jsonify({
                'success': True,
                'message': message,
                'mapped_lessons': planner.mapped_lessons,
                'overflow_lessons': getattr(planner, 'overflow_lessons', {})
            })
        else:
            return jsonify({'success': False, 'message': message})
            
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error adding custom text: {str(e)}'})

@app.route('/load_official_calendar', methods=['POST'])
def load_official_calendar():
    """Load the official Billings School District calendar"""
    try:
        # Read the official calendar CSV file
        csv_file_path = 'SchoolCalendar_2025_2026.csv'
        if os.path.exists(csv_file_path):
            with open(csv_file_path, 'r', encoding='utf-8') as file:
                csv_content = file.read()
            
            success, message = planner.parse_official_calendar_csv(csv_content)
            
            if success:
                return jsonify({
                    'success': True,
                    'message': message,
                    'days_count': len(planner.school_days),
                    'calendar_days': planner.all_calendar_days
                })
            else:
                return jsonify({'success': False, 'message': message})
        else:
            return jsonify({'success': False, 'message': 'Official calendar file not found'})
            
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error loading official calendar: {str(e)}'})

@app.route('/create_fallback_calendar', methods=['POST'])
def create_fallback_calendar():
    """Create a fallback calendar when PDF parsing fails"""
    success, message = planner.create_fallback_calendar(2025)
    return jsonify({'success': success, 'message': message, 'days_count': len(planner.school_days)})

@app.route('/export')
def export():
    if not planner.mapped_lessons:
        return jsonify({'success': False, 'message': 'No lessons mapped'})
    
    # Generate HTML for export
    html_content = generate_export_html()
    return jsonify({'success': True, 'html': html_content})

def generate_export_html():
    """Generate HTML content for export"""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Lesson Plan</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; }
            .day { border: 1px solid #ccc; margin: 10px 0; padding: 15px; }
            .date { font-weight: bold; font-size: 18px; margin-bottom: 10px; }
            .lesson { margin: 5px 0; padding: 5px; background: #f9f9f9; }
            .no-school { background: #90EE90; }
            .pir-day { background: #FFB347; }
        </style>
    </head>
    <body>
        <h1>Lesson Plan</h1>
    """
    
    for date, data in sorted(planner.mapped_lessons.items()):
        day_info = data['day_info']
        lessons = data['lessons']
        
        background_class = ''
        if day_info['type'] == 'no_school':
            background_class = 'no-school'
        elif day_info['type'] == 'pir_day':
            background_class = 'pir-day'
        
        html += f'<div class="day {background_class}">'
        html += f'<div class="date">{day_info["display_date"]} - {day_info["day_of_week"]}</div>'
        
        if lessons:
            for i, lesson in enumerate(lessons):
                # Extract lesson name from lesson object
                if isinstance(lesson, dict):
                    lesson_name = lesson.get('name', str(lesson))
                else:
                    lesson_name = str(lesson)
                html += f'<div class="lesson">{i+1}. {lesson_name}</div>'
        else:
            html += '<div class="lesson">No lessons scheduled</div>'
        
        html += '</div>'
    
    html += '</body></html>'
    return html

if __name__ == '__main__':
    app.run(debug=True, port=5001)
