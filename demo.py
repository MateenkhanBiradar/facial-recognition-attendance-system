#!/usr/bin/env python3
"""
Demo script to test the facial attendance system components
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.database_setup import DatabaseManager
from utils.excel_manager import ExcelManager
from datetime import datetime

def demo():
    print("🎓 Facial Attendance System Demo")
    print("=" * 50)

    # Test database
    print("\n1. Testing Database...")
    db = DatabaseManager('demo_attendance.db')

    # Register sample students
    students = [
        ('CS001', 'Alice Johnson', 'alice@example.com'),
        ('CS002', 'Bob Smith', 'bob@example.com'),
        ('CS003', 'Charlie Brown', 'charlie@example.com'),
        ('CS004', 'Diana Prince', 'diana@example.com')
    ]

    print("Registering students...")
    for roll, name, email in students:
        success = db.register_student(roll, name, email, f"face_encoding_{roll}".encode())
        status = "✓" if success else "✗"
        print(f"  {status} {roll}: {name}")

    # Test attendance session
    print("\n2. Testing Attendance Session...")
    session_id = db.create_attendance_session("Demo Lecture 1", "2024-12-03")
    print(f"Created session ID: {session_id}")

    # Mark attendance (simulate 3 present, 1 absent)
    present_students = ['CS001', 'CS002', 'CS003']  # CS004 absent
    attendance_data = {}
    for roll, _, _ in students:
        status = 'present' if roll in present_students else 'absent'
        attendance_data[roll] = status

    db.mark_attendance(session_id, attendance_data)
    print("Marked attendance for session")

    # Test Excel generation
    print("\n3. Testing Excel Generation...")
    excel_mgr = ExcelManager('demo_sheets')

    all_students = [{'roll_number': roll, 'name': name} for roll, name, _ in students]
    excel_path = excel_mgr.create_new_attendance_sheet("Demo Lecture 1", datetime(2024, 12, 3), all_students, present_students)
    print(f"Generated Excel sheet: {excel_path}")

    # Show results
    records = db.get_session_attendance(session_id)
    print("\n4. Attendance Results:")
    print(f"Total Students: {len(records)}")
    present = sum(1 for r in records if r['status'] == 'present')
    absent = sum(1 for r in records if r['status'] == 'absent')
    print(f"Present: {present}")
    print(f"Absent: {absent}")
    print(f"Attendance Rate: {present}/{len(records)} ({present/len(records)*100:.1f}%)")

    print("\nDetailed Results:")
    for record in records:
        status_icon = "✓" if record['status'] == 'present' else "✗"
        print(f"  {status_icon} {record['roll_number']}: {record['name']} - {record['status']}")

    # Cleanup
    if os.path.exists('demo_attendance.db'):
        os.remove('demo_attendance.db')
    if os.path.exists(excel_path):
        print(f"\nExcel file saved at: {excel_path}")

    print("\n🎉 Demo completed successfully!")
    print("\nTo run the full web application:")
    print("1. Install dependencies: pip install -r requirements.txt")
    print("2. Run the app: python3 app.py")
    print("3. Open http://127.0.0.1:8080 in your browser")

if __name__ == '__main__':
    demo()



