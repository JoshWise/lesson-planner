# Lesson Planner - Curriculum Mapping Tool

A comprehensive web application for mapping curriculum lessons to school calendars with support for various lesson formats and duration patterns.

## 🎯 Features

### Core Functionality
- **Calendar Integration**: Load official school district calendars or create fallback calendars
- **Lesson Parsing**: Support for multiple file formats (DOCX, RTF, TXT)
- **Smart Duration Parsing**: Logic gate system for different lesson duration patterns
- **Hour-Based Mapping**: Break lessons into 1-hour segments with proper day-to-day carryover
- **Semester Management**: First and second semester lesson distribution with full repeat

### Duration Pattern Support
- **Sequential Patterns**: `(1 of 4)`, `(2 of 4)` - Sequential order with time tracking
- **Calendar Days**: `(2 days)` - Scales with hours per day setting
- **Fixed Hours**: `(4 blocks)`, `(2 hours)` - Fixed duration regardless of hours per day
- **Generic Numbers**: `(2)` - Assumed to be hours

### Lesson Mapping Logic
- **Hour Segmentation**: Every lesson broken into 1-hour parts
- **Day Carryover**: Parts continue across days until lesson completion
- **Hours Per Day**: Configurable via dropdown (1, 2, 3, 4 hours)
- **Non-School Day Protection**: Lessons cannot be placed on no-school days

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Flask
- python-docx
- PyPDF2

### Installation
```bash
# Clone the repository
git clone https://github.com/JoshWise/lesson-planner.git
cd lesson-planner

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Running the Application
```bash
# Start the Flask application
python3 app.py

# Or use the provided scripts
./start_flask_only.sh
```

The application will be available at `http://localhost:5001`

## 📁 Project Structure

```
lesson-planner/
├── app.py                          # Main Flask application
├── requirements.txt                # Python dependencies
├── static/                         # Static assets
│   ├── css/
│   └── js/
├── templates/                      # HTML templates
│   └── index.html
├── scripts/                        # Service management scripts
│   ├── start_services.sh
│   ├── stop_services.sh
│   └── check_services.sh
├── docs/                          # Documentation
└── tests/                         # Test files
```

## 🔧 Configuration

### Environment Variables
- `FLASK_ENV`: Set to `development` or `production`
- `PORT`: Application port (default: 5001)

### Service Scripts
- `start_services.sh`: Start all services (Flask, MySQL, Spring Boot)
- `stop_services.sh`: Stop all services
- `check_services.sh`: Check service status
- `start_flask_only.sh`: Start only Flask application

## 📊 Usage Examples

### Lesson Duration Patterns

**Sequential Lessons:**
```
- Introduction (1 of 4)
- Introduction (2 of 4)
- Introduction (3 of 4)
- Introduction (4 of 4)
```
Result: 4-hour lesson broken into 1-hour parts

**Calendar Days (scales with hours per day):**
```
- Getting Started (2 days)
```
With 2-hour class: 4 hours total (2 days × 2 hours)
With 1-hour class: 2 hours total (2 days × 1 hour)

**Fixed Hours:**
```
- Algorithms (4 blocks)
- Variables (2 hours)
```
Result: Fixed duration regardless of hours per day setting

### Mapping Results

**With 2-hour class:**
- Day 1: Part 1 of 4 + Part 2 of 4 (2 hours)
- Day 2: Part 3 of 4 + Part 4 of 4 (2 hours)

**With 1-hour class:**
- Day 1: Part 1 of 4 (1 hour)
- Day 2: Part 2 of 4 (1 hour)
- Day 3: Part 3 of 4 (1 hour)
- Day 4: Part 4 of 4 (1 hour)

## 🧪 Testing

### Running Tests
```bash
# Test lesson parsing
python3 test_docx_parsing.py

# Test application functionality
python3 test_app.py
```

### Test Files
- `test_docx_parsing.py`: Test DOCX file parsing
- `test_app.py`: Test Flask application endpoints
- `test_parsing.py`: Test lesson parsing logic

## 🔄 Development Workflow

### Branches
- `main`: Production-ready code
- `develop`: Development branch
- `feature/*`: Feature branches
- `hotfix/*`: Hotfix branches

### Commit Convention
```
feat: add new feature
fix: bug fix
docs: documentation changes
style: formatting changes
refactor: code refactoring
test: adding tests
chore: maintenance tasks
```

## 📝 Documentation

- `README_SERVICES.md`: Service management documentation
- `README_DAY_COUNTER.md`: Day counting functionality
- `DEPLOYMENT.md`: Deployment instructions
- `FILE_UPLOAD_FEATURES.md`: File upload functionality

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👨‍💻 Author

JoshWise - [GitHub](https://github.com/JoshWise)

## 🆘 Support

For support and questions, please open an issue on GitHub or contact the development team.
