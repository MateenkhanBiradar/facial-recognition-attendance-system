#!/usr/bin/env python3
"""
Email Diagnostic Script

This script helps diagnose email configuration issues.
Run this to check why emails aren't being sent.

Usage:
    python3 diagnose_email.py
"""

import sys
import os

# Add the project directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def diagnose_email():
    """Diagnose email configuration issues"""
    try:
        from app import send_absent_notification, app, DEMO_MODE

        print("🔍 Email Diagnostic Tool")
        print("=" * 40)
        print()

        # Check demo mode
        print(f"📧 Demo Mode: {'ENABLED' if DEMO_MODE else 'DISABLED'}")
        if DEMO_MODE:
            print("   ✅ System will simulate email sending")
            print("   💡 This means no real emails are sent")
            print("   🔄 To send real emails, set DEMO_MODE = False in app.py")
            print()
            return

        # Check email configuration
        print("📧 Email Configuration Check:")
        print(f"   Server: {app.config['MAIL_SERVER']}")
        print(f"   Port: {app.config['MAIL_PORT']}")
        print(f"   TLS: {app.config['MAIL_USE_TLS']}")
        print(f"   Username: {app.config['MAIL_USERNAME']}")
        print(f"   Sender: {app.config['MAIL_DEFAULT_SENDER']}")

        password = app.config['MAIL_PASSWORD']
        if password == 'revankaraditya96':
            print("   ❌ Password: USING REGULAR GMAIL PASSWORD (This won't work!)")
            print("   ⚠️  Gmail requires an App Password for SMTP access")
            print("   📋 Generate an App Password:")
            print("      1. Go to https://myaccount.google.com/security")
            print("      2. Enable 2-Step Verification")
            print("      3. Click 'App passwords'")
            print("      4. Select 'Mail' → 'Other (custom name)'")
            print("      5. Name: 'Facial Attendance System'")
            print("      6. Copy the 16-character password")
            print("      7. Update app.py with this password")
            return
        elif password == 'your-16-char-app-password':
            print("   ❌ Password: Not configured")
            print("   💡 Run: python3 setup_email.py")
            return
        else:
            print(f"   ✅ Password: Configured ({len(password)} characters)")

        print()
        print("🧪 Testing Email Connection...")

        # Test with a safe email (to avoid spamming real students)
        test_email = app.config['MAIL_USERNAME']  # Send to yourself for testing

        success = send_absent_notification(
            student_email=test_email,
            student_name="Test Student",
            session_name="Diagnostic Test",
            date="2024-12-15"
        )

        if success:
            print("✅ Email test successful!")
            print(f"   📧 Test email sent to: {test_email}")
            print("   📬 Check your Gmail inbox (and spam folder)")
        else:
            print("❌ Email test failed!")
            print("   🔍 Possible issues:")
            print("      - App Password is incorrect")
            print("      - 2FA not enabled on Gmail account")
            print("      - Network/firewall blocking SMTP")
            print("      - Gmail security settings blocking the app")
            print()
            print("   🛠️  Solutions:")
            print("      1. Double-check your App Password")
            print("      2. Enable 2FA on your Gmail account")
            print("      3. Allow less secure apps or check Gmail security settings")
            print("      4. Try regenerating the App Password")

    except ImportError as e:
        print(f"❌ Import error: {e}")
    except Exception as e:
        print(f"❌ Diagnostic failed: {e}")

if __name__ == "__main__":
    diagnose_email()

