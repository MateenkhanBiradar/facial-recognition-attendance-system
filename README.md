# Facial Attendance System

A comprehensive facial recognition-based attendance system for student management.

## System Requirements

- **Python**: 3.8 or higher (3.14 recommended)
- **Operating System**: Windows, macOS, or Linux
- **RAM**: Minimum 4GB (8GB recommended)
- **Storage**: 500MB free space
- **Camera/Webcam**: Required for capturing student photos

### Dependencies
- Flask (Web framework)
- face_recognition (Face detection and recognition)
- OpenCV (Computer vision)
- pandas (Data manipulation)
- openpyxl (Excel file handling)

## Features

1. **Student Registration**: Register students with their face images (webcam or upload)
2. **Student Management**: View and delete registered students with complete data cleanup
3. **Automatic Attendance Marking**: Upload group photos to automatically detect and mark attendance
4. **Email Notifications**: Automatic email notifications sent to absent students
5. **Session-Based Excel Sheets**: Separate attendance sheets for each session (e.g., "Lecture 1.xlsx") with date-only column headers (e.g., "2024-12-01")
6. **Excel Auto-Clearing**: Excel sheet automatically clears when all students are deleted
7. **Session-based Tracking**: Track attendance for different sessions and dates
8. **Web Interface**: User-friendly web interface for complete attendance management

## Quick Start

### Option 1: Automated Setup (Recommended)
```bash
./setup.sh
./run.sh
```

### Option 2: Manual Setup

1. **Clone/Download the project** and navigate to the directory:
   ```bash
   cd facial-attendance-system
   ```

2. **Run the setup script** (creates virtual environment and installs dependencies):
   ```bash
   ./setup.sh
   ```

3. **Start the application**:
   ```bash
   ./run.sh
   ```

### Manual Installation (Advanced Users)

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Note for macOS Users**:
   If you encounter issues with `face_recognition`, you may need to install additional dependencies:
   ```bash
   brew install cmake
   pip install dlib
   ```

## Email Notifications

The system automatically sends email notifications to absent students. The system includes both **demo mode** (for testing) and **production mode** (for real emails).

### Current Configuration (Production Mode)
The system is currently configured for **production mode** which sends real emails:

```python
DEMO_MODE = False  # In app.py
```

⚠️ **IMPORTANT**: You must configure your Gmail credentials in `app.py` before using email notifications.

### Switching to Demo Mode (Optional)
If you want to test without sending real emails, you can switch to demo mode:

```python
DEMO_MODE = True  # In app.py
```

In demo mode, the system will:
- Show simulated email sending in the console
- Display "[DEMO MODE]" in success messages
- Log what emails would be sent

### Production Setup (Real Emails)

#### Option 1: Automated Setup (Recommended)
Run the email setup script:
```bash
python3 setup_email.py
```

This interactive script will:
- Guide you through Gmail app password setup
- Automatically configure your credentials in `app.py`
- Test the email configuration
- Send a test email to verify everything works

#### Option 2: Manual Setup
1. **Enable 2-Factor Authentication** on your Gmail account
2. **Generate an App Password**:
   - Go to [Google Account Settings](https://myaccount.google.com/)
   - Navigate to Security → 2-Step Verification → App passwords
   - Generate a new app password for "Mail"
   - Use the 16-character password (without spaces)

3. **Configure Email Settings** in `app.py`:
   ```python
   DEMO_MODE = False  # Set to False for real emails
   app.config['MAIL_USERNAME'] = 'your-gmail@gmail.com'      # Your Gmail address
   app.config['MAIL_PASSWORD'] = '16-character-app-password' # App password, not regular password
   app.config['MAIL_DEFAULT_SENDER'] = 'your-gmail@gmail.com' # Same as MAIL_USERNAME
   ```

#### Other Email Providers
Modify the SMTP settings in `app.py`:
- **Outlook/Hotmail**: `smtp-mail.outlook.com`, port 587
- **Yahoo**: `smtp.mail.yahoo.com`, port 587
- **Custom SMTP**: Update `MAIL_SERVER`, `MAIL_PORT`, and authentication details

### Email Content
Absent students receive professional emails with:
- Student name and session details
- Clear absent notification
- Instructions to contact instructor if there's an error
- Professional signature

### Important Notes
- **Security**: Never commit email credentials to version control
- **Testing**: Always test in demo mode first
- **Rate Limits**: Be aware of email provider sending limits (Gmail: 500/day)
- **Privacy**: Ensure compliance with your institution's privacy policies

## Usage

1. **Start the Application**:
   ```bash
   python3 app.py
   ```
   The application will run on `http://127.0.0.1:8080`

   Or use the provided run script:
   ```bash
   ./run.sh
   ```

2. **Register Students**:
   - Go to "Register Student" page
   - Enter roll number, name, and email
   - **Option 1 (Recommended)**: Use webcam to capture live image
     - Click "Start Webcam"
     - Allow camera permissions when prompted
     - Position face in frame and click "Capture Image"
   - **Option 2**: Upload an existing image file
   - Click "Register Student"

3. **Manage Students**:
   - Go to "View Students" page
   - View all registered students with their information
   - **Delete Students**: Click the red "Delete" button next to any student
     - **Warning**: This permanently removes the student and ALL their attendance records
     - Confirmation dialog will appear before deletion

3. **Mark Attendance**:
   - Go to "Mark Attendance" page
   - Enter session name (e.g., "Lecture 1")
   - Select date
   - Upload a group photo taken at the end of the session
   - Click "Process Attendance"

4. **View Results**:
   - The system will automatically detect faces in the group photo
   - Match them with registered students
   - Generate/update Excel sheet with attendance data
   - **Send email notifications** to absent students (if email is configured)
   - Display attendance summary with email notification status

5. **Download Attendance Sheet**:
   - Click "Download Session Attendance Sheet" to get the Excel file
   - Contains all attendance data organized by session and date

## Testing

### Run System Tests
```bash
python3 test_system.py
```

### Run Demo
```bash
python3 demo.py
```

The demo will create sample students, mark attendance, and generate an Excel sheet to demonstrate the full workflow.

### Run Student Deletion Test
```bash
python3 test_student_deletion.py
```

This tests the complete student deletion functionality including database cleanup and Excel sheet updates.

### Run Email Display Test
```bash
python3 test_email_display.py
```

This verifies that student emails are properly stored and displayed when viewing students.

### Run Email Notification Test
```bash
python3 test_email.py
```

This checks email configuration and tests the email sending function.

### Run Email Setup Script
```bash
python3 setup_email.py
```

This interactive script helps you configure Gmail credentials for sending real emails.

### Fix Email Configuration (If Using Regular Password)
```bash
python3 fix_email_config.py
```

This helps fix the Gmail app password issue and configures email properly.

### Run Email Diagnostic
```bash
python3 diagnose_email.py
```

This helps diagnose email configuration issues and provides troubleshooting tips.

### Run Email Notification Demo
```bash
python3 demo_email_notifications.py
```

This demonstrates the complete email notification workflow with sample student data.


## System Architecture

### Database Schema
- **students**: Stores student information and face encodings
- **attendance_sessions**: Tracks different attendance sessions
- **attendance_records**: Stores individual attendance records

### Key Components
- **DatabaseManager**: Handles all database operations
- **FaceProcessor**: Manages face detection and recognition
- **ExcelManager**: Creates and updates Excel sheets
- **Flask App**: Web interface for user interaction

## File Structure
```
facial-attendance-system/
├── app.py                         # Main Flask application
├── requirements.txt               # Python dependencies
├── setup.sh                       # Automated setup script
├── run.sh                         # Application launcher script
├── demo.py                        # System demonstration script
├── test_system.py                 # System validation tests
├── test_student_deletion.py       # Student deletion tests
├── test_email_display.py          # Email display verification tests
├── README.md                      # This documentation
├── database/
│   ├── __init__.py
│   └── database_setup.py         # Database management
├── face_recognition/
│   ├── __init__.py
│   └── face_processor.py         # Face detection and recognition
├── utils/
│   ├── __init__.py
│   └── excel_manager.py          # Excel file management
├── static/
│   ├── uploads/                  # Temporary uploaded files
│   └── registered_faces/         # Saved face images
├── templates/                    # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── register_student.html
│   ├── mark_attendance.html
│   ├── view_students.html
│   └── attendance_result.html
├── attendance_sheets/            # Generated Excel files
├── demo_sheets/                  # Demo Excel files
└── attendance.db                 # SQLite database
```

## Excel Attendance Sheet

The system generates Excel files for attendance tracking with the following structure:

### Features:
- **Session-Based Files**: Each attendance session creates an Excel file (e.g., `attendance_Lecture 1_2024-12-01.xlsx`)
- **Student Attendance**: Shows Present/Absent status for each registered student
- **Comprehensive Data**: Includes roll number, name, email, and attendance status

### Structure:
```
Roll Number | Name           | Email           | 2024-12-01 - Lecture 1
CS001       | Alice Johnson  | alice@test.com  | Present
CS002       | Bob Smith      | bob@test.com    | Absent
CS003       | Charlie Brown  | charlie@test.com| Present
```

### Benefits:
- Easy to track attendance for specific sessions
- Clear Present/Absent indicators
- Professional Excel format for record keeping

## Technical Details

- **Face Recognition**: Uses `face_recognition` library (based on dlib)
- **Database**: SQLite for simplicity and portability
- **Web Framework**: Flask with Bootstrap for UI
- **Excel Generation**: pandas and openpyxl for Excel file management

## Accuracy Considerations

- Ensure good lighting in photos
- Faces should be clearly visible and not obstructed
- Use high-quality images for better recognition
- The system works best with front-facing photos

## Troubleshooting

### Common Issues

1. **Face not detected**
   - Ensure the image has good lighting and the face is clearly visible
   - Make sure the face is not obstructed (glasses, masks, hats)
   - Use high-resolution images (at least 100x100 pixels)
   - For webcam: Position face centrally in the frame

2. **Webcam not working**
   - Ensure your browser supports camera access (Chrome, Firefox, Safari, Edge)
   - Grant camera permissions when prompted
   - Check that no other application is using the camera
   - Try refreshing the page and allowing permissions again
   - Make sure you're accessing via HTTPS or localhost

2. **Low recognition accuracy**
   - Try registering students with better quality images
   - Ensure consistent lighting conditions
   - Use front-facing photos with neutral expressions

3. **Multiple faces in registration**
   - Ensure only one face per registration image
   - Crop the image to show only the student's face

4. **Installation issues**
   - Make sure all dependencies are installed correctly
   - For macOS: `brew install cmake` then `pip install dlib`
   - Try running `pip install --upgrade pip setuptools wheel`

5. **Port already in use**
   - Change the port in `app.py` (line with `app.run()`)
   - Or kill the process using the port: `lsof -ti:8080 | xargs kill`

6. **Permission errors**
   - Run the application in a directory where you have write permissions
   - Check that the `static/uploads/` and `attendance_sheets/` directories exist

### Getting Help

If you encounter issues not covered here:
1. Run the demo: `python3 demo.py`
2. Check the system tests: `python3 test_system.py`
3. Review the application logs in the terminal
4. Ensure your Python version is 3.8+

## License

This project is for educational purposes.
