// Global variables
let currentMappedLessons = {};
let moveLessonData = {};

// Utility functions
function showStatus(elementId, message, type = 'info') {
    const element = document.getElementById(elementId);
    element.innerHTML = `<div class="status-message status-${type}">${message}</div>`;
}

function showLoading(elementId) {
    const element = document.getElementById(elementId);
    element.innerHTML = '<div class="loading"></div>';
}

function clearStatus(elementId) {
    const element = document.getElementById(elementId);
    element.innerHTML = '';
}

// Update file info display
function updateFileInfo() {
    const fileInput = document.getElementById('calendarFile');
    const fileInfo = document.getElementById('fileInfo');
    const fileName = document.getElementById('fileName');
    
    if (fileInput.files.length > 0) {
        const file = fileInput.files[0];
        fileName.textContent = `${file.name} (${(file.size / 1024).toFixed(1)} KB)`;
        fileInfo.style.display = 'block';
    } else {
        fileInfo.style.display = 'none';
    }
}

// Clear selected file
function clearFile() {
    const fileInput = document.getElementById('calendarFile');
    const fileInfo = document.getElementById('fileInfo');
    
    fileInput.value = '';
    fileInfo.style.display = 'none';
}

// Setup drag and drop for file upload
function setupFileDragAndDrop() {
    const fileUploadArea = document.getElementById('fileUploadArea');
    const fileInput = document.getElementById('calendarFile');
    
    // Prevent default drag behaviors
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        fileUploadArea.addEventListener(eventName, preventDefaults, false);
        document.body.addEventListener(eventName, preventDefaults, false);
    });
    
    // Highlight drop area when item is dragged over it
    ['dragenter', 'dragover'].forEach(eventName => {
        fileUploadArea.addEventListener(eventName, highlight, false);
    });
    
    ['dragleave', 'drop'].forEach(eventName => {
        fileUploadArea.addEventListener(eventName, unhighlight, false);
    });
    
    // Handle dropped files
    fileUploadArea.addEventListener('drop', handleDrop, false);
    
    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }
    
    function highlight(e) {
        fileUploadArea.classList.add('dragover');
    }
    
    function unhighlight(e) {
        fileUploadArea.classList.remove('dragover');
    }
    
    function handleDrop(e) {
        const dt = e.dataTransfer;
        const files = dt.files;
        
        if (files.length > 0) {
            fileInput.files = files;
            updateFileInfo();
        }
    }
}

// Load official calendar
async function loadOfficialCalendar() {
    showLoading('calendarStatus');
    
    try {
        const response = await fetch('/load_official_calendar', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        });
        
        const data = await response.json();
        
        if (data.success) {
            showStatus('calendarStatus', data.message, 'success');
            // Store the calendar data for later use
            window.officialCalendarData = data.calendar_days;
        } else {
            showStatus('calendarStatus', data.message, 'error');
        }
    } catch (error) {
        showStatus('calendarStatus', `Error: ${error.message}`, 'error');
    }
}

// Parse calendar from URL or file
async function parseCalendar() {
    const url = document.getElementById('calendarUrl').value;
    const fileInput = document.getElementById('calendarFile');
    
    // Check if a file is selected
    if (fileInput.files.length > 0) {
        await parseCalendarFromFile();
    } else if (url) {
        await parseCalendarFromUrl();
    } else {
        showStatus('calendarStatus', 'Please provide either a calendar URL or upload a file', 'error');
    }
}

// Parse calendar from file
async function parseCalendarFromFile() {
    const fileInput = document.getElementById('calendarFile');
    const file = fileInput.files[0];
    
    if (!file) {
        showStatus('calendarStatus', 'No file selected', 'error');
        return;
    }
    
    showLoading('calendarStatus');
    
    try {
        const formData = new FormData();
        formData.append('calendar_file', file);
        
        const response = await fetch('/parse_calendar', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();
        
        if (data.success) {
            showStatus('calendarStatus', `${data.message} - Found ${data.days_count} school days`, 'success');
        } else {
            showStatus('calendarStatus', data.message, 'error');
        }
    } catch (error) {
        showStatus('calendarStatus', 'Error uploading file', 'error');
    }
}

// Parse calendar from URL
async function parseCalendarFromUrl() {
    const url = document.getElementById('calendarUrl').value;
    
    if (!url) {
        showStatus('calendarStatus', 'Please enter a calendar URL', 'error');
        return;
    }

    showLoading('calendarStatus');
    
    try {
        const response = await fetch('/parse_calendar', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: `calendar_url=${encodeURIComponent(url)}`
        });

        const data = await response.json();
        
        if (data.success) {
            showStatus('calendarStatus', `${data.message} - Found ${data.days_count} school days`, 'success');
        } else {
            showStatus('calendarStatus', data.message, 'error');
        }
    } catch (error) {
        showStatus('calendarStatus', 'Error connecting to server', 'error');
    }
}

// Create fallback calendar
async function createFallbackCalendar() {
    showLoading('calendarStatus');
    
    try {
        const response = await fetch('/create_fallback_calendar', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            }
        });

        const data = await response.json();
        
        if (data.success) {
            showStatus('calendarStatus', `${data.message} - Found ${data.days_count} school days`, 'success');
        } else {
            showStatus('calendarStatus', data.message, 'error');
        }
    } catch (error) {
        showStatus('calendarStatus', 'Error connecting to server', 'error');
    }
}

// Update lesson file info display
function updateLessonFileInfo() {
    const fileInput = document.getElementById('lessonFile');
    const fileInfo = document.getElementById('lessonFileInfo');
    const fileName = document.getElementById('lessonFileName');
    
    if (fileInput.files.length > 0) {
        const file = fileInput.files[0];
        fileName.textContent = `${file.name} (${(file.size / 1024).toFixed(1)} KB)`;
        fileInfo.style.display = 'block';
    } else {
        fileInfo.style.display = 'none';
    }
}

// Clear selected lesson file
function clearLessonFile() {
    const fileInput = document.getElementById('lessonFile');
    const fileInfo = document.getElementById('lessonFileInfo');
    
    fileInput.value = '';
    fileInfo.style.display = 'none';
}

// Parse lessons from text or file
async function parseLessons() {
    const lessonText = document.getElementById('lessonText').value;
    const lessonFile = document.getElementById('lessonFile');
    const separator = document.getElementById('separator').value;
    
    // Check if a lesson file is selected
    if (lessonFile.files.length > 0) {
        await parseLessonsFromFile();
    } else if (lessonText) {
        await parseLessonsFromText();
    } else {
        showStatus('lessonStatus', 'Please provide lesson text or upload a lesson file', 'error');
    }
}

// Parse lessons from file
async function parseLessonsFromFile() {
    const fileInput = document.getElementById('lessonFile');
    const file = fileInput.files[0];
    
    if (!file) {
        showStatus('lessonStatus', 'No file selected', 'error');
        return;
    }
    
    showLoading('lessonStatus');
    
    try {
        const formData = new FormData();
        formData.append('lesson_file', file);
        
        const response = await fetch('/parse_lessons', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();
        
        if (data.success) {
            showStatus('lessonStatus', data.message, 'success');
            // Display parsed lessons with duration information
            displayParsedLessonsWithDurations(data.lessons);
        } else {
            showStatus('lessonStatus', data.message, 'error');
        }
    } catch (error) {
        showStatus('lessonStatus', 'Error uploading file', 'error');
    }
}

// Parse lessons from text
async function parseLessonsFromText() {
    const lessonText = document.getElementById('lessonText').value;
    const separator = document.getElementById('separator').value;
    
    if (!lessonText) {
        showStatus('lessonStatus', 'Please enter lesson text', 'error');
        return;
    }

    showLoading('lessonStatus');
    
    try {
        const response = await fetch('/parse_lessons', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: `lesson_text=${encodeURIComponent(lessonText)}&separator=${encodeURIComponent(separator)}`
        });

        const data = await response.json();
        
        if (data.success) {
            showStatus('lessonStatus', data.message, 'success');
            // Display parsed lessons
            displayParsedLessons(data.lessons);
        } else {
            showStatus('lessonStatus', data.message, 'error');
        }
    } catch (error) {
        showStatus('lessonStatus', 'Error connecting to server', 'error');
    }
}

// Display parsed lessons
function displayParsedLessons(lessons) {
    const display = document.getElementById('lessonDisplay');
    display.innerHTML = '<h3>Parsed Lessons:</h3>';
    
    lessons.forEach((lesson, index) => {
        display.innerHTML += `
            <div class="lesson-item">
                <span class="lesson-number">${index + 1}.</span>
                <span class="lesson-text">${lesson}</span>
            </div>
        `;
    });
}

// Display parsed lessons with duration information
function displayParsedLessonsWithDurations(lessons) {
    const display = document.getElementById('lessonDisplay');
    
    // Calculate total days
    const totalDays = lessons.reduce((sum, lesson) => sum + (lesson.duration || 1), 0);
    
    display.innerHTML = `
        <h3>Parsed Lessons with Duration Information:</h3>
        <div class="alert alert-info">
            <strong>Total Instructional Days: ${totalDays.toFixed(1)}</strong>
        </div>
    `;
    
    lessons.forEach((lesson, index) => {
        display.innerHTML += `
            <div class="lesson-item">
                <span class="lesson-number">${index + 1}.</span>
                <span class="lesson-text">${lesson.name}</span>
                <span class="lesson-duration">(${lesson.duration} days)</span>
            </div>
        `;
    });
}

// Map lessons to school days
async function mapLessons() {
    const hoursPerDay = document.getElementById('hoursPerDay').value;
    
    showLoading('mappingStatus');
    
    try {
        const response = await fetch('/map_lessons', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: `hours_per_day=${hoursPerDay}`
        });

        const data = await response.json();
        
        if (data.success) {
            showStatus('mappingStatus', data.message, 'success');
            currentMappedLessons = data.mapped_lessons;
            displayMappedLessons(data.mapped_lessons, data.overflow_lessons);
        } else {
            showStatus('mappingStatus', data.message, 'error');
        }
    } catch (error) {
        showStatus('mappingStatus', 'Error connecting to server', 'error');
    }
}

// Display mapped lessons
function displayMappedLessons(mappedLessons, overflowLessons = null) {
    const display = document.getElementById('lessonDisplay');
    display.innerHTML = '';
    
    // Use currentMappedLessons as fallback if no parameter provided
    if (!mappedLessons) {
        mappedLessons = currentMappedLessons;
    }
    
    // Safety check - ensure mappedLessons is an object
    if (!mappedLessons || typeof mappedLessons !== 'object') {
        console.error('displayMappedLessons: Invalid mappedLessons data:', mappedLessons);
        display.innerHTML = '<div class="alert alert-danger">Error: Invalid lesson data</div>';
        return;
    }
    
    const sortedDates = Object.keys(mappedLessons).sort();
    
    // Group days into rows of 5
    const daysPerRow = 5;
    for (let i = 0; i < sortedDates.length; i += daysPerRow) {
        const rowDates = sortedDates.slice(i, i + daysPerRow);
        
        // Create a row container
        const rowHtml = `
            <div class="week-row">
                ${rowDates.map(date => {
                    const dayData = mappedLessons[date];
                    const dayInfo = dayData.day_info;
                    const lessons = dayData.lessons;
                    
                    let dayClass = 'day-card';
                    if (dayInfo.type === 'no_school') {
                        dayClass += ' no-school';
                    } else if (dayInfo.type === 'pir_day') {
                        dayClass += ' pir-day';
                    }
                    
                    let lessonsHtml = '';
                    if (lessons && lessons.length > 0) {
                        lessons.forEach((lesson, index) => {
                            // Handle both string lessons and object lessons with session info
                            let lessonText = lesson;
                            let sessionInfo = '';
                            let isContinued = false;
                            let continuedClass = '';
                            
                            if (typeof lesson === 'object' && lesson.name) {
                                lessonText = lesson.name;
                                sessionInfo = lesson.session ? ` - ${lesson.session}` : '';
                                isContinued = lesson.is_continued || false;
                                
                                // Check if this is custom text
                                if (lesson.is_custom) {
                                    continuedClass = 'custom-lesson';
                                } else {
                                    continuedClass = isContinued ? 'continued-lesson' : '';
                                }
                            } else {
                                // Handle string lessons (no special classes)
                                continuedClass = '';
                            }
                            
                            lessonsHtml += `
                                <div class="lesson-item ${continuedClass}">
                                    <span class="lesson-number">${index + 1}.</span>
                                    <span class="lesson-text">${lessonText}${sessionInfo}</span>
                                    <div class="lesson-actions">
                                        <button class="btn btn-sm btn-outline-primary" 
                                                onclick="moveLesson('${date}', ${index})" 
                                                title="Move Lesson">
                                            <i class="fas fa-arrows-alt"></i>
                                        </button>
                                    </div>
                                </div>
                            `;
                        });
                    } else {
                        // Check if this is an empty school day (allow custom text)
                        if (dayInfo.type === 'school_day') {
                            lessonsHtml = `
                                <div class="empty-day">
                                    <div>No lessons scheduled</div>
                                    <button class="btn btn-sm btn-outline-info mt-2" 
                                            onclick="addCustomText('${date}')" 
                                            title="Add Custom Text">
                                        <i class="fas fa-plus"></i> Add Custom Text
                                    </button>
                                </div>
                            `;
                        } else {
                            lessonsHtml = '<div class="empty-day">No lessons scheduled</div>';
                        }
                    }
                    
                    return `
                        <div class="${dayClass}">
                            <div class="day-header">
                                <div>
                                    <div class="day-date">${dayInfo.display_date}</div>
                                    <div class="day-of-week">${dayInfo.day_of_week}</div>
                                </div>
                                <div class="day-actions">
                                    <button class="btn btn-sm btn-outline-secondary toggle-day-btn" 
                                            onclick="toggleDayType('${date}')" 
                                            title="Toggle School/No School">
                                        <i class="fas fa-exchange-alt"></i>
                                    </button>
                                </div>
                            </div>
                            ${lessonsHtml}
                        </div>
                    `;
                }).join('')}
            </div>
        `;
        
        display.innerHTML += rowHtml;
    }
    
    // Add overflow sections if overflow data is provided
    if (overflowLessons && (overflowLessons.first_semester_overflow || overflowLessons.second_semester_overflow)) {
        display.innerHTML += createOverflowSections(overflowLessons);
    }
}

// Create overflow sections
function createOverflowSections(overflowLessons) {
    let overflowHtml = '<div class="overflow-sections">';
    
    // First semester overflow
    if (overflowLessons.first_semester_overflow && overflowLessons.first_semester_overflow.length > 0) {
        overflowHtml += `
            <div class="overflow-section first-semester-overflow">
                <h3 class="overflow-title">
                    <i class="fas fa-exclamation-triangle"></i>
                    First Semester Overflow
                </h3>
                <div class="overflow-content">
                    ${overflowLessons.first_semester_overflow.map((lesson, index) => {
                        const duration = lesson.duration || 1;
                        const isPartial = lesson.is_partial || false;
                        const partialClass = isPartial ? 'partial-lesson' : '';
                        const partialText = isPartial ? ' (Partial)' : '';
                        
                        return `
                            <div class="overflow-lesson ${partialClass}">
                                <div class="lesson-header">
                                    <div class="lesson-number">Lesson ${index + 1}</div>
                                    <div class="lesson-duration">${duration} hour${duration !== 1 ? 's' : ''}</div>
                                </div>
                                <div class="lesson-text">${lesson.name}${partialText}</div>
                            </div>
                        `;
                    }).join('')}
                </div>
            </div>
        `;
    }
    
    // Second semester overflow
    if (overflowLessons.second_semester_overflow && overflowLessons.second_semester_overflow.length > 0) {
        overflowHtml += `
            <div class="overflow-section second-semester-overflow">
                <h3 class="overflow-title">
                    <i class="fas fa-exclamation-triangle"></i>
                    Second Semester Overflow
                </h3>
                <div class="overflow-content">
                    ${overflowLessons.second_semester_overflow.map((lesson, index) => {
                        const duration = lesson.duration || 1;
                        const isPartial = lesson.is_partial || false;
                        const partialClass = isPartial ? 'partial-lesson' : '';
                        const partialText = isPartial ? ' (Partial)' : '';
                        
                        return `
                            <div class="overflow-lesson ${partialClass}">
                                <div class="lesson-header">
                                    <div class="lesson-number">Lesson ${index + 1}</div>
                                    <div class="lesson-duration">${duration} hour${duration !== 1 ? 's' : ''}</div>
                                </div>
                                <div class="lesson-text">${lesson.name}${partialText}</div>
                            </div>
                        `;
                    }).join('')}
                </div>
            </div>
        `;
    }
    
    overflowHtml += '</div>';
    return overflowHtml;
}

// Move lesson functionality
function moveLesson(fromDate, lessonIndex) {
    moveLessonData = { fromDate, lessonIndex };
    
    // Populate the modal with available dates
    const moveToSelect = document.getElementById('moveToDate');
    moveToSelect.innerHTML = '';
    
    const sortedDates = Object.keys(currentMappedLessons).sort();
    sortedDates.forEach(date => {
        if (date !== fromDate) {
            const dayInfo = currentMappedLessons[date].day_info;
            const option = document.createElement('option');
            option.value = date;
            option.textContent = `${dayInfo.display_date} - ${dayInfo.day_of_week}`;
            moveToSelect.appendChild(option);
        }
    });
    
    // Show the modal
    const modal = new bootstrap.Modal(document.getElementById('moveLessonModal'));
    modal.show();
}

// Confirm lesson move
async function confirmMoveLesson() {
    const toDate = document.getElementById('moveToDate').value;
    
    if (!toDate) {
        alert('Please select a destination date');
        return;
    }
    
    try {
        const response = await fetch('/move_lesson', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                from_date: moveLessonData.fromDate,
                to_date: toDate,
                lesson_index: moveLessonData.lessonIndex
            })
        });

        const data = await response.json();
        
        if (data.success) {
            currentMappedLessons = data.mapped_lessons;
            displayMappedLessons(data.mapped_lessons, data.overflow_lessons);
            
            // Close modal
            const modal = bootstrap.Modal.getInstance(document.getElementById('moveLessonModal'));
            modal.hide();
            
            showStatus('mappingStatus', 'Lesson moved successfully', 'success');
        } else {
            alert(data.message);
        }
    } catch (error) {
        alert('Error moving lesson');
    }
}

// Export lesson plan
async function exportPlan() {
    if (!currentMappedLessons || Object.keys(currentMappedLessons).length === 0) {
        alert('No lessons mapped. Please map lessons first.');
        return;
    }
    
    try {
        const response = await fetch('/export');
        const data = await response.json();
        
        if (data.success) {
            // Create a new window with the exported content
            const newWindow = window.open('', '_blank');
            newWindow.document.write(data.html);
            newWindow.document.close();
            
            // Trigger print dialog
            setTimeout(() => {
                newWindow.print();
            }, 500);
        } else {
            alert(data.message);
        }
    } catch (error) {
        alert('Error exporting plan');
    }
}

// Toggle day type functionality
async function toggleDayType(date) {
    try {
        showLoading('toggleStatus');
        
        const response = await fetch('/toggle_day_type', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ date: date })
        });
        
        const data = await response.json();
        
        if (data.success) {
            currentMappedLessons = data.mapped_lessons;
            displayMappedLessons(data.mapped_lessons, data.overflow_lessons);
            showStatus('toggleStatus', data.message, 'success');
        } else {
            showStatus('toggleStatus', data.message, 'error');
        }
    } catch (error) {
        showStatus('toggleStatus', `Error: ${error.message}`, 'error');
    }
}

// Add custom text functionality
async function addCustomText(date) {
    const customText = prompt('Enter custom text for this day:');
    if (!customText || customText.trim() === '') {
        return;
    }
    
    try {
        showLoading('customTextStatus');
        
        const response = await fetch('/add_custom_text', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ 
                date: date,
                custom_text: customText.trim()
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            currentMappedLessons = data.mapped_lessons;
            displayMappedLessons(data.mapped_lessons, data.overflow_lessons);
            showStatus('customTextStatus', data.message, 'success');
        } else {
            showStatus('customTextStatus', data.message, 'error');
        }
    } catch (error) {
        showStatus('customTextStatus', `Error: ${error.message}`, 'error');
    }
}

// File upload functionality for lessons
function setupFileUpload() {
    const lessonText = document.getElementById('lessonText');
    
    // Add drag and drop functionality
    lessonText.addEventListener('dragover', (e) => {
        e.preventDefault();
        lessonText.style.borderColor = '#007bff';
    });
    
    lessonText.addEventListener('dragleave', (e) => {
        e.preventDefault();
        lessonText.style.borderColor = '#ced4da';
    });
    
    lessonText.addEventListener('drop', (e) => {
        e.preventDefault();
        lessonText.style.borderColor = '#ced4da';
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            const file = files[0];
            if (file.type === 'text/plain') {
                const reader = new FileReader();
                reader.onload = (e) => {
                    lessonText.value = e.target.result;
                };
                reader.readAsText(file);
            } else {
                alert('Please upload a text file (.txt)');
            }
        }
    });
}

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    setupFileUpload();
    setupFileDragAndDrop();
    
    // Add keyboard shortcuts
    document.addEventListener('keydown', function(e) {
        if (e.ctrlKey || e.metaKey) {
            switch(e.key) {
                case 's':
                    e.preventDefault();
                    exportPlan();
                    break;
                case 'm':
                    e.preventDefault();
                    mapLessons();
                    break;
            }
        }
    });
    
    // Add tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
});
