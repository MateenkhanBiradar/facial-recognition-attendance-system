from flask import Flask, render_template, request, redirect, url_for, flash, send_file
import os
from datetime import datetime
from werkzeug.utils import secure_filename
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from database.database_setup import DatabaseManager
from face_recognition_module.face_processor import FaceProcessor
from utils.excel_manager import ExcelManager

app = Flask(__name__)
app.config['SECRET_KEY'] = 'facial_attendance_system_secret_key'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['REGISTERED_FACES_FOLDER'] = 'static/registered_faces'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Email configuration
# IMPORTANT: Configure these settings before using the email functionality

# Email mode configuration
# Set to True for demo/testing (simulates emails), False for production (sends real emails)
DEMO_MODE = False  # CHANGED: Now set to send REAL emails

if DEMO_MODE:
    # Demo mode - simulates email sending without real credentials
    app.config['MAIL_SERVER'] = 'demo.smtp.server'
    app.config['MAIL_PORT'] = 587
    app.config['MAIL_USE_TLS'] = True
    app.config['MAIL_USERNAME'] = 'adityarevankar96@gmail.com'
    app.config['MAIL_PASSWORD'] = 'ejhhjjnldccznkkh'
    app.config['MAIL_DEFAULT_SENDER'] = 'adityarevankar96@gmail.com'
else:
    # PRODUCTION EMAIL CONFIGURATION - REQUIRED FOR REAL EMAILS
    # IMPORTANT: Replace these with your actual Gmail credentials
    app.config['MAIL_SERVER'] = 'smtp.gmail.com'
    app.config['MAIL_PORT'] = 587
    app.config['MAIL_USE_TLS'] = True

    # YOUR GMAIL CREDENTIALS - UPDATE THESE LINES:
    app.config['MAIL_USERNAME'] = 'adityarevankar96@gmail.com'      # Replace with your Gmail address
    app.config['MAIL_PASSWORD'] = 'ejhhjjnldccznkkh' # Replace with Gmail app password (NOT your regular password)
    app.config['MAIL_DEFAULT_SENDER'] = 'adityarevankar96@gmail.com' # Same as MAIL_USERNAME

    # GMAIL APP PASSWORD SETUP INSTRUCTIONS:
    # 1. Enable 2-Factor Authentication on your Gmail account
    # 2. Go to https://myaccount.google.com/security
    # 3. Click on "2-Step Verification" → "App passwords"
    # 4. Select "Mail" and "Other (custom name)"
    # 5. Enter "Facial Attendance System" as the name
    # 6. Copy the 16-character password (ignore spaces)
    # 7. Replace 'your-16-char-app-password' above with this password

# Initialize components
db_manager = DatabaseManager()
face_processor = FaceProcessor()
excel_manager = ExcelManager()

# Create necessary directories
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['REGISTERED_FACES_FOLDER'], exist_ok=True)

# Allowed file extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def send_absent_notification(student_email, student_name, session_name, date):
    """Send email notification to absent student"""
    try:
        # Create message
        msg = MIMEMultipart()
        msg['From'] = app.config['MAIL_DEFAULT_SENDER']
        msg['To'] = student_email
        msg['Subject'] = f'Attendance Notification - Absent for {session_name}'

        # Email body
        body = f"""
        Dear {student_name},

        This is an automated notification from the Facial Attendance System.

        You have been marked as ABSENT for the following class:

        Session: {session_name}
        Date: {date}

        If you believe this is an error, please contact your instructor immediately.

        Regards,
        Facial Attendance System
        """

        msg.attach(MIMEText(body, 'plain'))

        if DEMO_MODE:
            # Demo mode: Simulate email sending
            print(f"📧 [DEMO MODE] Would send absent notification to {student_email} for {student_name}")
            print(f"   Subject: {msg['Subject']}")
            print(f"   Body preview: {body.strip()[:100]}...")
            # Simulate some processing time
            import time
            time.sleep(0.1)
            return True
        else:
            # Real email mode: Actually send the email
            # Create SMTP session
            server = smtplib.SMTP(app.config['MAIL_SERVER'], app.config['MAIL_PORT'])
            server.starttls()
            server.login(app.config['MAIL_USERNAME'], app.config['MAIL_PASSWORD'])

            # Send email
            server.sendmail(app.config['MAIL_DEFAULT_SENDER'], student_email, msg.as_string())
            server.quit()

            print(f"✅ Absent notification sent to {student_email} for {student_name}")
            return True

    except Exception as e:
        print(f"❌ Failed to send absent notification to {student_email}: {str(e)}")
        return False

@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')

@app.route('/register_student', methods=['GET', 'POST'])
def register_student():
    """Student registration page"""
    if request.method == 'POST':
        roll_number = request.form['roll_number'].strip()
        name = request.form['name'].strip()
        email = request.form['email'].strip()

        # Check if all fields are provided
        if not roll_number or not name:
            flash('Roll number and name are required', 'error')
            return redirect(request.url)

        # Check if image is provided (either webcam capture or file upload)
        face_image_data = request.form.get('face_image_data', '').strip()
        has_webcam_image = bool(face_image_data and face_image_data.startswith('data:image'))

        file_upload = request.files.get('face_image_file')
        has_file_upload = file_upload and file_upload.filename and allowed_file(file_upload.filename)

        if not has_webcam_image and not has_file_upload:
            flash('Face image is required. Please use webcam or upload a file.', 'error')
            return redirect(request.url)

        # Handle webcam image (base64)
        if has_webcam_image:
            try:
                # Extract base64 data (remove 'data:image/jpeg;base64,' prefix)
                import base64
                from PIL import Image
                import io

                image_data = face_image_data.split(',')[1]
                # Decode base64 to image
                image_bytes = base64.b64decode(image_data)
                image = Image.open(io.BytesIO(image_bytes))

                # Save as temporary file
                filename = secure_filename(f"{roll_number}_webcam_capture.jpg")
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                image.save(filepath, 'JPEG')

            except Exception as e:
                flash(f'Error processing webcam image: {str(e)}', 'error')
                return redirect(request.url)

        # Handle file upload
        elif has_file_upload:
            filename = secure_filename(f"{roll_number}_{file_upload.filename}")
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file_upload.save(filepath)

        # Process face encoding
        face_encoding = face_processor.encode_face_from_image(filepath)

        if face_encoding is None:
            flash('Could not detect a face in the image. Please try again with better lighting and positioning.', 'error')
            os.remove(filepath)
            return redirect(request.url)

        # Register student in database
        success = db_manager.register_student(roll_number, name, email, face_encoding)

        if success:
            # Save face image for reference
            saved_path = face_processor.save_face_image(filepath, roll_number, app.config['REGISTERED_FACES_FOLDER'])
            flash(f'Student {name} (Roll: {roll_number}) registered successfully!', 'success')
        else:
            flash(f'Student with roll number {roll_number} already exists!', 'error')

        # Clean up uploaded file
        os.remove(filepath)

        return redirect(request.url)

    return render_template('register_student.html')

@app.route('/mark_attendance', methods=['GET', 'POST'])
def mark_attendance():
    """Attendance marking page"""
    if request.method == 'POST':
        session_name = request.form['session_name'].strip()
        date_str = request.form['date']

        # Validate inputs
        if not session_name or not date_str:
            flash('Session name and date are required', 'error')
            return redirect(request.url)

        try:
            date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            flash('Invalid date format', 'error')
            return redirect(request.url)

        # Check if group image is provided
        if 'group_image' not in request.files:
            flash('Group image is required', 'error')
            return redirect(request.url)

        file = request.files['group_image']
        if file.filename == '':
            flash('No image selected', 'error')
            return redirect(request.url)


        if file and allowed_file(file.filename):
            filename = secure_filename(f"group_{session_name}_{date_str}_{file.filename}")
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)

            # Get all registered students
            all_students = db_manager.get_all_students()

            if not all_students:
                flash('No students registered in the system', 'error')
                os.remove(filepath)
                return redirect(request.url)

            # Load known faces
            face_processor.load_known_faces(all_students)

            # Process group image
            present_students = face_processor.process_group_image(filepath)
            print(f"Face recognition results: {len(present_students)} students recognized: {present_students}")

            # Create or update attendance session
            session_id = db_manager.check_session_exists(session_name, date_str)
            if session_id is None:
                session_id = db_manager.create_attendance_session(session_name, date_str)

            # Prepare attendance data (all students present/absent)
            attendance_data = {}
            for student in all_students:
                roll_number = student['roll_number']
                status = 'present' if roll_number in present_students else 'absent'
                attendance_data[roll_number] = status

            # Mark attendance in database
            db_manager.mark_attendance(session_id, attendance_data)

            # Send email notifications to absent students
            absent_count = 0
            email_success_count = 0
            for student in all_students:
                if student['roll_number'] not in present_students:
                    if student.get('email'):
                        if send_absent_notification(student['email'], student['name'], session_name, date_str):
                            email_success_count += 1
                        absent_count += 1

            if absent_count > 0:
                mode_indicator = "[DEMO]" if DEMO_MODE else ""
                print(f"📧 {mode_indicator} Sent {email_success_count}/{absent_count} absent notifications for {session_name} on {date_str}")

            # Generate/update session-based Excel sheet
            excel_path = excel_manager.update_session_attendance_sheet(
                session_name, date, all_students, present_students
            )

            # Generate summary
            summary = excel_manager.generate_class_summary(
                session_name, date, all_students, present_students
            )

            # Update flash message based on demo mode
            if DEMO_MODE:
                flash(f'Attendance marked successfully! Present: {summary["present_count"]}, Absent: {summary["absent_count"]}. [DEMO MODE] Email notifications simulated for {email_success_count} absent students.', 'info')
            else:
                flash(f'Attendance marked successfully! Present: {summary["present_count"]}, Absent: {summary["absent_count"]}. Email notifications sent to {email_success_count} absent students.', 'success')

            # Clean up uploaded file
            os.remove(filepath)

            return render_template('attendance_result.html',
                                 summary=summary,
                                 present_students=[s for s in all_students if s['roll_number'] in present_students],
                                 absent_students=[s for s in all_students if s['roll_number'] not in present_students])

        return redirect(request.url)

    return render_template('mark_attendance.html')

@app.route('/view_students')
def view_students():
    """View all registered students"""
    students = db_manager.get_all_students()

    # Add face image existence check for each student
    for student in students:
        face_image_path = os.path.join(app.config['REGISTERED_FACES_FOLDER'], f"{student['roll_number']}.jpg")
        student['face_image'] = os.path.exists(face_image_path)

    return render_template('view_students.html', students=students)

@app.route('/download_excel/<session_name>')
def download_excel(session_name):
    """Download session-based attendance Excel sheet"""
    try:
        filename = excel_manager.generate_excel_filename(session_name)
        filepath = os.path.join(excel_manager.excel_dir, filename)

        if os.path.exists(filepath):
            return send_file(filepath, as_attachment=True, download_name=filename)
        else:
            flash(f'Attendance sheet for session "{session_name}" not found', 'error')
            return redirect(url_for('index'))
    except Exception as e:
        flash(f'Error downloading attendance sheet for session "{session_name}"', 'error')
        return redirect(url_for('index'))

@app.route('/delete_student/<roll_number>', methods=['POST'])
def delete_student(roll_number):
    """Delete a registered student and all their attendance records"""
    try:
        success = db_manager.delete_student(roll_number)

        if success:
            # Remove associated files (face image)
            face_image_path = os.path.join(app.config['REGISTERED_FACES_FOLDER'], f"{roll_number}.jpg")
            if os.path.exists(face_image_path):
                os.remove(face_image_path)

            # Remove student from all Excel sheets
            excel_manager.remove_students_from_all_sheets([roll_number])

            # Check if all students have been deleted
            remaining_students = db_manager.get_all_students()
            if not remaining_students:
                # All students deleted - clear any remaining Excel sheets
                excel_manager.clear_all_session_sheets()
                flash(f'Student {roll_number} deleted successfully! All students have been removed, so all attendance sheets have been cleared.', 'success')
            else:
                flash(f'Student {roll_number} deleted successfully! Removed from database and all attendance sheets.', 'success')
        else:
            flash(f'Student {roll_number} not found or could not be deleted.', 'error')

    except Exception as e:
        flash(f'Error deleting student: {str(e)}', 'error')

    return redirect(url_for('view_students'))



if __name__ == '__main__':
    app.run(host='127.0.0.1', port=8080)
