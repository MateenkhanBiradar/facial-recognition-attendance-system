#!/usr/bin/env python3
"""
Test script for session-based Excel sheet functionality
"""
import sys
import os
import tempfile

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.database_setup import DatabaseManager
from utils.excel_manager import ExcelManager

def test_session_based_excel_sheets():
    """Test session-based Excel sheet creation and updates"""
    print("📊 Testing Session-Based Excel Sheets")
    print("=" * 50)

    # Create temporary database and excel manager
    with tempfile.TemporaryDirectory() as temp_dir:
        db_path = os.path.join(temp_dir, 'test_session.db')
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

        # Test 1: Create new session sheet
        print("\n2. Creating first session sheet...")
        session1_name = "Lecture 1"
        session1_date = "2024-12-01"
        from datetime import datetime
        date1 = datetime.strptime(session1_date, '%Y-%m-%d').date()
        present1 = ['CS001', 'CS002']  # CS003 absent

        sheet1_path = excel_mgr.update_session_attendance_sheet(session1_name, date1, db.get_all_students(), present1)
        if sheet1_path and os.path.exists(sheet1_path):
            print(f"   ✓ Created session sheet: {os.path.basename(sheet1_path)}")
        else:
            print("   ✗ Failed to create session sheet")
            return False

        # Verify sheet contents
        import pandas as pd
        df1 = pd.read_excel(sheet1_path)
        expected_cols = ['Roll Number', 'Name', 'Email', session1_date]
        if set(df1.columns) == set(expected_cols):
            print(f"   ✓ Sheet has correct columns: {list(df1.columns)}")
        else:
            print(f"   ✗ Incorrect columns. Expected: {expected_cols}, Got: {list(df1.columns)}")
            return False

        # Test 2: Add date column to existing session (same session name, different date)
        print("\n3. Adding date column to existing session...")
        session2_date = "2024-12-08"  # Different date, same session name
        date2 = datetime.strptime(session2_date, '%Y-%m-%d').date()
        present2 = ['CS001', 'CS003']  # CS002 absent this time

        sheet2_path = excel_mgr.update_session_attendance_sheet(session1_name, date2, db.get_all_students(), present2)
        if sheet2_path == sheet1_path:  # Should be the same file
            print(f"   ✓ Updated existing session sheet: {os.path.basename(sheet2_path)}")
        else:
            print("   ✗ Should have updated existing sheet")
            return False

        # Verify updated sheet contents
        df2 = pd.read_excel(sheet2_path)
        expected_cols2 = ['Roll Number', 'Name', 'Email', session1_date, session2_date]
        if set(df2.columns) == set(expected_cols2):
            print(f"   ✓ Updated sheet has correct columns: {sorted(df2.columns)}")
        else:
            print(f"   ✗ Incorrect columns after update. Expected: {expected_cols2}, Got: {list(df2.columns)}")
            return False

        # Test 3: Create different session sheet
        print("\n4. Creating different session sheet...")
        session3_name = "Lab Session"
        session3_date = "2024-12-02"
        date3 = datetime.strptime(session3_date, '%Y-%m-%d').date()
        present3 = ['CS002', 'CS003']  # CS001 absent

        sheet3_path = excel_mgr.update_session_attendance_sheet(session3_name, date3, db.get_all_students(), present3)
        if sheet3_path and sheet3_path != sheet1_path and os.path.exists(sheet3_path):
            print(f"   ✓ Created different session sheet: {os.path.basename(sheet3_path)}")
        else:
            print("   ✗ Failed to create different session sheet")
            return False

        # Test 4: Case insensitive session matching
        print("\n5. Testing case insensitive session matching...")
        session4_name = "LECTURE 1"  # Different case, same session
        session4_date = "2024-12-15"
        date4 = datetime.strptime(session4_date, '%Y-%m-%d').date()
        present4 = ['CS001']  # Only CS001 present

        sheet4_path = excel_mgr.update_session_attendance_sheet(session4_name, date4, db.get_all_students(), present4)
        if sheet4_path == sheet1_path:  # Should match "Lecture 1" case insensitively
            print(f"   ✓ Case insensitive matching worked: {os.path.basename(sheet4_path)}")
        else:
            print("   ✗ Case insensitive matching failed")
            return False

        # Verify final sheet has all date columns
        df_final = pd.read_excel(sheet1_path)
        expected_final_cols = ['Roll Number', 'Name', 'Email', session1_date, session2_date, session4_date]
        if set(df_final.columns) == set(expected_final_cols):
            print(f"   ✓ Final sheet has all date columns: {sorted([c for c in df_final.columns if c != 'Roll Number' and c != 'Name' and c != 'Email'])}")
        else:
            print(f"   ✗ Final sheet missing columns. Expected: {expected_final_cols}, Got: {list(df_final.columns)}")
            return False

        # Test 5: Clear all session sheets when all students deleted
        print("\n6. Testing clear all session sheets...")
        # Delete all students
        print("   Deleting CS001...")
        success1 = db.delete_student('CS001')
        print(f"   CS001 deletion: {'✓' if success1 else '✗'}")

        print("   Deleting CS002...")
        success2 = db.delete_student('CS002')
        print(f"   CS002 deletion: {'✓' if success2 else '✗'}")

        print("   Deleting CS003...")
        success3 = db.delete_student('CS003')
        print(f"   CS003 deletion: {'✓' if success3 else '✗'}")

        remaining_students = db.get_all_students()
        print(f"   Remaining students in DB: {len(remaining_students)}")
        for student in remaining_students:
            print(f"     - {student['roll_number']}: {student['name']}")

        if not remaining_students:
            print("   ✓ All students deleted from database")

            # Remove students from all session sheets first
            excel_mgr.remove_student_from_all_session_sheets('CS001')
            excel_mgr.remove_student_from_all_session_sheets('CS002')
            excel_mgr.remove_student_from_all_session_sheets('CS003')

            # Clear all session sheets
            clear_success = excel_mgr.clear_all_session_sheets()
            if clear_success:
                print("   ✓ All session sheets cleared")
            else:
                print("   ✗ Failed to clear session sheets")
                return False
        else:
            print(f"   ✗ Still have {len(remaining_students)} students in database")
            return False

        # Verify sheets are cleared but exist with headers
        cleared_sheets = 0
        total_sheets = 0

        for filename in os.listdir(excel_dir):
            if filename.lower().endswith('.xlsx'):
                filepath = os.path.join(excel_dir, filename)
                df_clear = pd.read_excel(filepath)
                total_sheets += 1

                # Check if sheet has only headers and no data
                if len(df_clear) == 0 and set(df_clear.columns) == {'Roll Number', 'Name', 'Email'}:
                    cleared_sheets += 1

        if cleared_sheets == total_sheets:
            print(f"   ✓ All {cleared_sheets} session sheets cleared (headers preserved)")
        else:
            print(f"   ✗ Only {cleared_sheets}/{total_sheets} sheets properly cleared")
            return False

        return True

def main():
    print("Testing Session-Based Excel Sheet Functionality")
    print("=" * 60)

    if test_session_based_excel_sheets():
        print("\n🎉 All session-based Excel sheet tests passed!")
        print("✅ Session sheets are created correctly")
        print("✅ Date columns are added to existing sessions")
        print("✅ Case insensitive session matching works")
        print("✅ Student deletion works across all session sheets")
        print("✅ All sheets are cleared when no students remain")
        return 0
    else:
        print("\n❌ Session-based Excel sheet tests failed")
        return 1

if __name__ == '__main__':
    sys.exit(main())
