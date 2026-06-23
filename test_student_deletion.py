#!/usr/bin/env python3
"""
Test script for student deletion functionality
"""
import sys
import os
import tempfile
from datetime import date

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.database_setup import DatabaseManager
from utils.excel_manager import ExcelManager

def test_student_deletion():
    """Test complete student deletion functionality"""
    print("🗑️  Testing Student Deletion Functionality")
    print("=" * 50)

    # Create temporary database and excel manager
    with tempfile.TemporaryDirectory() as temp_dir:
        db_path = os.path.join(temp_dir, 'test_delete.db')
        excel_dir = os.path.join(temp_dir, 'excel_sheets')

        db = DatabaseManager(db_path)
        excel_mgr = ExcelManager(excel_dir)

        # Register test students
        students_data = [
            ('CS001', 'Alice Johnson', 'alice@example.com'),
            ('CS002', 'Bob Smith', 'bob@example.com'),
            ('CS003', 'Charlie Brown', 'charlie@example.com'),
            ('CS004', 'Diana Prince', 'diana@example.com')
        ]

        print("1. Registering students...")
        for roll, name, email in students_data:
            success = db.register_student(roll, name, email, f"face_encoding_{roll}".encode())
            print(f"   {'✓' if success else '✗'} {roll}: {name}")

        # Create attendance sessions
        print("\n2. Creating attendance sessions...")
        sessions = [
            ('Lecture 1', date(2024, 12, 1)),
            ('Lab 1', date(2024, 12, 2)),
            ('Lecture 2', date(2024, 12, 3))
        ]

        for session_name, session_date in sessions:
            session_id = db.create_attendance_session(session_name, session_date.isoformat())
            print(f"   ✓ Created session: {session_name} ({session_date})")

        # Mark attendance for all students
        print("\n3. Marking attendance for all sessions...")
        all_students = db.get_all_students()
        for session_name, session_date in sessions:
            attendance_data = {}
            for student in all_students:
                roll_number = student['roll_number']
                # Make some students absent in some sessions
                status = 'present' if roll_number != 'CS004' or session_name != 'Lecture 1' else 'absent'
                attendance_data[roll_number] = status

            session_id = db.check_session_exists(session_name, session_date.isoformat())
            db.mark_attendance(session_id, attendance_data)
            print(f"   ✓ Marked attendance for: {session_name}")

        # Generate master attendance sheet
        print("\n4. Generating master attendance sheet...")
        master_path = excel_mgr.generate_master_attendance_sheet(db)
        if master_path:
            print(f"   ✓ Master sheet generated: {os.path.basename(master_path)}")
        else:
            print("   ✗ Failed to generate master sheet")
            return False

        # Verify initial data
        initial_students = db.get_all_students()
        print(f"\n5. Initial state: {len(initial_students)} students")

        # Get all sessions
        all_sessions = db.get_all_sessions()
        print(f"   {len(all_sessions)} attendance sessions")

        # Test deletion of one student
        student_to_delete = 'CS002'  # Bob Smith
        print(f"\n6. Deleting student {student_to_delete}...")

        # Delete student
        success = db.delete_student(student_to_delete)
        if success:
            print(f"   ✓ Student {student_to_delete} deleted from database")
        else:
            print(f"   ✗ Failed to delete student {student_to_delete}")
            return False

        # Update master sheet to remove student
        excel_success = excel_mgr.remove_student_from_master_sheet(student_to_delete)
        if excel_success:
            print(f"   ✓ Student {student_to_delete} removed from master attendance sheet")
        else:
            print(f"   ✗ Failed to remove student {student_to_delete} from Excel sheet")
            return False

        # Verify deletion
        print("\n7. Verifying deletion...")

        # Check database
        remaining_students = db.get_all_students()
        if len(remaining_students) == 3:
            print("   ✓ Database: 3 students remaining")
        else:
            print(f"   ✗ Database: Expected 3 students, found {len(remaining_students)}")
            return False

        # Check that deleted student is not in the list
        deleted_found = any(s['roll_number'] == student_to_delete for s in remaining_students)
        if not deleted_found:
            print("   ✓ Database: Deleted student no longer in list")
        else:
            print("   ✗ Database: Deleted student still in list")
            return False

        # Check that attendance records are also deleted
        attendance_records = db.get_all_student_attendance(student_to_delete)
        if len(attendance_records) == 0:
            print("   ✓ Database: All attendance records for deleted student removed")
        else:
            print(f"   ✗ Database: Found {len(attendance_records)} attendance records for deleted student")
            return False

        # Check Excel sheet
        if os.path.exists(master_path):
            import pandas as pd
            df = pd.read_excel(master_path)

            # Check row count
            if len(df) == 3:
                print("   ✓ Excel: 3 students remaining in master sheet")
            else:
                print(f"   ✗ Excel: Expected 3 rows, found {len(df)}")
                return False

            # Check that deleted student is not in the sheet
            deleted_in_excel = student_to_delete in df['Roll Number'].values
            if not deleted_in_excel:
                print("   ✓ Excel: Deleted student no longer in master attendance sheet")
            else:
                print("   ✗ Excel: Deleted student still in master attendance sheet")
                return False

            # Check that columns are intact
            expected_cols = ['Roll Number', 'Name', 'Email', 'Registration Date'] + \
                          [f"{s['date']} - {s['session_name']}" for s in all_sessions]
            actual_cols = list(df.columns)
            if set(expected_cols) == set(actual_cols):
                print("   ✓ Excel: All session columns preserved")
            else:
                print("   ✗ Excel: Session columns modified")
                return False

        # Test deleting non-existent student
        print("\n8. Testing deletion of non-existent student...")
        nonexistent_success = db.delete_student('NONEXISTENT')
        if not nonexistent_success:
            print("   ✓ Database: Correctly handled deletion of non-existent student")
        else:
            print("   ✗ Database: Incorrectly reported success for non-existent student")
            return False

        return True

def main():
    print("Testing Student Deletion with Data Integrity Preservation")
    print("=" * 65)

    if test_student_deletion():
        print("\n🎉 All tests passed!")
        print("✅ Student deletion works correctly")
        print("✅ Attendance records are properly removed")
        print("✅ Master attendance sheet is updated")
        print("✅ Data integrity is maintained")
        return 0
    else:
        print("\n❌ Tests failed")
        return 1

if __name__ == '__main__':
    sys.exit(main())
