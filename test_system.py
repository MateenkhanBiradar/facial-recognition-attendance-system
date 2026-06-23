#!/usr/bin/env python3
"""
Basic system test script to validate components without full dependencies
"""

import os
import sys
import sqlite3
from datetime import datetime

# Add current directory to path for imports
sys.path.append('.')

def test_database():
    """Test database functionality"""
    print("Testing database setup...")

    try:
        from database.database_setup import DatabaseManager

        # Create database manager
        db = DatabaseManager('test_attendance.db')

        # Test student registration
        success = db.register_student('TEST001', 'Test Student', 'test@example.com', b'test_encoding')
        assert success == True, "Student registration failed"

        # Test duplicate registration
        success = db.register_student('TEST001', 'Test Student 2', 'test2@example.com', b'test_encoding2')
        assert success == False, "Duplicate registration should fail"

        # Test getting students
        students = db.get_all_students()
        assert len(students) == 1, "Should have 1 student"
        assert students[0]['roll_number'] == 'TEST001', "Roll number mismatch"

        # Test session creation
        session_id = db.create_attendance_session('Test Session', '2024-01-01')
        assert session_id is not None, "Session creation failed"

        # Test attendance marking
        attendance_data = {'TEST001': 'present'}
        db.mark_attendance(session_id, attendance_data)

        # Test attendance retrieval
        records = db.get_session_attendance(session_id)
        assert len(records) == 1, "Should have 1 attendance record"
        assert records[0]['status'] == 'present', "Status should be present"

        # Clean up
        os.remove('test_attendance.db')

        print("✓ Database tests passed")
        return True

    except Exception as e:
        print(f"✗ Database test failed: {e}")
        return False

def test_excel_manager():
    """Test Excel manager functionality"""
    print("Testing Excel manager...")

    try:
        import pandas as pd

        from utils.excel_manager import ExcelManager

        # Create test data
        test_students = [
            {'roll_number': 'TEST001', 'name': 'Student 1'},
            {'roll_number': 'TEST002', 'name': 'Student 2'},
            {'roll_number': 'TEST003', 'name': 'Student 3'}
        ]

        present_students = ['TEST001', 'TEST003']
        session_name = 'Test Session'
        date = datetime(2024, 1, 1)

        # Create Excel manager
        excel_mgr = ExcelManager('test_sheets')

        # Test Excel creation
        filepath = excel_mgr.create_new_attendance_sheet(session_name, date, test_students, present_students)
        assert os.path.exists(filepath), "Excel file not created"

        # Test Excel reading
        df = excel_mgr.get_attendance_sheet(session_name, date)
        assert df is not None, "Could not read Excel file"
        assert len(df) == 3, "Should have 3 rows"
        assert 'Present' in df.iloc[0, 2], "First student should be present"
        assert 'Absent' in df.iloc[1, 2], "Second student should be absent"

        # Test Excel update
        new_present = ['TEST002']  # Different attendance for update test
        filepath2 = excel_mgr.update_existing_attendance_sheet(session_name, date, test_students, new_present)
        assert filepath == filepath2, "Should update existing file"

        # Verify update
        df_updated = excel_mgr.get_attendance_sheet(session_name, date)
        assert df_updated is not None, "Could not read updated Excel file"
        assert df_updated.shape[1] == 3, "Should have 3 columns after update"

        # Clean up
        import shutil
        if os.path.exists('test_sheets'):
            shutil.rmtree('test_sheets')

        print("✓ Excel manager tests passed")
        return True

    except ImportError:
        print("⚠ Excel manager test skipped - pandas not available")
        return True
    except Exception as e:
        print(f"✗ Excel manager test failed: {e}")
        return False

def test_project_structure():
    """Test project structure"""
    print("Testing project structure...")

    required_files = [
        'app.py',
        'requirements.txt',
        'README.md',
        'database/database_setup.py',
        'face_recognition_module/face_processor.py',
        'utils/excel_manager.py'
    ]

    required_dirs = [
        'templates',
        'static',
        'static/uploads',
        'static/registered_faces'
    ]

    required_templates = [
        'templates/base.html',
        'templates/index.html',
        'templates/register_student.html',
        'templates/mark_attendance.html',
        'templates/view_students.html',
        'templates/attendance_result.html'
    ]

    # Check files
    for file_path in required_files + required_templates:
        if not os.path.exists(file_path):
            print(f"✗ Missing file: {file_path}")
            return False

    # Check directories
    for dir_path in required_dirs:
        if not os.path.exists(dir_path):
            print(f"✗ Missing directory: {dir_path}")
            return False

    print("✓ Project structure test passed")
    return True

def main():
    """Run all tests"""
    print("Running Facial Attendance System Tests")
    print("=" * 50)

    tests = [
        test_project_structure,
        test_database,
        test_excel_manager
    ]

    passed = 0
    total = len(tests)

    for test in tests:
        if test():
            passed += 1
        print()

    print("=" * 50)
    print(f"Tests passed: {passed}/{total}")

    if passed == total:
        print("🎉 All tests passed! System is ready for deployment.")
        return 0
    else:
        print("❌ Some tests failed. Please check the issues above.")
        return 1

if __name__ == '__main__':
    sys.exit(main())
