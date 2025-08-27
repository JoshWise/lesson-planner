`#!/bin/bash

# Easy Service Startup Script
# This script starts all services in your project

echo "🚀 Starting all services..."

# Function to check if a port is in use
check_port() {
    if lsof -Pi :$1 -sTCP:LISTEN -t >/dev/null ; then
        echo "⚠️  Port $1 is already in use"
        return 1
    else
        return 0
    fi
}

# Function to wait for a service to be ready
wait_for_service() {
    local host=$1
    local port=$2
    local service_name=$3
    local max_attempts=30
    local attempt=1
    
    echo "⏳ Waiting for $service_name to be ready..."
    while [ $attempt -le $max_attempts ]; do
        if nc -z $host $port 2>/dev/null; then
            echo "✅ $service_name is ready!"
            return 0
        fi
        echo "   Attempt $attempt/$max_attempts..."
        sleep 2
        attempt=$((attempt + 1))
    done
    echo "❌ $service_name failed to start within expected time"
    return 1
}

# Start MySQL and Spring Boot API using Docker Compose
echo "📦 Starting MySQL and Spring Boot API..."
cd joshswise_web/joshswis

# Check if Docker is running
if ! docker info >/dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Start the services
docker-compose up -d

# Wait for MySQL to be ready
if wait_for_service "localhost" "3306" "MySQL"; then
    echo "✅ MySQL is running on port 3306"
else
    echo "❌ MySQL failed to start"
    exit 1
fi

# Wait for Spring Boot API to be ready
if wait_for_service "localhost" "8080" "Spring Boot API"; then
    echo "✅ Spring Boot API is running on port 8080"
else
    echo "❌ Spring Boot API failed to start"
    exit 1
fi

cd ../..

# Start Flask application
echo "🐍 Starting Flask application..."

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
if check_port "5001"; then
    echo "🌐 Starting Flask app on port 5001..."
    # Start Flask in background
    python app.py &
    FLASK_PID=$!
    
    # Wait for Flask to be ready
    if wait_for_service "localhost" "5001" "Flask App"; then
        echo "✅ Flask app is running on port 5001"
    else
        echo "❌ Flask app failed to start"
        kill $FLASK_PID 2>/dev/null
        exit 1
    fi
else
    echo "❌ Port 5001 is already in use. Please stop the existing service first."
    exit 1
fi

echo ""
echo "🎉 All services are now running!"
echo ""
echo "📋 Service Status:"
echo "   • MySQL Database: http://localhost:3306"
echo "   • Spring Boot API: http://localhost:8080"
echo "   • Flask Web App: http://localhost:5001"
echo ""
echo "🛑 To stop all services, run: ./stop_services.sh"
echo "📊 To check service status, run: ./check_services.sh"
