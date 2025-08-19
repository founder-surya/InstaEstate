#!/bin/bash

# Deployment script for InstaBroker

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Functions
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
ENVIRONMENT=${1:-production}

print_status "Deploying InstaBroker in $ENVIRONMENT mode..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    print_error "Docker is not running. Please start Docker and try again."
    exit 1
fi

# Stop existing containers
print_status "Stopping existing containers..."
if [ "$ENVIRONMENT" = "development" ]; then
    docker-compose -f docker-compose.dev.yml down
else
    docker-compose down
fi

# Build containers
print_status "Building containers..."
./build.sh

if [ $? -ne 0 ]; then
    print_error "Build failed!"
    exit 1
fi

# Start services
print_status "Starting services..."
if [ "$ENVIRONMENT" = "development" ]; then
    docker-compose -f docker-compose.dev.yml up -d
    print_success "Development environment started!"
    print_status "Services available at:"
    print_status "  • Backend API: http://localhost:5001"
    print_status "  • React UI: http://localhost:3000"
    print_status "  • HTML UI: http://localhost:8080"
else
    docker-compose up -d
    print_success "Production environment started!"
    print_status "Services available at:"
    print_status "  • Backend API: http://localhost:5001"
    print_status "  • React UI: http://localhost:3000"
    print_status "  • HTML UI: http://localhost:8080"
fi

# Wait for services to be healthy
print_status "Waiting for services to be healthy..."
sleep 10

# Check service health
print_status "Checking service health..."
if curl -f http://localhost:5001/health > /dev/null 2>&1; then
    print_success "Backend is healthy"
else
    print_warning "Backend might not be ready yet"
fi

if curl -f http://localhost:3000 > /dev/null 2>&1; then
    print_success "React UI is healthy"
else
    print_warning "React UI might not be ready yet"
fi

if curl -f http://localhost:8080 > /dev/null 2>&1; then
    print_success "HTML UI is healthy"
else
    print_warning "HTML UI might not be ready yet"
fi

print_success "Deployment complete!"
print_status "View logs with: docker-compose logs -f"
print_status "Stop services with: docker-compose down"
