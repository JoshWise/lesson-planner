#!/bin/bash

# Spring Boot Only Startup Script
# This script starts only the Spring Boot application

echo "☕ Starting Spring Boot application only..."

cd joshswise_web/joshswis

# Check if Docker is running
if ! docker info >/dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Check if MySQL is needed
echo "📦 Starting MySQL database..."
docker-compose up -d mysqldb

# Wait for MySQL to be ready
echo "⏳ Waiting for MySQL to be ready..."
max_attempts=30
attempt=1
while [ $attempt -le $max_attempts ]; do
    if nc -z localhost 3306 2>/dev/null; then
        echo "✅ MySQL is ready!"
        break
    fi
    echo "   Attempt $attempt/$max_attempts..."
    sleep 2
    attempt=$((attempt + 1))
done

if [ $attempt -gt $max_attempts ]; then
    echo "❌ MySQL failed to start within expected time"
    exit 1
fi

# Start Spring Boot application
echo "🚀 Starting Spring Boot application..."
echo "   Press Ctrl+C to stop the server"
echo ""

# Use Maven to run the Spring Boot application
./mvnw spring-boot:run
