#!/bin/bash

# Facial Attendance System - Run Script

echo "🎓 Facial Attendance System"
echo "=========================="

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3 first."
    exit 1
fi

# Check if virtual environment exists, create if not
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source venv/bin/activate

# Install/update dependencies
echo "📥 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Set Python path
export PYTHONPATH=$(pwd)

# Start the application
echo "🚀 Starting Flask application..."
echo "📱 Access the application at: http://127.0.0.1:8080"
echo "❌ Press Ctrl+C to stop the server"
echo ""

python3 app.py



