#!/bin/bash

# InstaBroker Local Firebase Setup Script
# This script helps you set up Firebase for local development

set -e

echo "🔥 InstaBroker Firebase Local Setup"
echo "==============================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Helper functions
print_step() {
    echo -e "${BLUE}📋 $1${NC}"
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

# Function to check if Firebase CLI is installed
check_firebase_cli() {
    if command -v firebase &> /dev/null; then
        print_success "Firebase CLI is installed"
        firebase --version
    else
        print_warning "Firebase CLI not found. Installing..."
        npm install -g firebase-tools
        print_success "Firebase CLI installed"
    fi
}

# Function to login to Firebase
firebase_login() {
    print_step "Checking Firebase authentication..."
    if firebase projects:list &> /dev/null; then
        print_success "Already logged in to Firebase"
    else
        print_step "Please log in to Firebase..."
        firebase login
    fi
}

# Function to initialize Firebase project
init_firebase_project() {
    local project_id="instabroker-properties-$(date +%s)"
    
    print_step "Setting up Firebase project..."
    echo "We'll create a new Firebase project for InstaBroker"
    echo ""
    
    read -p "Enter your Firebase project ID (or press Enter for auto-generated: $project_id): " user_project_id
    if [ ! -z "$user_project_id" ]; then
        project_id="$user_project_id"
    fi
    
    echo "Project ID: $project_id"
    
    # Initialize Firebase in current directory
    if [ ! -f "firebase.json" ]; then
        print_step "Initializing Firebase configuration..."
        firebase init firestore --project "$project_id" || {
            print_error "Failed to initialize Firebase. Please create the project manually in Firebase Console."
            echo "Go to: https://console.firebase.google.com/"
            echo "Project ID: $project_id"
            return 1
        }
    fi
    
    echo "$project_id" > .firebase_project_id
    print_success "Firebase project configured: $project_id"
}

# Function to generate service account key
setup_service_account() {
    local project_id=$(cat .firebase_project_id 2>/dev/null || echo "instabroker-properties")
    
    print_step "Setting up service account..."
    echo ""
    echo "To generate a service account key:"
    echo "1. Go to: https://console.firebase.google.com/project/$project_id/settings/serviceaccounts/adminsdk"
    echo "2. Click 'Generate new private key'"
    echo "3. Save the JSON file as 'firebase-service-account.json' in the backend/ folder"
    echo ""
    
    read -p "Press Enter when you have downloaded the service account key..."
    
    if [ -f "backend/firebase-service-account.json" ]; then
        print_success "Service account key found"
    else
        print_warning "Service account key not found at backend/firebase-service-account.json"
        echo "Please ensure you've downloaded and placed the key file correctly."
    fi
}

# Function to configure environment
configure_environment() {
    local project_id=$(cat .firebase_project_id 2>/dev/null || echo "instabroker-properties")
    
    print_step "Configuring environment variables..."
    
    # Update .env file
    cat > backend/.env << EOF
# Firebase Configuration
USE_FIREBASE=true
FIREBASE_PROJECT_ID=$project_id
FIREBASE_SERVICE_ACCOUNT_PATH=firebase-service-account.json
ENVIRONMENT=development

# Application Settings
FLASK_ENV=development
FLASK_DEBUG=1
FLASK_SECRET_KEY=dev-secret-key-$(openssl rand -hex 16)
JWT_SECRET_KEY=jwt-secret-key-$(openssl rand -hex 16)
EOF
    
    print_success "Environment configured for Firebase"
}

# Function to setup Firestore security rules
setup_firestore_rules() {
    print_step "Setting up Firestore security rules..."
    
    # Create firestore.rules for development
    cat > firestore.rules << 'EOF'
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    // Development rules - allow all read/write
    match /{document=**} {
      allow read, write: if true;
    }
  }
}
EOF
    
    # Deploy rules
    local project_id=$(cat .firebase_project_id 2>/dev/null || echo "instabroker-properties")
    firebase deploy --only firestore:rules --project "$project_id" || {
        print_warning "Could not deploy rules automatically. Please deploy manually."
        echo "Run: firebase deploy --only firestore:rules --project $project_id"
    }
    
    print_success "Firestore rules configured"
}

# Function to test Firebase connection
test_firebase_connection() {
    print_step "Testing Firebase connection..."
    
    if [ -f "backend/firebase-service-account.json" ] && [ -f "backend/.env" ]; then
        cd backend
        python3 -c "
import os
import sys
sys.path.append('.')
try:
    from firebase_service import FirebaseService
    service = FirebaseService()
    print('✅ Firebase connection successful!')
    print(f'📊 Project: {service.project_id}')
    # Test basic operations
    service.health_check()
    print('🏥 Health check passed')
except Exception as e:
    print(f'❌ Connection failed: {e}')
    sys.exit(1)
" || {
            print_error "Firebase connection test failed"
            return 1
        }
        cd ..
    else
        print_warning "Missing service account key or environment file"
        return 1
    fi
}

# Function to deploy with Firebase
deploy_with_firebase() {
    print_step "Deploying InstaBroker with Firebase..."
    
    # Stop existing containers
    docker-compose -f docker-compose.dev.yml down 2>/dev/null || true
    
    # Deploy with Firebase
    ./deploy-firebase.sh firebase development
    
    print_success "Deployment complete!"
}

# Main setup flow
main() {
    echo "This script will help you set up Firebase for local InstaBroker development."
    echo ""
    
    # Check prerequisites
    print_step "Checking prerequisites..."
    
    # Check if Node.js is installed
    if ! command -v node &> /dev/null; then
        print_error "Node.js is required but not installed. Please install Node.js first."
        exit 1
    fi
    
    # Check if Python is installed
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 is required but not installed. Please install Python 3 first."
        exit 1
    fi
    
    print_success "Prerequisites check passed"
    echo ""
    
    # Setup steps
    check_firebase_cli
    echo ""
    
    firebase_login
    echo ""
    
    init_firebase_project
    echo ""
    
    setup_service_account
    echo ""
    
    configure_environment
    echo ""
    
    setup_firestore_rules
    echo ""
    
    test_firebase_connection
    echo ""
    
    # Ask if user wants to deploy immediately
    read -p "Would you like to deploy InstaBroker with Firebase now? (y/n): " deploy_now
    if [[ $deploy_now =~ ^[Yy]$ ]]; then
        echo ""
        deploy_with_firebase
    else
        echo ""
        print_success "Setup complete! You can deploy later with:"
        echo "  ./deploy-firebase.sh firebase development"
    fi
    
    echo ""
    echo "🎉 Firebase setup complete!"
    echo ""
    echo "📋 Next steps:"
    echo "  • Your Firebase project: $(cat .firebase_project_id 2>/dev/null || echo 'Check .firebase_project_id')"
    echo "  • Console: https://console.firebase.google.com/"
    echo "  • Local deployment: ./deploy-firebase.sh firebase development"
    echo "  • Test: python3 test-firebase.py"
}

# Run main function
main "$@"
