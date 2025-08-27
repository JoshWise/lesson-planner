#!/bin/bash

# Flask Only Startup Script
# This script starts only the Flask application for quick development

echo "🐍 Starting Flask application only..."

# Check if Python virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

# Check if Flask port is available
if lsof -Pi :5001 -sTCP:LISTEN -t >/dev/null ; then
    echo "❌ Port 5001 is already in use. Please stop the existing service first."
    exit 1
fi

echo "🌐 Starting Flask app on port 5001..."
echo "   Press Ctrl+C to stop the server"
echo ""

# Start Flask in foreground (for development)
python app.py
