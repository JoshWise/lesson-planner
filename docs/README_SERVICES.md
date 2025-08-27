# Service Management Guide

This guide shows you how to easily start, stop, and manage all services in your project.

## 🚀 Quick Start

### Start All Services
```bash
./start_services.sh
```

### Stop All Services
```bash
./stop_services.sh
```

### Check Service Status
```bash
./check_services.sh
```

## 📋 Available Services

| Service | Port | URL | Description |
|---------|------|-----|-------------|
| Flask Web App | 5001 | http://localhost:5001 | Main web application |
| Spring Boot API | 8080 | http://localhost:8080 | REST API service |
| MySQL Database | 3306 | mysql://localhost:3306 | Database |

## 🛠️ Individual Service Management

### Start Only Flask (for development)
```bash
./start_flask_only.sh
```

### Start Only Spring Boot
```bash
./start_spring_only.sh
```

### Start Only Database
```bash
cd joshswise_web/joshswis
docker-compose up -d mysqldb
```

## 📦 Prerequisites

### Required Software
- **Docker Desktop** - For MySQL and Spring Boot services
- **Python 3.8+** - For Flask application
- **Java 21** - For Spring Boot application
- **Maven** - For building Spring Boot (included as `mvnw`)

### Install Dependencies
The startup scripts will automatically:
- Create Python virtual environment
- Install Python dependencies from `requirements.txt`
- Pull Docker images for MySQL
- Build Spring Boot application

## 🔧 Manual Commands

### Flask Application
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start Flask
python app.py
```

### Spring Boot Application
```bash
cd joshswise_web/joshswis

# Start MySQL
docker-compose up -d mysqldb

# Start Spring Boot
./mvnw spring-boot:run
```

### Docker Services
```bash
cd joshswise_web/joshswis

# Start all Docker services
docker-compose up -d

# Stop all Docker services
docker-compose down

# View logs
docker-compose logs

# View running containers
docker-compose ps
```

## 🐛 Troubleshooting

### Port Already in Use
If you get "port already in use" errors:

1. **Check what's using the port:**
   ```bash
   lsof -i :5001  # For Flask
   lsof -i :8080  # For Spring Boot
   lsof -i :3306  # For MySQL
   ```

2. **Kill the process:**
   ```bash
   kill -9 <PID>
   ```

3. **Or stop all services and restart:**
   ```bash
   ./stop_services.sh
   ./start_services.sh
   ```

### Docker Issues
```bash
# Restart Docker Desktop
# Then run:
docker system prune -f
./start_services.sh
```

### Python Issues
```bash
# Recreate virtual environment
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Spring Boot Issues
```bash
cd joshswise_web/joshswis
./mvnw clean install
./mvnw spring-boot:run
```

## 📊 Monitoring

### Check Service Health
```bash
# Flask health check
curl http://localhost:5001

# Spring Boot health check
curl http://localhost:8080/actuator/health

# MySQL connection
mysql -h localhost -P 3306 -u amila_one -p basics
```

### View Logs
```bash
# Flask logs (if running in background)
tail -f nohup.out

# Spring Boot logs
cd joshswise_web/joshswis
docker-compose logs -f api_service

# MySQL logs
docker-compose logs -f mysqldb
```

## 🔄 Development Workflow

1. **Start all services:**
   ```bash
   ./start_services.sh
   ```

2. **Make your changes** to the code

3. **For Flask changes:** The server will auto-reload
4. **For Spring Boot changes:** Restart the service
   ```bash
   cd joshswise_web/joshswis
   ./mvnw spring-boot:run
   ```

5. **Stop services when done:**
   ```bash
   ./stop_services.sh
   ```

## 📝 Environment Variables

### Flask (.env file)
```bash
FLASK_ENV=development
FLASK_DEBUG=1
```

### Spring Boot (application.properties)
```bash
spring.datasource.url=jdbc:mysql://localhost:3306/basics
spring.datasource.username=amila_one
spring.datasource.password=Amila_pw
```

## 🎯 Next Steps

- Access your Flask app at: http://localhost:5001
- Access your Spring Boot API at: http://localhost:8080
- Connect to MySQL at: localhost:3306

Happy coding! 🚀
