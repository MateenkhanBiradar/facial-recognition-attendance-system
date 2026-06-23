#!/usr/bin/env python3
"""
Email Notification Demo Script

This script demonstrates how email notifications work in the Facial Attendance System.
It simulates marking attendance and shows what emails would be sent to absent students.

Usage:
    python3 demo_email_notifications.py
"""

import sys
import os

# Add the project directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def demo_email_notifications():
    """Demonstrate email notification functionality"""
    try:
        from app import send_absent_notification, DEMO_MODE

        print("📧 Email Notification Demo")
        print("=" * 50)
        print(f"Demo Mode: {'ENABLED' if DEMO_MODE else 'DISABLED'}")
        print()

        # Sample student data (like what would be in the database)
        sample_students = [
            {'roll_number': '005', 'name': 'Aditya Revankar', 'email': 'adityarevankar96@gmail.com'},
            {'roll_number': '043', 'name': 'Karthik Mulimani', 'email': 'karthikpm2005@gmail.com'},
            {'roll_number': '050', 'name': 'Sample Student', 'email': 'sample@example.com'}
        ]

        # Simulate face recognition results (only student 005 is present)
        present_students = ['005']  # Only Aditya is present

        print("📸 Attendance Scenario:")
        print("   Session: Demo Lecture 1")
        print("   Date: 2024-12-15")
        print("   Present students: 005 (Aditya Revankar)")
        print("   Absent students: 043 (Karthik Mulimani), 050 (Sample Student)")
        print()

        # Simulate the email sending process
        print("📧 Email Notification Process:")
        print("-" * 30)

        absent_count = 0
        email_success_count = 0

        for student in sample_students:
            roll_number = student['roll_number']
            if roll_number not in present_students:  # Student is absent
                if student.get('email'):  # Student has email
                    print(f"📤 Processing absent student: {student['name']} ({roll_number})")

                    success = send_absent_notification(
                        student['email'],
                        student['name'],
                        "Demo Lecture 1",
                        "2024-12-15"
                    )

                    if success:
                        email_success_count += 1
                        print(f"   ✅ Email queued for {student['email']}")
                    else:
                        print(f"   ❌ Failed to queue email for {student['email']}")

                    absent_count += 1
                    print()
                else:
                    print(f"⚠️  Skipping {student['name']} - No email address")
                    absent_count += 1

        # Summary
        print("📊 Summary:")
        print("-" * 30)
        print(f"Total students: {len(sample_students)}")
        print(f"Present: {len(present_students)}")
        print(f"Absent: {absent_count}")
        print(f"Emails sent/simulated: {email_success_count}")

        if DEMO_MODE:
            print("\n📝 NOTE: This is running in DEMO MODE")
            print("   - Emails are simulated (not actually sent)")
            print("   - Check console output for email content")
            print("   - To send real emails, set DEMO_MODE = False in app.py")

        print("\n✅ Demo completed successfully!")
        return True

    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        return False

if __name__ == "__main__":
    success = demo_email_notifications()
    sys.exit(0 if success else 1)

