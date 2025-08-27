#!/usr/bin/env python3
"""
Simple Day Counter
Reads files and counts the total number of days mentioned in parentheses.
"""

import re
import sys
from pathlib import Path

# Import required libraries
try:
    from docx import Document
    import PyPDF2
except ImportError as e:
    print(f"Missing library: {e}")
    print("Install with: pip install python-docx PyPDF2")
    sys.exit(1)


def extract_text_from_docx(file_path: str) -> str:
    """Extract text from a DOCX file."""
    try:
        doc = Document(file_path)
        text = []
        for paragraph in doc.paragraphs:
            text.append(paragraph.text)
        return '\n'.join(text)
    except Exception as e:
        print(f"Error reading DOCX file: {e}")
        return ""


def extract_text_from_pdf(file_path: str) -> str:
    """Extract text from a PDF file."""
    try:
        text = []
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text.append(page.extract_text())
        return '\n'.join(text)
    except Exception as e:
        print(f"Error reading PDF file: {e}")
        return ""


def count_days_in_parentheses(text: str) -> float:
    """Count total days mentioned in parentheses."""
    # Pattern to match numbers in parentheses (including decimals)
    # Matches: (1), (1.5), (1 days), (1.5 days), (1  day), etc.
    pattern = r'\(\s*(\d+(?:\.\d+)?)\s*(?:days?|day)?\s*\)'
    
    total = 0.0
    for match in re.finditer(pattern, text):
        number = float(match.group(1))
        # Only count reasonable day numbers (0.1-365)
        if 0.1 <= number <= 365:
            total += number
    
    return total


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 count_days.py <file1> [file2] [file3] ...")
        print("Example: python3 count_days.py lessons.txt document.docx")
        sys.exit(1)
    
    total_days = 0.0
    
    for file_path in sys.argv[1:]:
        path = Path(file_path)
        
        if not path.exists():
            print(f"File not found: {file_path}")
            continue
        
        # Extract text based on file type
        if path.suffix.lower() == '.docx':
            text = extract_text_from_docx(str(path))
        elif path.suffix.lower() == '.pdf':
            text = extract_text_from_pdf(str(path))
        elif path.suffix.lower() == '.txt':
            try:
                with open(path, 'r', encoding='utf-8') as file:
                    text = file.read()
            except Exception as e:
                print(f"Error reading text file: {e}")
                continue
        elif path.suffix.lower() == '.rtf':
            try:
                with open(path, 'r', encoding='utf-8') as file:
                    text = file.read()
            except Exception as e:
                print(f"Error reading RTF file: {e}")
                continue
        else:
            print(f"Unsupported file type: {path.suffix}")
            continue
        
        if not text:
            print(f"No text extracted from: {file_path}")
            continue
        
        # Count days
        days = count_days_in_parentheses(text)
        total_days += days
        
        if days > 0:
            print(f"{file_path}: {days:.1f} days")
    
    print(f"\nTotal: {total_days:.1f} days")


if __name__ == "__main__":
    main()
