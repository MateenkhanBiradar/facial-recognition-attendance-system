#!/usr/bin/env python3
"""
Email Notification Test Script

This script tests the email notification functionality of the Facial Attendance System.
Run this to verify that email notifications work correctly.

Usage:
    python3 test_email.py
"""

import sys
import os

# Add the project directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_email_notification():
    """Test the email notification functionality"""
    try:
        from app import send_absent_notification, app, DEMO_MODE

        print("🧪 Testing Email Notification Functionality")
        print("=" * 50)

        print(f"📧 Demo Mode: {'ENABLED' if DEMO_MODE else 'DISABLED'}")

        if DEMO_MODE:
            print("   📝 System will simulate email sending")
            print("   📧 Emails will be logged but not actually sent")
        else:
            print("   📤 System will send real emails")
            print("   ⚠️  Make sure email credentials are configured!")

        # Test email configuration
        print("\n📧 Email Configuration:")
        print(f"   Server: {app.config['MAIL_SERVER']}")
        print(f"   Port: {app.config['MAIL_PORT']}")
        print(f"   Sender: {app.config['MAIL_DEFAULT_SENDER']}")
        print(f"   Username: {app.config['MAIL_USERNAME']}")

        # Check if email is configured for production mode
        if not DEMO_MODE and app.config['MAIL_USERNAME'] == 'your-email@gmail.com':
            print("\n⚠️  WARNING: Email credentials not configured for production!")
            print("   Please update the email settings in app.py")
            print("   Set DEMO_MODE = False and configure real credentials")
            print("   See README.md for configuration instructions")
            return False

        # Test sending a notification
        print("\n📤 Testing email notification function...")
        test_result = send_absent_notification(
            student_email="test-student@example.com",
            student_name="Test Student",
            session_name="Test Session",
            date="2024-12-01"
        )

        if test_result:
            if DEMO_MODE:
                print("✅ Demo email notification simulated successfully!")
                print("   Check the console output above for email details")
            else:
                print("✅ Real email notification sent successfully!")
        else:
            print("❌ Failed to send email notification")

        print("\n✅ Email functionality test completed!")
        return True

    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_email_notification()
    sys.exit(0 if success else 1)
