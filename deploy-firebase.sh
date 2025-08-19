#!/bin/bash

# Firebase deployment script for InstaBroker

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_status() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Parse command line arguments
DATABASE=${1:-sqlite}  # firebase or sqlite
MODE=${2:-production}  # production or development

print_status "Deploying InstaBroker with $DATABASE database in $MODE mode..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    print_error "Docker is not running. Please start Docker and try again."
    exit 1
fi

# Check Firebase setup if using Firebase
if [ "$DATABASE" = "firebase" ]; then
    if [ ! -f "backend/firebase-service-account.json" ]; then
        print_warning "Firebase service account key not found!"
        print_status "Please follow these steps:"
        print_status "1. Go to Firebase Console: https://console.firebase.google.com/"
        print_status "2. Create project: instabroker-properties"
        print_status "3. Setup Firestore Database"
        print_status "4. Download service account key as 'firebase-service-account.json'"
        print_status "5. Place it in the backend/ folder"
        print_error "Firebase setup incomplete. Using SQLite fallback."
        DATABASE="sqlite"
    fi
    
    if [ ! -f "backend/.env" ]; then
        print_status "Creating .env file for Firebase..."
        cp backend/.env.example backend/.env
        print_warning "Please update backend/.env with your Firebase project ID"
    fi
fi

# Stop existing containers
print_status "Stopping existing containers..."
docker-compose down 2>/dev/null || true
docker-compose -f docker-compose.firebase.yml down 2>/dev/null || true
docker-compose -f docker-compose.dev.yml down 2>/dev/null || true

# Build base container
print_status "Building base container..."
docker build -f Dockerfile.base -t instabroker-base .

if [ $? -ne 0 ]; then
    print_error "Failed to build base container"
    exit 1
fi

# Choose deployment configuration
if [ "$DATABASE" = "firebase" ]; then
    COMPOSE_FILE="docker-compose.firebase.yml"
    BACKEND_PORT="5001"
    REACT_PORT="3000"
    HTML_PORT="8080"
    print_status "Using Firebase database"
else
    COMPOSE_FILE="docker-compose.yml"
    BACKEND_PORT="5001"
    REACT_PORT="3000"
    HTML_PORT="8080"
    print_status "Using SQLite database"
fi

if [ "$MODE" = "development" ]; then
    COMPOSE_FILE="docker-compose.dev.yml"
    print_status "Using development mode with live reload"
fi

# Build and start services
print_status "Building and starting services..."
docker-compose -f $COMPOSE_FILE build

if [ $? -ne 0 ]; then
    print_error "Build failed!"
    exit 1
fi

docker-compose -f $COMPOSE_FILE up -d

if [ $? -ne 0 ]; then
    print_error "Failed to start services"
    exit 1
fi

# Wait for services to be ready
print_status "Waiting for services to be ready..."
sleep 15

# Check service health
print_status "Checking service health..."

if curl -f http://localhost:$BACKEND_PORT/health > /dev/null 2>&1; then
    print_success "Backend API is healthy"
else
    print_warning "Backend might not be ready yet"
fi

if curl -f http://localhost:$REACT_PORT > /dev/null 2>&1; then
    print_success "React UI is healthy"
else
    print_warning "React UI might not be ready yet"
fi

if curl -f http://localhost:$HTML_PORT > /dev/null 2>&1; then
    print_success "HTML UI is healthy"
else
    print_warning "HTML UI might not be ready yet"
fi

print_success "Deployment complete!"
print_status ""
print_status "🌐 Services available at:"
print_status "  • Backend API: http://localhost:$BACKEND_PORT"
print_status "  • React UI: http://localhost:$REACT_PORT"
print_status "  • HTML UI: http://localhost:$HTML_PORT"
print_status ""
print_status "📊 Database: $DATABASE"
print_status "🔧 Mode: $MODE"
print_status ""
print_status "📋 Useful commands:"
print_status "  • View logs: docker-compose -f $COMPOSE_FILE logs -f"
print_status "  • Stop services: docker-compose -f $COMPOSE_FILE down"
print_status "  • Restart: ./deploy-firebase.sh $DATABASE $MODE"

if [ "$DATABASE" = "firebase" ]; then
    print_status ""
    print_status "🔥 Firebase Setup:"
    print_status "  • Project ID: Check backend/.env"
    print_status "  • Service Account: backend/firebase-service-account.json"
    print_status "  • Console: https://console.firebase.google.com/"
fi
