#!/usr/bin/env python3
"""
Quick Email Fix Script

This script provides a quick way to fix the Gmail app password issue.
Run this to get step-by-step instructions and update your configuration.

Usage:
    python3 fix_email_config.py
"""

def fix_email_config():
    """Help fix the Gmail app password issue"""
    print("🔧 Quick Email Configuration Fix")
    print("=" * 40)
    print()

    print("❌ PROBLEM IDENTIFIED:")
    print("   You are using your regular Gmail password for SMTP access.")
    print("   Gmail requires an 'App Password' when 2-Factor Authentication is enabled.")
    print()

    print("✅ SOLUTION:")
    print("   Generate a Gmail App Password and update your configuration.")
    print()

    print("📋 STEP-BY-STEP INSTRUCTIONS:")
    print("   1. Open your web browser")
    print("   2. Go to: https://myaccount.google.com/security")
    print("   3. Sign in to your Gmail account if needed")
    print("   4. Scroll down to 'Signing in to Google'")
    print("   5. Click on '2-Step Verification'")
    print("   6. If 2FA is not enabled, enable it first")
    print("   7. Go back to Security settings")
    print("   8. Click on 'App passwords' (under 'Signing in to Google')")
    print("   9. You might need to sign in again")
    print("   10. Select 'Mail' from the app dropdown")
    print("   11. Select 'Other (custom name)' from device dropdown")
    print("   12. Enter: 'Facial Attendance System'")
    print("   13. Click 'Generate'")
    print("   14. Copy the 16-character password (ignore spaces)")
    print()

    # Get the app password from user
    print("🔑 ENTER YOUR GMAIL APP PASSWORD:")
    print("   (The 16-character password you just generated)")
    print()

    while True:
        app_password = input("App Password: ").strip().replace(" ", "")

        if len(app_password) == 16:
            break
        elif len(app_password) == 0:
            print("❌ Password cannot be empty. Please enter your 16-character app password.")
        else:
            print(f"❌ Invalid length ({len(app_password)} characters). Gmail app passwords are exactly 16 characters.")

    # Update the configuration
    print()
    print("🔄 Updating configuration...")

    try:
        # Read app.py
        with open('app.py', 'r') as f:
            content = f.read()

        # Replace the password
        import re
        content = re.sub(
            r"app\.config\['MAIL_PASSWORD'\]\s*=\s*'revankaraditya96'",
            f"app.config['MAIL_PASSWORD'] = '{app_password}'",
            content
        )

        # Write back
        with open('app.py', 'w') as f:
            f.write(content)

        print("✅ Configuration updated successfully!")
        print(f"   🔐 App Password: {'*' * 12}**** (16 characters)")

        print()
        print("🧪 Testing configuration...")

        # Test the configuration
        import sys
        import os
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

        from app import send_absent_notification, app

        # Send a test email to yourself
        success = send_absent_notification(
            student_email=app.config['MAIL_USERNAME'],
            student_name="Configuration Test",
            session_name="Setup Complete",
            date="2024-12-15"
        )

        if success:
            print("✅ Email test successful!")
            print(f"   📧 Test email sent to: {app.config['MAIL_USERNAME']}")
            print("   📬 Check your Gmail inbox (and spam folder)")
            print()
            print("🎉 Email notifications are now working!")
            print("   The system will send emails to absent students when attendance is marked.")
        else:
            print("❌ Email test failed!")
            print("   Please double-check your app password and try again.")
            print("   You can run: python3 diagnose_email.py for more help")

    except Exception as e:
        print(f"❌ Failed to update configuration: {e}")
        print("   Please manually update app.py with your app password")

if __name__ == "__main__":
    fix_email_config()

