#!/bin/bash

# InstaBroker Firebase Local Deployment Script
set -e

echo "🔥 Deploying InstaBroker with Firebase Local Development Environment"
echo "=================================================================="

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_step() { echo -e "${BLUE}📋 $1${NC}"; }
print_success() { echo -e "${GREEN}✅ $1${NC}"; }
print_warning() { echo -e "${YELLOW}⚠️  $1${NC}"; }
print_error() { echo -e "${RED}❌ $1${NC}"; }

# Check if running with Firebase emulator or real Firebase
USE_EMULATOR=${1:-"emulator"}

print_step "Starting Firebase local deployment..."

# Stop any existing containers
print_step "Stopping existing containers..."
docker-compose -f docker-compose.dev.yml down 2>/dev/null || true
docker-compose -f docker-compose.firebase-local.yml down 2>/dev/null || true
docker-compose down 2>/dev/null || true

# Build base container if needed
print_step "Building base container..."
docker build -f Dockerfile.base -t instabroker-base . || {
    print_error "Failed to build base container"
    exit 1
}

if [ "$USE_EMULATOR" = "emulator" ]; then
    print_step "Using Firebase Emulator Suite..."
    
    # Check if Firebase CLI is available
    if ! command -v firebase &> /dev/null; then
        print_warning "Firebase CLI not found. Installing..."
        npm install -g firebase-tools
    fi
    
    # Create minimal .env for emulator mode
    cat > backend/.env << EOF
# Firebase Emulator Configuration
USE_FIREBASE=true
FIREBASE_PROJECT_ID=instabroker-properties
FIREBASE_SERVICE_ACCOUNT_PATH=
FIRESTORE_EMULATOR_HOST=firebase-emulator:8080
FIREBASE_AUTH_EMULATOR_HOST=firebase-emulator:9099
ENVIRONMENT=development

# Application Settings
FLASK_ENV=development
FLASK_DEBUG=1
FLASK_SECRET_KEY=dev-secret-key-local
JWT_SECRET_KEY=jwt-secret-key-local
EOF
    
    print_step "Starting Firebase Emulator Suite and services..."
    docker-compose -f docker-compose.firebase-local.yml up -d
    
    print_step "Waiting for services to start..."
    sleep 10
    
    # Check if emulator is running
    print_step "Checking Firebase Emulator..."
    if curl -s http://localhost:4000 > /dev/null; then
        print_success "Firebase Emulator UI available at http://localhost:4000"
    else
        print_warning "Firebase Emulator UI might not be ready yet"
    fi
    
    # Check backend health
    print_step "Checking backend health..."
    for i in {1..30}; do
        if curl -s http://localhost:5001/health > /dev/null; then
            print_success "Backend API is healthy"
            break
        fi
        if [ $i -eq 30 ]; then
            print_error "Backend health check failed"
            docker-compose -f docker-compose.firebase-local.yml logs backend-firebase
            exit 1
        fi
        sleep 2
    done
    
    # Check React UI
    print_step "Checking React UI..."
    for i in {1..30}; do
        if curl -s http://localhost:3000 > /dev/null; then
            print_success "React UI is healthy"
            break
        fi
        if [ $i -eq 30 ]; then
            print_warning "React UI might not be ready yet"
        fi
        sleep 2
    done
    
else
    # Real Firebase deployment
    print_step "Using Real Firebase..."
    
    # Check for service account key
    if [ ! -f "backend/firebase-service-account.json" ]; then
        print_error "Firebase service account key not found!"
        echo "Please run: ./setup-firebase-local.sh"
        exit 1
    fi
    
    # Deploy with real Firebase
    ./deploy-firebase.sh firebase development
fi

print_success "Deployment complete!"
echo ""
echo "🌐 Services available at:"
echo "   • Backend API: http://localhost:5001"
echo "   • React UI: http://localhost:3000"
echo "   • HTML UI: http://localhost:8080"

if [ "$USE_EMULATOR" = "emulator" ]; then
    echo "   • Firebase Emulator UI: http://localhost:4000"
    echo "   • Firestore Emulator: http://localhost:8080"
    echo "   • Auth Emulator: http://localhost:9099"
fi

echo ""
echo "🔧 Configuration:"
echo "   • Database: Firebase $([ "$USE_EMULATOR" = "emulator" ] && echo "(Emulator)" || echo "(Production)")"
echo "   • Mode: Development"
echo ""
echo "📋 Useful commands:"
if [ "$USE_EMULATOR" = "emulator" ]; then
    echo "   • View logs: docker-compose -f docker-compose.firebase-local.yml logs -f"
    echo "   • Stop services: docker-compose -f docker-compose.firebase-local.yml down"
    echo "   • Restart: ./deploy-firebase-local.sh emulator"
else
    echo "   • View logs: docker-compose -f docker-compose.firebase.yml logs -f"
    echo "   • Stop services: docker-compose -f docker-compose.firebase.yml down"
    echo "   • Restart: ./deploy-firebase-local.sh firebase"
fi
echo "   • Test Firebase: python3 test-firebase.py"
echo ""

# Run initial data seeding if using emulator
if [ "$USE_EMULATOR" = "emulator" ]; then
    print_step "Seeding initial data..."
    sleep 5
    docker-compose -f docker-compose.firebase-local.yml exec -T backend-firebase python -c "
from firebase_service import FirebaseService
try:
    service = FirebaseService()
    service.seed_data()
    print('✅ Initial data seeded successfully')
except Exception as e:
    print(f'⚠️  Seeding note: {e}')
" || print_warning "Data seeding will happen on first API call"
fi

print_success "🎉 Firebase local deployment ready!"
