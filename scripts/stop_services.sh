#!/bin/bash

# Easy Service Stop Script
# This script stops all services in your project

echo "🛑 Stopping all services..."

# Stop Flask application
echo "🐍 Stopping Flask application..."
pkill -f "python app.py" 2>/dev/null || echo "   Flask app was not running"

# Stop Docker Compose services
echo "📦 Stopping Docker services..."
cd joshswise_web/joshswis
docker-compose down
cd ../..

echo ""
echo "✅ All services have been stopped!"
echo ""
echo "📋 To start services again, run: ./start_services.sh"
