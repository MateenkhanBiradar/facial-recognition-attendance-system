#!/bin/bash

# Facial Attendance System - Setup Script

echo "🎓 Facial Attendance System - Setup"
echo "=================================="

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed."
    echo "Please install Python 3 from: https://www.python.org/downloads/"
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"

# Check if pip is installed
if ! command -v pip3 &> /dev/null && ! python3 -m pip --version &> /dev/null; then
    echo "❌ pip is not installed."
    echo "Please install pip first."
    exit 1
fi

echo "✅ pip found"

# Create virtual environment
echo ""
echo "📦 Setting up virtual environment..."
python3 -m venv venv
if [ $? -ne 0 ]; then
    echo "❌ Failed to create virtual environment"
    exit 1
fi

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo ""
echo "📥 Installing project dependencies..."
echo "This may take a few minutes..."
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ Failed to install dependencies."
    echo "Please check the error messages above."
    echo "For macOS users, you may need to install additional dependencies:"
    echo "  brew install cmake"
    exit 1
fi

echo ""
echo "✅ Setup completed successfully!"
echo ""
echo "🚀 To run the application:"
echo "   ./run.sh"
echo ""
echo "📱 The application will be available at: http://127.0.0.1:8080"



