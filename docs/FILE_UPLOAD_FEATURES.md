# File Upload Features

## Overview

The School Lesson Planner now supports both URL-based calendar parsing and file upload functionality, giving users multiple options for importing their school calendars.

## Supported File Formats

### 1. PDF Files (.pdf)
- **Use Case**: Official school district calendars, scanned documents
- **Features**: 
  - Extracts text from all pages
  - Handles complex layouts with boxes around dates
  - Supports various date formats
  - Automatic fallback to generated calendar if parsing fails

### 2. Text Files (.txt, .text)
- **Use Case**: Simple calendar lists, copied calendar text
- **Features**:
  - Direct text parsing
  - Supports month/day/year context detection
  - Handles various date formats
  - UTF-8 encoding support

### 3. CSV Files (.csv)
- **Use Case**: Exported calendar data, spreadsheet formats
- **Features**:
  - Comma-separated value parsing
  - Line-by-line processing
  - Date extraction from structured data

### 4. DOCX Files (.docx)
- **Use Case**: Microsoft Word documents, formatted calendars
- **Features**:
  - Extracts text from all paragraphs
  - Handles tables and structured content
  - Preserves formatting and layout
  - Supports complex document structures
  - **NEW**: Full Microsoft Word document support

## Upload Methods

### 1. URL Input
- **Description**: Enter a direct URL to a calendar PDF
- **Example**: `https://resources.finalsite.net/images/v1745945504/billingsschoolsorg/uxmgm78wd37ca6d5ori8/2025-2026SchoolCalendar.pdf`
- **Features**:
  - Automatic download and parsing
  - Error handling for inaccessible URLs
  - Fallback to generated calendar

### 2. File Upload
- **Description**: Upload calendar files directly from your device
- **Features**:
  - Drag and drop interface
  - Click to browse file selection
  - File type validation
  - File size display
  - Clear file option

## User Interface Features

### Drag and Drop Area
- **Visual Design**: Dashed border with cloud upload icon
- **Interactive States**:
  - Normal: Blue border
  - Hover: Darker blue background
  - Drag Over: Green border and background
- **File Validation**: Only accepts supported file types

### File Information Display
- **Shows**: File name and size
- **Actions**: Clear file button
- **Styling**: Blue gradient background with file icon

### Error Handling
- **File Type Errors**: Clear messages for unsupported formats
- **Parsing Errors**: Detailed feedback on parsing issues
- **Fallback System**: Automatic generation of standard calendar

## Technical Implementation

### Backend Processing
```python
def parse_calendar_from_file(self, file_content, filename):
    # Determines file type from extension
    # Routes to appropriate parsing method
    # Returns success/failure with detailed message
```

### Frontend Handling
```javascript
// File upload with drag and drop
function setupFileDragAndDrop() {
    // Prevents default browser behavior
    // Highlights drop area
    // Handles file selection
}

// File parsing
function parseCalendarFromFile() {
    // Creates FormData
    // Sends to server
    // Handles response
}
```

## Date Parsing Capabilities

### Supported Date Formats
1. **MM/DD/YYYY**: `08/25/2025`
2. **MM-DD-YYYY**: `08-25-2025`
3. **Month DD, YYYY**: `August 25, 2025`
4. **Month DD YYYY**: `August 25 2025`
5. **Abbreviated Month**: `Aug 25, 2025`
6. **Day Numbers with Context**: `25` (when month/year context is available)

### Context-Aware Parsing
- **Month Headers**: Detects month/year from calendar headers
- **Day Numbers**: Uses context to construct full dates
- **School Day Detection**: Identifies school days vs. holidays

## Example Usage

### 1. Upload PDF Calendar
1. Click "Choose File" or drag PDF to upload area
2. Select your school calendar PDF
3. Click "Parse Calendar"
4. System extracts school days automatically

### 2. Upload Text Calendar
1. Create a text file with calendar dates
2. Upload using drag and drop
3. System parses dates and identifies school days

### 3. Use URL
1. Enter calendar URL in the URL field
2. Click "Parse Calendar"
3. System downloads and parses the PDF

## Error Recovery

### Automatic Fallback
- If file parsing fails, system generates a standard 2025-2026 calendar
- Includes major holidays and breaks
- Provides 188 school days for the academic year

### Manual Fallback
- "Create Fallback Calendar" button for immediate access
- No file or URL required
- Standard academic year calendar

## Security Features

### File Validation
- File type checking by extension
- Size limits (handled by browser)
- Content type validation

### Error Messages
- Clear feedback for unsupported formats
- Detailed parsing error information
- Graceful fallback options

## Browser Compatibility

### Supported Browsers
- Chrome/Chromium (recommended)
- Firefox
- Safari
- Edge

### Features
- Drag and drop (modern browsers)
- File API support
- FormData handling
- Fetch API for uploads

## Testing

### Test Files Provided
- `sample_calendar.txt`: Example text calendar
- `lessons.txt`: Sample lesson file
- Various date formats supported

### Test Commands
```bash
# Test file upload
curl -X POST -F "calendar_file=@sample_calendar.txt" http://localhost:5001/parse_calendar

# Test DOCX file upload
curl -X POST -F "calendar_file=@sample_calendar.docx" http://localhost:5001/parse_calendar

# Test URL parsing
curl -X POST -d "calendar_url=https://example.com/calendar.pdf" http://localhost:5001/parse_calendar
```

## Future Enhancements

### Potential Additions
1. **Excel Files**: .xlsx and .xls support
2. **Google Calendar**: Direct integration
3. **iCal Files**: .ics format support
4. **Image Recognition**: OCR for scanned calendars
5. **Batch Upload**: Multiple file processing

### User Experience
1. **Progress Indicators**: Upload progress bars
2. **Preview**: Calendar preview before parsing
3. **Edit Mode**: Manual date correction
4. **Templates**: Pre-built calendar templates
