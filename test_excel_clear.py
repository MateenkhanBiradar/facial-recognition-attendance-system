#!/usr/bin/env python3
"""
Test script for Excel sheet clearing when all students are deleted
"""
import sys
import os
import tempfile
from datetime import date

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.database_setup import DatabaseManager
from utils.excel_manager import ExcelManager

def test_excel_clear_when_all_students_deleted():
    """Test that Excel sheet is cleared when all students are deleted"""
    print("🧹 Testing Excel Sheet Clearing When All Students Deleted")
    print("=" * 60)

    # Create temporary database and excel manager
    with tempfile.TemporaryDirectory() as temp_dir:
        db_path = os.path.join(temp_dir, 'test_clear.db')
        excel_dir = os.path.join(temp_dir, 'excel_sheets')

        db = DatabaseManager(db_path)
        excel_mgr = ExcelManager(excel_dir)

        # Register test students
        students_data = [
            ('CS001', 'Alice Johnson', 'alice@example.com'),
            ('CS002', 'Bob Smith', 'bob@example.com'),
            ('CS003', 'Charlie Brown', 'charlie@example.com')
        ]

        print("1. Registering students...")
        for roll, name, email in students_data:
            success = db.register_student(roll, name, email, f"face_encoding_{roll}".encode())
            print(f"   {'✓' if success else '✗'} {roll}: {name}")

        # Create attendance session and mark attendance
        print("\n2. Creating attendance session and marking attendance...")
        test_date = date(2024, 12, 1)
        session_id = db.create_attendance_session("Test Session", test_date.isoformat())

        attendance_data = {}
        for roll, _, _ in students_data:
            attendance_data[roll] = 'present'

        db.mark_attendance(session_id, attendance_data)

        # Generate master attendance sheet
        master_path = excel_mgr.update_master_attendance_sheet(db, "Test Session", test_date, ['CS001', 'CS002', 'CS003'])
        if master_path:
            print(f"   ✓ Master sheet generated: {os.path.basename(master_path)}")
        else:
            print("   ✗ Failed to generate master sheet")
            return False

        # Verify initial sheet has data
        print("\n3. Verifying initial master sheet has data...")
        import pandas as pd
        if os.path.exists(master_path):
            df = pd.read_excel(master_path)
            initial_rows = len(df)
            print(f"   ✓ Initial sheet has {initial_rows} rows")

            if initial_rows > 0:
                print("   ✓ Sheet contains student data")
            else:
                print("   ✗ Sheet should have student data initially")
                return False
        else:
            print("   ✗ Master sheet not found")
            return False

        # Delete students one by one, checking Excel sheet after each deletion
        print("\n4. Deleting students one by one...")

        # Delete first student (CS001)
        success1 = db.delete_student('CS001')
        if success1:
            excel_mgr.remove_student_from_master_sheet('CS001')
            print("   ✓ Deleted CS001")
        else:
            print("   ✗ Failed to delete CS001")
            return False

        # Check that sheet still has 2 students
        df = pd.read_excel(master_path)
        if len(df) == 2:
            print("   ✓ Sheet now has 2 students (CS001 removed)")
        else:
            print(f"   ✗ Expected 2 students, found {len(df)}")
            return False

        # Delete second student (CS002)
        success2 = db.delete_student('CS002')
        if success2:
            excel_mgr.remove_student_from_master_sheet('CS002')
            print("   ✓ Deleted CS002")
        else:
            print("   ✗ Failed to delete CS002")
            return False

        # Check that sheet still has 1 student
        df = pd.read_excel(master_path)
        if len(df) == 1:
            print("   ✓ Sheet now has 1 student (CS002 removed)")
        else:
            print(f"   ✗ Expected 1 student, found {len(df)}")
            return False

        # Delete last student (CS003) - this should clear the entire sheet
        print("\n5. Deleting last student (should clear entire Excel sheet)...")
        success3 = db.delete_student('CS003')

        if success3:
            # Check remaining students (should be empty)
            remaining_students = db.get_all_students()
            if not remaining_students:
                print("   ✓ All students deleted from database")

                # Clear the master attendance sheet
                clear_success = excel_mgr.clear_master_attendance_sheet()
                if clear_success:
                    print("   ✓ Master attendance sheet cleared")
                else:
                    print("   ✗ Failed to clear master attendance sheet")
                    return False
            else:
                print(f"   ✗ Expected 0 students in database, found {len(remaining_students)}")
                return False
        else:
            print("   ✗ Failed to delete CS003")
            return False

        # Verify that Excel sheet is cleared but still exists with headers
        print("\n6. Verifying Excel sheet is cleared but maintains structure...")
        if os.path.exists(master_path):
            df = pd.read_excel(master_path)
            print(f"   ✓ Excel file still exists with {len(df)} rows")

            # Check that it has the expected column headers but no data
            expected_columns = ['Roll Number', 'Name', 'Email', 'Registration Date']
            actual_columns = list(df.columns)

            if set(expected_columns) == set(actual_columns):
                print("   ✓ Excel sheet has correct column headers")

                if len(df) == 0:
                    print("   ✓ Excel sheet has no data rows (completely cleared)")
                else:
                    print(f"   ✗ Expected 0 data rows, found {len(df)}")
                    return False
            else:
                print("   ✗ Excel sheet column headers incorrect")
                print(f"     Expected: {expected_columns}")
                print(f"     Actual: {actual_columns}")
                return False
        else:
            print("   ✗ Excel file no longer exists after clearing")
            return False

        # Test edge case: deleting from already empty sheet
        print("\n7. Testing edge case: clearing already empty sheet...")
        clear_success_again = excel_mgr.clear_master_attendance_sheet()
        if clear_success_again:
            print("   ✓ Successfully cleared already empty sheet")
        else:
            print("   ✗ Failed to clear already empty sheet")
            return False

        return True

def main():
    print("Testing Excel Sheet Clearing When All Students Are Deleted")
    print("=" * 70)

    if test_excel_clear_when_all_students_deleted():
        print("\n🎉 All tests passed!")
        print("✅ Excel sheet is properly cleared when all students are deleted")
        print("✅ Sheet structure is maintained (headers preserved)")
        print("✅ No student data remains in the Excel file")
        return 0
    else:
        print("\n❌ Tests failed")
        return 1

if __name__ == '__main__':
    sys.exit(main())
