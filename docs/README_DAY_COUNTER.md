# Day Counter

A simple Python script that reads files and counts the total number of days mentioned in parentheses.

## Usage

```bash
python3 count_days.py <file1> [file2] [file3] ...
```

## Examples

```bash
# Count days in a single file
python3 count_days.py lessons.txt

# Count days in multiple files
python3 count_days.py lessons.txt document.docx file.pdf

# Count days in all text files
python3 count_days.py *.txt
```

## What It Counts

The script finds and sums up numbers in parentheses like:
- `(1)` → 1 day
- `(1.5)` → 1.5 days
- `(1 days)` → 1 day
- `(1.5 days)` → 1.5 days
- `(2 days)` → 2 days

## Supported File Types

- `.txt` - Text files
- `.docx` - Microsoft Word documents
- `.pdf` - PDF files

## Output Example

```
lessons.txt: 85.5 days
document.docx: 12.0 days

Total: 97.5 days
```

## Install Dependencies

```bash
pip install python-docx PyPDF2
```
