# Firebase Configuration for RSLand

## Setup Instructions

### 1. Create Firebase Project
1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Click "Create a project"
3. Enter project name: `rsland-properties`
4. Enable Google Analytics (optional)
5. Create project

### 2. Setup Firestore Database
1. In Firebase Console, go to "Firestore Database"
2. Click "Create database"
3. Select "Start in test mode" (for development)
4. Choose a location (e.g., us-central1)
5. Click "Done"

### 3. Generate Service Account Key
1. Go to Project Settings > Service Accounts
2. Click "Generate private key"
3. Save the JSON file as `firebase-service-account.json`
4. Place it in the `backend/` folder
5. **IMPORTANT**: Add this file to `.gitignore`

### 4. Setup Authentication
1. Go to Authentication > Sign-in method
2. Enable "Email/Password" provider
3. Click "Save"

### 5. Configure Environment Variables
Create `.env` file in `backend/` folder with:
```
FIREBASE_PROJECT_ID=rsland-properties
FIREBASE_SERVICE_ACCOUNT_PATH=firebase-service-account.json
ENVIRONMENT=development
```

### 6. Firestore Security Rules (Development)
```javascript
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    // Allow read/write access to all documents
    match /{document=**} {
      allow read, write: if true;
    }
  }
}
```

### 7. Production Security Rules
```javascript
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    // Properties: read-only for public
    match /properties/{propertyId} {
      allow read: if true;
      allow write: if request.auth != null;
    }
    
    // Agents: read-only for public
    match /agents/{agentId} {
      allow read: if true;
      allow write: if request.auth != null;
    }
    
    // Users: authenticated users can read/write their own data
    match /users/{userId} {
      allow read, write: if request.auth != null && request.auth.uid == userId;
    }
  }
}
```

### 8. Environment Setup
- **Development**: Uses service account key
- **Production**: Uses Firebase Admin SDK with environment variables
- **Docker**: Mount service account as secret or use environment variables
