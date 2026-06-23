# Component Interaction Diagram

## 🔄 System Component Interactions

```
┌─────────────────┐    HTTP     ┌─────────────────┐
│   Web Browser   │◄────────────┤    Flask App    │
│                 │             │    (app.py)     │
└─────────────────┘             └─────────────────┘
                                   │      ▲
                                   │      │
                                   ▼      │
┌─────────────────┐    Business    ┌─────────────────┐
│ Business Logic  │◄───────────────┤  Email Service  │
│   Components    │    Logic       │                 │
└─────────────────┘                └─────────────────┘
          │                               ▲
          │                               │
          ▼                               │
┌─────────────────┐    Data Access ┌─────────────────┐
│  Data Access    │◄───────────────┤   Gmail SMTP    │
│    Layer        │                │    Server       │
└─────────────────┘                └─────────────────┘
```

## 📋 Detailed Interaction Flows

### 1. Student Registration Flow

```
1. User submits registration form (Browser → Flask)
   POST /register_student
   Data: roll_number, name, email, face_image

2. Flask validates input and processes image
   app.py → face_processor.encode_face_from_image()

3. Face encoding generated
   face_processor.py → returns face_encoding

4. Student data stored in database
   app.py → database_manager.register_student()

5. Face image saved to filesystem
   app.py → face_processor.save_face_image()

6. Success response sent to user
   Flask → Browser (redirect with flash message)
```

### 2. Attendance Marking Flow

```
1. User uploads group image (Browser → Flask)
   POST /mark_attendance
   Data: session_name, date, group_image

2. Flask retrieves all registered students
   app.py → database_manager.get_all_students()

3. Face processor loads known faces
   app.py → face_processor.load_known_faces()

4. Group image processed for face recognition
   app.py → face_processor.process_group_image()

5. Attendance session created (if needed)
   app.py → database_manager.create_attendance_session()

6. Attendance marked in database
   app.py → database_manager.mark_attendance()

7. Excel sheet updated
   app.py → excel_manager.update_session_attendance_sheet()

8. Email notifications sent to absent students
   app.py → send_absent_notification() → Gmail SMTP

9. Results displayed to user
   Flask → Browser (attendance_result.html)
```

### 3. Student Management Flow

```
1. User requests student list (Browser → Flask)
   GET /view_students

2. Flask retrieves student data
   app.py → database_manager.get_all_students()

3. Face image existence checked
   app.py → filesystem check (registered_faces/)

4. Student list rendered
   Flask → Browser (view_students.html)
```

### 4. Student Deletion Flow

```
1. User deletes student (Browser → Flask)
   POST /delete_student/<roll_number>

2. Student removed from database (cascading delete)
   app.py → database_manager.delete_student()

3. Associated face image deleted
   app.py → filesystem delete (registered_faces/)

4. Student removed from all Excel sheets
   app.py → excel_manager.remove_students_from_all_sheets()

5. Success response sent to user
   Flask → Browser (redirect with flash message)
```

### 5. Excel Download Flow

```
1. User requests Excel download (Browser → Flask)
   GET /download_excel/<session_name>

2. Excel file path generated
   app.py → excel_manager.generate_excel_filename()

3. File existence verified
   app.py → filesystem check (attendance_sheets/)

4. File served for download
   Flask → Browser (file download)
```

## 🔧 Component Dependencies

### Flask App (app.py)
**Depends on:**
- DatabaseManager (database operations)
- FaceProcessor (face recognition)
- ExcelManager (report generation)
- Email service functions
- Flask templates
- File system (uploads, registered_faces)

### DatabaseManager (database_setup.py)
**Depends on:**
- SQLite3 library
- File system (for database file)

**Used by:**
- Flask app routes
- Excel manager (for data retrieval)

### FaceProcessor (face_processor.py)
**Depends on:**
- face_recognition library
- OpenCV (cv2)
- NumPy
- PIL (Pillow)
- File system (for image operations)

**Used by:**
- Flask app (registration and attendance)

### ExcelManager (excel_manager.py)
**Depends on:**
- pandas library
- openpyxl library
- File system (for Excel files)
- DatabaseManager (for data retrieval)

**Used by:**
- Flask app (report generation and updates)

## 🌐 External Service Interactions

### Gmail SMTP Service
**Interaction Pattern:**
- Connection established on demand
- Authentication using App Password
- Email sent per absent student
- Connection closed after sending

**Error Handling:**
- Network timeouts
- Authentication failures
- Invalid email addresses

### File System Operations
**Directories Managed:**
- `static/uploads/` - Temporary file storage
- `static/registered_faces/` - Permanent face images
- `attendance_sheets/` - Generated reports

**Operations:**
- File creation, reading, writing, deletion
- Directory creation and cleanup
- File existence checks

## ⚡ Performance Considerations

### Synchronous Operations
- Face encoding (1-2 seconds per face)
- Database operations (< 0.1 seconds)
- Excel generation (0.2-1.0 seconds)
- Email sending (1-3 seconds per email)

### Potential Bottlenecks
- Face recognition processing (CPU intensive)
- Email sending (network dependent)
- Large Excel file generation
- Database locks (SQLite limitations)

### Optimization Strategies
- Face encoding caching during sessions
- Batch email processing
- Lazy loading of face images
- Database connection pooling (for future scaling)

## 🔒 Security Interaction Points

### Input Validation
- File upload validation (Flask app)
- Email format validation (Flask app)
- SQL injection prevention (DatabaseManager)

### Authentication
- Gmail App Password validation
- File system permission checks

### Data Protection
- Face encoding encryption (future enhancement)
- Secure file handling
- Error message sanitization

---

*This interaction diagram shows how components communicate and depend on each other within the Facial Attendance System architecture.*
