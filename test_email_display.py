#!/usr/bin/env python3
"""
Test script to verify that student emails are properly displayed
"""
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.database_setup import DatabaseManager

def test_email_display():
    """Test that emails are properly stored and retrieved"""
    print("📧 Testing Email Display Functionality")
    print("=" * 45)

    # Create test database
    db_path = 'test_email_display.db'
    db = DatabaseManager(db_path)

    # Test cases with different email scenarios
    test_students = [
        ('CS001', 'Alice Johnson', 'alice@university.edu'),
        ('CS002', 'Bob Smith', 'bob.smith@gmail.com'),
        ('CS003', 'Charlie Brown', 'charlie@domain.org'),
        ('CS004', 'Diana Prince', ''),  # Empty email
        ('CS005', 'Eve Wilson', None),  # No email provided
    ]

    print("1. Registering students with various email formats...")
    for roll, name, email in test_students:
        success = db.register_student(roll, name, email or '', b'test_encoding')
        print(f"   {'✓' if success else '✗'} {roll}: {name} - Email: '{email}'")

    print("\n2. Retrieving and verifying student data...")
    students = db.get_all_students()

    if len(students) != len(test_students):
        print(f"✗ Expected {len(test_students)} students, got {len(students)}")
        return False

    # Verify each student's data
    for i, student in enumerate(students):
        expected_roll, expected_name, expected_email = test_students[i]

        if student['roll_number'] != expected_roll:
            print(f"✗ Roll number mismatch: expected {expected_roll}, got {student['roll_number']}")
            return False

        if student['name'] != expected_name:
            print(f"✗ Name mismatch: expected {expected_name}, got {student['name']}")
            return False

        # Handle email verification (empty string vs None)
        actual_email = student.get('email')
        expected_email = expected_email or ''

        if actual_email != expected_email:
            print(f"✗ Email mismatch for {expected_roll}: expected '{expected_email}', got '{actual_email}'")
            return False

        print(f"   ✓ {student['roll_number']}: {student['name']} - Email: '{student.get('email', 'N/A')}'")

    print("\n3. Testing view_students route simulation...")
    # Simulate what happens in the view_students route
    students_for_view = students.copy()

    # Add face image check (simulate the route logic)
    for student in students_for_view:
        # Simulate face image check (assume no images exist in test)
        student['face_image'] = False

    print("   ✓ Students prepared for view with face image checks")

    # Verify template-ready data
    print("\n4. Verifying template-ready data structure...")
    required_fields = ['roll_number', 'name', 'email', 'face_encoding', 'face_image']

    for student in students_for_view:
        for field in required_fields:
            if field not in student:
                print(f"✗ Missing field '{field}' in student data")
                return False

        print(f"   ✓ {student['roll_number']} has all required fields: {list(student.keys())}")

    # Test edge cases
    print("\n5. Testing edge cases...")

    # Test duplicate registration (should fail)
    duplicate_success = db.register_student('CS001', 'Duplicate Alice', 'duplicate@email.com', b'duplicate')
    if duplicate_success:
        print("✗ Duplicate registration should have failed")
        return False
    print("   ✓ Duplicate registration properly rejected")

    # Test retrieving empty email students
    empty_email_students = [s for s in students if not s.get('email')]
    print(f"   ✓ Found {len(empty_email_students)} students with empty/null emails")

    # Clean up
    if os.path.exists(db_path):
        os.remove(db_path)

    print("\n🎉 All email display tests passed!")
    print("✅ Emails are properly stored and retrieved")
    print("✅ Empty emails are handled correctly")
    print("✅ Student data structure is template-ready")

    return True

def main():
    if test_email_display():
        print("\n✅ Email display functionality is working correctly!")
        return 0
    else:
        print("\n❌ Email display tests failed")
        return 1

if __name__ == '__main__':
    sys.exit(main())



