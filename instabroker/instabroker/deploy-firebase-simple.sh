#!/bin/bash

# Simple Firebase Deployment for InstaBroker
# This script deploys InstaBroker with real Firebase (no emulator complexity)

set -e

echo "🔥 InstaBroker - Simple Firebase Deployment"
echo "============================================"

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

# Function to check for Firebase credentials
check_firebase_setup() {
    if [ ! -f "backend/firebase-service-account.json" ]; then
        print_error "Firebase service account not found!"
        echo ""
        echo "🔧 Quick Setup Instructions:"
        echo "1. Go to: https://console.firebase.google.com/"
        echo "2. Create a new project (or use existing)"
        echo "3. Go to Project Settings → Service Accounts"
        echo "4. Click 'Generate new private key'"
        echo "5. Save as 'firebase-service-account.json' in backend/ folder"
        echo ""
        echo "📝 Example .env configuration:"
        echo "USE_FIREBASE=true"
        echo "FIREBASE_PROJECT_ID=your-project-id"
        echo "FIREBASE_SERVICE_ACCOUNT_PATH=firebase-service-account.json"
        echo ""
        read -p "Press Enter when you have the service account key ready..."
        
        if [ ! -f "backend/firebase-service-account.json" ]; then
            print_error "Service account key still not found. Falling back to SQLite."
            return 1
        fi
    fi
    return 0
}

# Main deployment function
deploy_firebase() {
    print_step "Checking Firebase setup..."
    
    if check_firebase_setup; then
        print_success "Firebase credentials found"
        
        # Create Firebase environment
        print_step "Configuring Firebase environment..."
        
        # Get project ID from service account file
        PROJECT_ID=$(python3 -c "
import json
try:
    with open('backend/firebase-service-account.json', 'r') as f:
        data = json.load(f)
        print(data.get('project_id', 'instabroker-properties'))
except:
    print('instabroker-properties')
")
        
        # Create .env for Firebase
        cat > backend/.env << EOF
# Firebase Configuration
USE_FIREBASE=true
FIREBASE_PROJECT_ID=${PROJECT_ID}
FIREBASE_SERVICE_ACCOUNT_PATH=firebase-service-account.json
ENVIRONMENT=development

# Application Settings
FLASK_ENV=development
FLASK_DEBUG=1
FLASK_SECRET_KEY=firebase-secret-$(openssl rand -hex 16)
JWT_SECRET_KEY=jwt-firebase-$(openssl rand -hex 16)
EOF
        
        print_success "Firebase environment configured"
        print_step "Project ID: ${PROJECT_ID}"
        
    else
        print_warning "Using SQLite fallback..."
        
        # Create SQLite environment
        cat > backend/.env << EOF
# SQLite Configuration (Fallback)
USE_FIREBASE=false
ENVIRONMENT=development

# Application Settings
FLASK_ENV=development
FLASK_DEBUG=1
FLASK_SECRET_KEY=sqlite-secret-$(openssl rand -hex 16)
JWT_SECRET_KEY=jwt-sqlite-$(openssl rand -hex 16)
EOF
    fi
    
    # Stop existing containers
    print_step "Stopping existing containers..."
    docker-compose -f docker-compose.dev.yml down 2>/dev/null || true
    docker-compose -f docker-compose.firebase-local.yml down 2>/dev/null || true
    docker-compose down 2>/dev/null || true
    
    # Build and start services
    print_step "Building and starting services..."
    docker-compose -f docker-compose.dev.yml up -d --build
    
    # Wait for services
    print_step "Waiting for services to start..."
    sleep 10
    
    # Health check
    print_step "Checking backend health..."
    for i in {1..30}; do
        if curl -s http://localhost:5001/health > /dev/null; then
            HEALTH_RESPONSE=$(curl -s http://localhost:5001/health)
            DATABASE=$(echo "$HEALTH_RESPONSE" | python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    print(data.get('database', 'unknown'))
except:
    print('unknown')
")
            print_success "Backend healthy - Database: $DATABASE"
            break
        fi
        if [ $i -eq 30 ]; then
            print_error "Backend health check failed"
            exit 1
        fi
        sleep 2
    done
    
    # Test Firebase connection if enabled
    if [ -f "backend/firebase-service-account.json" ] && grep -q "USE_FIREBASE=true" backend/.env; then
        print_step "Testing Firebase connection..."
        FIREBASE_STATUS=$(curl -s http://localhost:5001/api/firebase/status || echo '{"status":"error"}')
        echo "$FIREBASE_STATUS" | python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    if data.get('status') == 'connected':
        print('✅ Firebase connection successful')
        print(f'🏗️  Project: {data.get(\"project_id\", \"unknown\")}')
    else:
        print('⚠️  Firebase connection issues - check logs')
except:
    print('⚠️  Could not parse Firebase status')
"
        
        # Seed initial data
        print_step "Seeding Firebase data..."
        curl -s -X POST http://localhost:5001/api/seed > /dev/null && print_success "Data seeded" || print_warning "Seeding may need manual trigger"
    fi
    
    print_success "Deployment complete!"
    echo ""
    echo "🌐 Services available at:"
    echo "   • Backend API: http://localhost:5001"
    echo "   • React UI: http://localhost:3000"
    echo "   • HTML UI: http://localhost:8080"
    echo ""
    echo "🔧 Database: $([ -f backend/firebase-service-account.json ] && grep -q "USE_FIREBASE=true" backend/.env && echo "Firebase" || echo "SQLite")"
    echo ""
    echo "📋 Useful commands:"
    echo "   • Check status: docker-compose -f docker-compose.dev.yml ps"
    echo "   • View logs: docker-compose -f docker-compose.dev.yml logs -f"
    echo "   • Stop: docker-compose -f docker-compose.dev.yml down"
    echo "   • Seed data: curl -X POST http://localhost:5001/api/seed"
    echo ""
    
    if [ -f "backend/firebase-service-account.json" ] && grep -q "USE_FIREBASE=true" backend/.env; then
        echo "🎉 Firebase deployment ready!"
        echo "   • Firebase Console: https://console.firebase.google.com/project/${PROJECT_ID}"
        echo "   • Firestore Database: https://console.firebase.google.com/project/${PROJECT_ID}/firestore"
    else
        echo "💡 To enable Firebase:"
        echo "   1. Set up service account key (see instructions above)"
        echo "   2. Run this script again"
    fi
}

# Run deployment
deploy_firebase
