#!/usr/bin/env python3
"""
Test script for master attendance sheet functionality
"""
import sys
import os
import tempfile
from datetime import datetime, date

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.database_setup import DatabaseManager
from utils.excel_manager import ExcelManager
import pandas as pd

def test_master_attendance_sheet():
    """Test that master attendance sheet preserves historical data"""
    print("🗂️  Testing Master Attendance Sheet")
    print("=" * 50)

    # Create temporary database and excel manager
    with tempfile.TemporaryDirectory() as temp_dir:
        db_path = os.path.join(temp_dir, 'test_master.db')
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

        # Simulate multiple attendance sessions
        sessions = [
            {
                'name': 'Lecture 1',
                'date': date(2024, 12, 1),
                'present': ['CS001', 'CS002', 'CS003']  # CS004 absent
            },
            {
                'name': 'Lab Session 1',
                'date': date(2024, 12, 2),
                'present': ['CS001', 'CS004']  # CS002, CS003 absent
            },
            {
                'name': 'Lecture 2',
                'date': date(2024, 12, 3),
                'present': ['CS001', 'CS002', 'CS003', 'CS004']  # All present
            }
        ]

        print("\n2. Simulating attendance sessions...")
        all_students = db.get_all_students()

        for session in sessions:
            print(f"\n   Processing: {session['name']} ({session['date']})")

            # Create session
            session_id = db.create_attendance_session(session['name'], session['date'].isoformat())

            # Mark attendance
            attendance_data = {}
            for student in all_students:
                roll_number = student['roll_number']
                status = 'present' if roll_number in session['present'] else 'absent'
                attendance_data[roll_number] = status

            db.mark_attendance(session_id, attendance_data)

            # Update master sheet
            excel_path = excel_mgr.update_master_attendance_sheet(
                db, session['name'], session['date'], session['present']
            )

            if excel_path:
                print(f"   ✓ Updated master sheet: {os.path.basename(excel_path)}")
            else:
                print("   ✗ Failed to update master sheet")
                return False

        # Verify master sheet contents
        print("\n3. Verifying master attendance sheet...")

        master_file = os.path.join(excel_dir, 'master_attendance_sheet.xlsx')
        if not os.path.exists(master_file):
            print("✗ Master attendance sheet not found")
            return False

        try:
            df = pd.read_excel(master_file)
            print(f"✓ Master sheet loaded with {len(df)} rows and {len(df.columns)} columns")

            # Check basic structure
            expected_base_cols = ['Roll Number', 'Name', 'Email', 'Registration Date']
            for col in expected_base_cols:
                if col not in df.columns:
                    print(f"✗ Missing column: {col}")
                    return False

            # Check session columns
            session_cols = [col for col in df.columns if col not in expected_base_cols]
            expected_sessions = len(sessions)
            if len(session_cols) != expected_sessions:
                print(f"✗ Expected {expected_sessions} session columns, got {len(session_cols)}")
                return False

            print(f"✓ Found {len(session_cols)} session columns: {session_cols}")

            # Verify attendance data preservation
            print("\n4. Verifying attendance data preservation...")

            # Check specific attendance records
            alice_row = df[df['Roll Number'] == 'CS001']
            if alice_row.empty:
                print("✗ Alice's record not found")
                return False

            # Alice should be present in all 3 sessions
            alice_present_count = 0
            for session in sessions:
                col_name = f"{session['date']} - {session['name']}"
                if col_name in alice_row.columns:
                    status = alice_row[col_name].iloc[0]
                    if status == 'Present':
                        alice_present_count += 1

            if alice_present_count == 3:
                print("✓ Alice's attendance preserved across all sessions")
            else:
                print(f"✗ Alice should be present in 3 sessions, found {alice_present_count}")
                return False

            # Check Diana (CS004) - should be absent in first session, present in others
            diana_row = df[df['Roll Number'] == 'CS004']
            if diana_row.empty:
                print("✗ Diana's record not found")
                return False

            lecture1_col = f"{sessions[0]['date']} - {sessions[0]['name']}"
            diana_lecture1 = diana_row[lecture1_col].iloc[0] if lecture1_col in diana_row.columns else None

            if diana_lecture1 == 'Absent':
                print("✓ Diana's absence in Lecture 1 preserved")
            else:
                print(f"✗ Diana should be absent in Lecture 1, found: {diana_lecture1}")
                return False

            # Check that all students have records for all sessions
            for student in students_data:
                roll_number = student[0]
                student_row = df[df['Roll Number'] == roll_number]
                if student_row.empty:
                    print(f"✗ Student {roll_number} not found in master sheet")
                    return False

                # Check session columns exist and have values
                for session in sessions:
                    col_name = f"{session['date']} - {session['name']}"
                    if col_name not in student_row.columns:
                        print(f"✗ Missing session column {col_name} for {roll_number}")
                        return False

                    status = student_row[col_name].iloc[0]
                    if status not in ['Present', 'Absent']:
                        print(f"✗ Invalid status '{status}' for {roll_number} in {col_name}")
                        return False

            print("✓ All students have complete attendance records")

            # Show sample of the master sheet
            print("\n5. Sample of master attendance sheet:")
            print(df.head())

            return True

        except Exception as e:
            print(f"✗ Error reading master sheet: {e}")
            return False

def main():
    print("Testing Master Attendance Sheet with Historical Data Preservation")
    print("=" * 70)

    if test_master_attendance_sheet():
        print("\n🎉 All tests passed!")
        print("✅ Master attendance sheet preserves historical data correctly")
        print("✅ Multiple sessions are properly tracked")
        print("✅ Student attendance across all sessions is maintained")
        return 0
    else:
        print("\n❌ Tests failed")
        return 1

if __name__ == '__main__':
    sys.exit(main())



