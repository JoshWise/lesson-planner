#!/bin/bash

# Production startup script for Lesson Planner
echo "Starting Lesson Planner in production mode..."

# Set production environment
export FLASK_ENV=production
export FLASK_APP=app.py

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install/update dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Create uploads directory if it doesn't exist
mkdir -p uploads

# Set production secret key (you should set this in your environment)
if [ -z "$SECRET_KEY" ]; then
    echo "Warning: SECRET_KEY not set. Using default key for development only."
fi

# Start the application with production settings
echo "Starting Flask application in production mode..."
python3 app.py
