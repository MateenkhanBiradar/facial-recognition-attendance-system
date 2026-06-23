#!/usr/bin/env python3
"""
Email Setup Helper Script

This script helps you configure Gmail credentials for sending email notifications.
Run this script to set up your email configuration.

Usage:
    python3 setup_email.py
"""

import os
import re

def setup_email_credentials():
    """Help user set up Gmail credentials"""
    print("📧 Gmail Email Setup for Facial Attendance System")
    print("=" * 55)
    print()

    print("⚠️  IMPORTANT: Gmail requires an 'App Password' for SMTP access!")
    print("   You CANNOT use your regular Gmail password.")
    print("   Follow the instructions below to generate an App Password.")
    print()

    print("This script will help you configure Gmail credentials for sending")
    print("absent student notifications.")
    print()

    print("📋 Prerequisites:")
    print("1. You need a Gmail account")
    print("2. 2-Factor Authentication must be enabled on your Gmail account")
    print("3. You need to generate a Gmail App Password")
    print()

    # Check current configuration
    app_py_path = "app.py"
    if not os.path.exists(app_py_path):
        print("❌ Error: app.py not found in current directory")
        return False

    # Read current app.py
    with open(app_py_path, 'r') as f:
        content = f.read()

    # Get current email configuration
    username_match = re.search(r"app\.config\['MAIL_USERNAME'\]\s*=\s*'([^']*)'", content)
    password_match = re.search(r"app\.config\['MAIL_PASSWORD'\]\s*=\s*'([^']*)'", content)

    current_username = username_match.group(1) if username_match else 'your-gmail@gmail.com'
    current_password = password_match.group(1) if password_match else 'your-16-char-app-password'

    print(f"📧 Current configuration:")
    print(f"   Gmail Address: {current_username}")
    if current_password == 'revankaraditya96':
        print("   ⚠️  App Password: USING REGULAR PASSWORD (This won't work!)")
        print("      Gmail requires an App Password, not your regular password.")
    elif current_password == 'your-16-char-app-password':
        print("   App Password: Not configured")
    else:
        print(f"   App Password: {'*' * len(current_password)} (Configured)")
    print()

    # Ask for new credentials
    print("🔑 Enter your Gmail credentials:")
    print("(Press Enter to keep current values)")
    print()

    # Get Gmail address
    gmail_address = input(f"📧 Gmail Address [{current_username}]: ").strip()
    if not gmail_address:
        gmail_address = current_username

    # Validate Gmail address
    if not re.match(r'^[a-zA-Z0-9._%+-]+@gmail\.com$', gmail_address):
        print("❌ Invalid Gmail address. Must be a valid Gmail address (ending in @gmail.com)")
        return False

    # Get app password
    app_password = input("🔐 Gmail App Password (16 characters): ").strip()
    if not app_password:
        app_password = current_password

    # Validate app password (should be 16 characters, no spaces)
    app_password_clean = app_password.replace(' ', '')
    if len(app_password_clean) != 16 and app_password != current_password and app_password != 'revankaraditya96':
        print("❌ Invalid app password. Gmail app passwords are exactly 16 characters.")
        print("   Make sure to remove any spaces from the password.")
        print("   ⚠️  IMPORTANT: You cannot use your regular Gmail password!")
        print("      Gmail requires an 'App Password' for SMTP access.")
        return False

    if app_password == 'revankaraditya96':
        print("❌ You entered your regular Gmail password!")
        print("   Gmail requires an 'App Password' for SMTP access, not your regular password.")
        print("   Please generate an App Password following the instructions below:")
        print()
        show_instructions()
        return False

    # Update app.py
    content = re.sub(
        r"app\.config\['MAIL_USERNAME'\]\s*=\s*'[^']*'",
        f"app.config['MAIL_USERNAME'] = '{gmail_address}'",
        content
    )

    content = re.sub(
        r"app\.config\['MAIL_PASSWORD'\]\s*=\s*'[^']*'",
        f"app.config['MAIL_PASSWORD'] = '{app_password_clean}'",
        content
    )

    content = re.sub(
        r"app\.config\['MAIL_DEFAULT_SENDER'\]\s*=\s*'[^']*'",
        f"app.config['MAIL_DEFAULT_SENDER'] = '{gmail_address}'",
        content
    )

    # Write back to app.py
    with open(app_py_path, 'w') as f:
        f.write(content)

    print()
    print("✅ Email configuration updated successfully!")
    print(f"   📧 Gmail: {gmail_address}")
    print("   🔐 App Password: Configured")
    print()
    print("🧪 Testing configuration...")

    # Test the configuration
    try:
        from app import send_absent_notification
        test_result = send_absent_notification(
            student_email=gmail_address,  # Send test to yourself
            student_name="Test User",
            session_name="Configuration Test",
            date="2024-12-15"
        )

        if test_result:
            print("✅ Email configuration test successful!")
            print("   📧 Test email sent to your Gmail address")
        else:
            print("❌ Email test failed. Please check your credentials.")
            print("   💡 Make sure:")
            print("      - 2-Factor Authentication is enabled")
            print("      - App Password is correct (16 characters, no spaces)")
            print("      - You have internet connection")

    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        print("   This might be due to network restrictions in your environment.")

    print()
    print("🚀 Your Facial Attendance System is now configured to send real emails!")
    print("   When you mark attendance, absent students will receive email notifications.")

    return True

def show_instructions():
    """Show Gmail app password setup instructions"""
    print("📚 Gmail App Password Setup Instructions")
    print("=" * 45)
    print()
    print("Follow these steps to generate a Gmail App Password:")
    print()
    print("1. 📧 Go to your Gmail account")
    print("2. 🔒 Enable 2-Factor Authentication if not already enabled:")
    print("   - Go to https://myaccount.google.com/security")
    print("   - Click '2-Step Verification'")
    print("   - Follow the setup process")
    print()
    print("3. 🔑 Generate an App Password:")
    print("   - In the 2-Step Verification section, click 'App passwords'")
    print("   - Select 'Mail' as the app")
    print("   - Select 'Other (custom name)' as the device")
    print("   - Enter 'Facial Attendance System' as the name")
    print("   - Click 'Generate'")
    print()
    print("4. 📋 Copy the 16-character password")
    print("   - Ignore any spaces in the password")
    print("   - This password is different from your regular Gmail password")
    print()
    print("5. 🔧 Run this setup script and enter the password when prompted")
    print()
    print("⚠️  IMPORTANT:")
    print("   - Keep this app password secure")
    print("   - You can revoke it anytime from your Google Account settings")
    print("   - Regular Gmail password will NOT work - you must use the app password")
    print()

if __name__ == "__main__":
    print("Choose an option:")
    print("1. Set up Gmail credentials")
    print("2. Show Gmail app password instructions")
    print()

    choice = input("Enter your choice (1 or 2): ").strip()

    if choice == "1":
        success = setup_email_credentials()
        if not success:
            print("\n❌ Setup failed. Would you like to see the instructions? (y/n)")
            if input().lower().startswith('y'):
                show_instructions()
    elif choice == "2":
        show_instructions()
    else:
        print("❌ Invalid choice. Run the script again and choose 1 or 2.")
