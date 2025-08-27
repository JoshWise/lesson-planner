#!/bin/bash

# Service Status Check Script
# This script checks the status of all services

echo "📊 Checking service status..."
echo ""

# Function to check if a service is running on a port
check_service() {
    local service_name=$1
    local port=$2
    local url=$3
    
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null ; then
        echo "✅ $service_name is running on port $port"
        if [ ! -z "$url" ]; then
            echo "   URL: $url"
        fi
    else
        echo "❌ $service_name is not running on port $port"
    fi
    echo ""
}

# Check Flask application
check_service "Flask Web App" "5001" "http://localhost:5001"

# Check Spring Boot API
check_service "Spring Boot API" "8080" "http://localhost:8080"

# Check MySQL Database
check_service "MySQL Database" "3306" "mysql://localhost:3306"

# Check Docker containers
echo "🐳 Docker Container Status:"
cd joshswise_web/joshswis
docker-compose ps
cd ../..

echo ""
echo "📋 Quick Commands:"
echo "   • Start all services: ./start_services.sh"
echo "   • Stop all services: ./stop_services.sh"
echo "   • Check status: ./check_services.sh"
