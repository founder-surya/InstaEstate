import firebase_admin
from firebase_admin import credentials, firestore
import os
from datetime import datetime
import hashlib
import secrets
from typing import Dict, List, Optional

class FirebaseService:
    """Firebase Firestore service for RSLand application"""
    
    def __init__(self):
        self.db = None
        self.initialize_firebase()
    
    def initialize_firebase(self):
        """Initialize Firebase Admin SDK"""
        try:
            # Check if Firebase is already initialized
            if not firebase_admin._apps:
                # Load environment variables
                from dotenv import load_dotenv
                load_dotenv()
                
                project_id = os.getenv('FIREBASE_PROJECT_ID', 'rsland-properties')
                service_account_path = os.getenv('FIREBASE_SERVICE_ACCOUNT_PATH')
                
                # Check for emulator environment
                firestore_emulator_host = os.getenv('FIRESTORE_EMULATOR_HOST')
                auth_emulator_host = os.getenv('FIREBASE_AUTH_EMULATOR_HOST')
                
                if firestore_emulator_host:
                    # Running with Firebase Emulator
                    print(f"🔥 Using Firebase Emulator: {firestore_emulator_host}")
                    os.environ['FIRESTORE_EMULATOR_HOST'] = firestore_emulator_host
                    if auth_emulator_host:
                        os.environ['FIREBASE_AUTH_EMULATOR_HOST'] = auth_emulator_host
                    
                    # Initialize with minimal credentials for emulator
                    try:
                        firebase_admin.initialize_app(options={
                            'projectId': project_id
                        })
                    except Exception as e:
                        print(f"⚠️  Firebase emulator init note: {e}")
                        # For emulator, we can use default initialization without credentials
                        try:
                            firebase_admin.initialize_app()
                        except Exception as fallback_error:
                            print(f"⚠️  Fallback init note: {fallback_error}")
                            # Create a minimal mock certificate for emulator
                            from firebase_admin import credentials as admin_creds
                            mock_cred = admin_creds.Certificate({
                                "type": "service_account",
                                "project_id": project_id,
                                "private_key_id": "emulator",
                                "private_key": "-----BEGIN PRIVATE KEY-----\nMIIEvgIBADANBgkqhkiG9w0BAQEFAASCBKgwggSkAgEAAoIBAQC7VJTUt9Us8cKB\n-----END PRIVATE KEY-----\n",
                                "client_email": f"emulator@{project_id}.iam.gserviceaccount.com",
                                "client_id": "emulator",
                                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                                "token_uri": "https://oauth2.googleapis.com/token"
                            })
                            firebase_admin.initialize_app(mock_cred, {
                                'projectId': project_id
                            })
                    
                elif service_account_path and os.path.exists(service_account_path):
                    # Use service account key file (development)
                    print(f"🔑 Using service account: {service_account_path}")
                    cred = credentials.Certificate(service_account_path)
                    firebase_admin.initialize_app(cred, {
                        'projectId': project_id
                    })
                else:
                    # Use default credentials (production/cloud)
                    print("☁️  Using default credentials")
                    firebase_admin.initialize_app()
                
                print("✅ Firebase initialized successfully")
            
            self.db = firestore.client()
            self.project_id = os.getenv('FIREBASE_PROJECT_ID', 'rsland-properties')
            
        except Exception as e:
            print(f"❌ Error initializing Firebase: {e}")
            # Fallback to None for graceful degradation
            self.db = None
    
    def is_connected(self) -> bool:
        """Check if Firebase is properly connected"""
        return self.db is not None
    
    # User operations
    def create_user(self, user_data: Dict) -> str:
        """Create a new user"""
        try:
            user_data['created_at'] = datetime.utcnow()
            user_data['id'] = None  # Will be set by Firestore
            
            # Hash password
            if 'password' in user_data:
                user_data['password_hash'] = self._hash_password(user_data['password'])
                del user_data['password']
            
            doc_ref = self.db.collection('users').add(user_data)
            user_id = doc_ref[1].id
            
            # Update document with its ID
            self.db.collection('users').document(user_id).update({'id': user_id})
            
            return user_id
        except Exception as e:
            print(f"Error creating user: {e}")
            raise
    
    def get_user_by_email(self, email: str) -> Optional[Dict]:
        """Get user by email"""
        try:
            users = self.db.collection('users').where('email', '==', email).limit(1).stream()
            for user in users:
                return user.to_dict()
            return None
        except Exception as e:
            print(f"Error getting user by email: {e}")
            return None
    
    def get_user_by_id(self, user_id: str) -> Optional[Dict]:
        """Get user by ID"""
        try:
            doc = self.db.collection('users').document(user_id).get()
            if doc.exists:
                return doc.to_dict()
            return None
        except Exception as e:
            print(f"Error getting user by ID: {e}")
            return None
    
    def verify_password(self, stored_hash: str, password: str) -> bool:
        """Verify password against stored hash"""
        try:
            salt, hash_part = stored_hash.split(':')
            return hash_part == hashlib.sha256((salt + password).encode()).hexdigest()
        except:
            return False
    
    def _hash_password(self, password: str) -> str:
        """Hash password with salt"""
        salt = secrets.token_hex(16)
        return salt + ':' + hashlib.sha256((salt + password).encode()).hexdigest()
    
    # Property operations
    def get_properties(self, filters: Dict = None) -> List[Dict]:
        """Get properties with optional filters"""
        try:
            query = self.db.collection('properties')
            
            if filters:
                if filters.get('type'):
                    query = query.where('property_type', '==', filters['type'])
                if filters.get('status'):
                    query = query.where('status', '==', filters['status'])
                if filters.get('min_price'):
                    query = query.where('price', '>=', int(filters['min_price']))
                if filters.get('max_price'):
                    query = query.where('price', '<=', int(filters['max_price']))
                if filters.get('bedrooms'):
                    query = query.where('bedrooms', '>=', int(filters['bedrooms']))
                if filters.get('bathrooms'):
                    query = query.where('bathrooms', '>=', int(filters['bathrooms']))
            
            properties = []
            for doc in query.stream():
                prop_data = doc.to_dict()
                prop_data['id'] = doc.id
                
                # Get agent data if agent_id exists
                if prop_data.get('agent_id'):
                    agent = self.get_agent_by_id(prop_data['agent_id'])
                    prop_data['agent'] = agent
                
                properties.append(prop_data)
            
            # Apply location filter (Firestore doesn't support LIKE queries)
            if filters and filters.get('location'):
                location_filter = filters['location'].lower()
                properties = [p for p in properties if location_filter in p.get('location', '').lower()]
            
            return properties
        except Exception as e:
            print(f"Error getting properties: {e}")
            return []
    
    def get_property_by_id(self, property_id: str) -> Optional[Dict]:
        """Get property by ID"""
        try:
            doc = self.db.collection('properties').document(property_id).get()
            if doc.exists:
                prop_data = doc.to_dict()
                prop_data['id'] = doc.id
                
                # Get agent data
                if prop_data.get('agent_id'):
                    agent = self.get_agent_by_id(prop_data['agent_id'])
                    prop_data['agent'] = agent
                
                return prop_data
            return None
        except Exception as e:
            print(f"Error getting property by ID: {e}")
            return None
    
    def create_property(self, property_data: Dict) -> str:
        """Create a new property"""
        try:
            property_data['created_at'] = datetime.utcnow()
            doc_ref = self.db.collection('properties').add(property_data)
            property_id = doc_ref[1].id
            
            # Update document with its ID
            self.db.collection('properties').document(property_id).update({'id': property_id})
            
            return property_id
        except Exception as e:
            print(f"Error creating property: {e}")
            raise
    
    # Agent operations
    def get_agents(self) -> List[Dict]:
        """Get all agents"""
        try:
            agents = []
            for doc in self.db.collection('agents').stream():
                agent_data = doc.to_dict()
                agent_data['id'] = doc.id
                agents.append(agent_data)
            return agents
        except Exception as e:
            print(f"Error getting agents: {e}")
            return []
    
    def get_agent_by_id(self, agent_id: str) -> Optional[Dict]:
        """Get agent by ID"""
        try:
            doc = self.db.collection('agents').document(agent_id).get()
            if doc.exists:
                agent_data = doc.to_dict()
                agent_data['id'] = doc.id
                return agent_data
            return None
        except Exception as e:
            print(f"Error getting agent by ID: {e}")
            return None
    
    def create_agent(self, agent_data: Dict) -> str:
        """Create a new agent"""
        try:
            doc_ref = self.db.collection('agents').add(agent_data)
            agent_id = doc_ref[1].id
            
            # Update document with its ID
            self.db.collection('agents').document(agent_id).update({'id': agent_id})
            
            return agent_id
        except Exception as e:
            print(f"Error creating agent: {e}")
            raise
    
    # Health check
    def health_check(self) -> Dict:
        """Check Firebase connection health"""
        try:
            if not self.db:
                return {'status': 'error', 'message': 'Firebase not initialized'}
            
            # Try a simple read operation
            self.db.collection('_health').limit(1).stream()
            return {'status': 'healthy', 'message': 'Firebase connected'}
        except Exception as e:
            return {'status': 'error', 'message': f'Firebase error: {str(e)}'}
    
    # Data seeding
    def seed_data(self):
        """Seed initial data if collections are empty"""
        try:
            # Check if agents exist
            agents = list(self.db.collection('agents').limit(1).stream())
            if agents:
                print("Firebase already has data, skipping seed...")
                return
            
            print("Seeding Firebase with initial data...")
            
            # Seed agents
            agents_data = [
                {
                    'name': 'Sarah Johnson',
                    'email': 'sarah@realestate.com',
                    'phone': '(555) 123-4567',
                    'image': 'https://images.pexels.com/photos/1130626/pexels-photo-1130626.jpeg?auto=compress&cs=tinysrgb&w=400',
                    'specialization': 'Luxury Homes',
                    'experience': 8
                },
                {
                    'name': 'Michael Chen',
                    'email': 'michael@realestate.com',
                    'phone': '(555) 234-5678',
                    'image': 'https://images.pexels.com/photos/2379004/pexels-photo-2379004.jpeg?auto=compress&cs=tinysrgb&w=400',
                    'specialization': 'Commercial Properties',
                    'experience': 12
                },
                {
                    'name': 'Emily Rodriguez',
                    'email': 'emily@realestate.com',
                    'phone': '(555) 345-6789',
                    'image': 'https://images.pexels.com/photos/774909/pexels-photo-774909.jpeg?auto=compress&cs=tinysrgb&w=400',
                    'specialization': 'First-Time Buyers',
                    'experience': 6
                }
            ]
            
            agent_ids = []
            for agent_data in agents_data:
                agent_id = self.create_agent(agent_data)
                agent_ids.append(agent_id)
            
            # Seed demo users
            demo_users = [
                {
                    'name': 'Premium User',
                    'email': 'premium@test.com',
                    'password': 'premium123',
                    'membership_type': 'premium'
                },
                {
                    'name': 'Free User',
                    'email': 'free@test.com',
                    'password': 'free123',
                    'membership_type': 'free'
                }
            ]
            
            for user_data in demo_users:
                self.create_user(user_data)
            
            # Seed properties
            properties_data = [
                {
                    'title': 'Modern Downtown Loft',
                    'price': 850000,
                    'location': 'Downtown, New York',
                    'bedrooms': 2,
                    'bathrooms': 2,
                    'area': 1200,
                    'property_type': 'apartment',
                    'status': 'for-sale',
                    'images': [
                        'https://images.pexels.com/photos/1643383/pexels-photo-1643383.jpeg?auto=compress&cs=tinysrgb&w=800',
                        'https://images.pexels.com/photos/1571460/pexels-photo-1571460.jpeg?auto=compress&cs=tinysrgb&w=800'
                    ],
                    'description': 'Stunning modern loft in the heart of downtown with floor-to-ceiling windows, hardwood floors, and premium finishes throughout.',
                    'features': ['Hardwood Floors', 'Floor-to-ceiling Windows', 'Modern Kitchen', 'In-unit Laundry', 'Balcony'],
                    'agent_id': agent_ids[0],
                    'year_built': 2018,
                    'parking': 1,
                    'instagram_video': {
                        'url': 'https://www.instagram.com/reel/CxYz123456/',
                        'title': 'Modern Downtown Loft Tour - Floor-to-ceiling windows & premium finishes! 🏙️✨',
                        'thumbnail': 'https://images.pexels.com/photos/1643383/pexels-photo-1643383.jpeg?auto=compress&cs=tinysrgb&w=400',
                        'account': 'rsland_properties'
                    }
                },
                {
                    'title': 'Luxury Family Estate',
                    'price': 1250000,
                    'location': 'Beverly Hills, CA',
                    'bedrooms': 5,
                    'bathrooms': 4,
                    'area': 3500,
                    'property_type': 'house',
                    'status': 'for-sale',
                    'images': [
                        'https://images.pexels.com/photos/1396122/pexels-photo-1396122.jpeg?auto=compress&cs=tinysrgb&w=800',
                        'https://images.pexels.com/photos/1396132/pexels-photo-1396132.jpeg?auto=compress&cs=tinysrgb&w=800'
                    ],
                    'description': 'Magnificent family estate featuring spacious rooms, gourmet kitchen, and beautifully landscaped grounds.',
                    'features': ['Swimming Pool', 'Gourmet Kitchen', 'Walk-in Closets', 'Home Theater', 'Wine Cellar'],
                    'agent_id': agent_ids[0],
                    'year_built': 2015,
                    'parking': 3,
                    'instagram_video': {
                        'url': 'https://www.instagram.com/reel/BvHs789012/',
                        'title': 'Beverly Hills Estate Walk-through - Swimming pool, home theater & wine cellar! 🏡🍷',
                        'thumbnail': 'https://images.pexels.com/photos/1396122/pexels-photo-1396122.jpeg?auto=compress&cs=tinysrgb&w=400',
                        'account': 'luxury_homes_la'
                    }
                },
                {
                    'title': 'Cozy Suburban Home',
                    'price': 450000,
                    'location': 'Austin, TX',
                    'bedrooms': 3,
                    'bathrooms': 2,
                    'area': 1800,
                    'property_type': 'house',
                    'status': 'for-sale',
                    'images': [
                        'https://images.pexels.com/photos/1438832/pexels-photo-1438832.jpeg?auto=compress&cs=tinysrgb&w=800',
                        'https://images.pexels.com/photos/1438834/pexels-photo-1438834.jpeg?auto=compress&cs=tinysrgb&w=800'
                    ],
                    'description': 'Perfect family home in a quiet neighborhood with updated kitchen and spacious backyard.',
                    'features': ['Updated Kitchen', 'Spacious Backyard', 'Garage', 'Fireplace', 'Hardwood Floors'],
                    'agent_id': agent_ids[2],
                    'year_built': 2010,
                    'parking': 2
                },
                {
                    'title': 'Ocean View Condo',
                    'price': 720000,
                    'location': 'Miami Beach, FL',
                    'bedrooms': 2,
                    'bathrooms': 2,
                    'area': 1100,
                    'property_type': 'condo',
                    'status': 'for-sale',
                    'images': [
                        'https://images.pexels.com/photos/1571468/pexels-photo-1571468.jpeg?auto=compress&cs=tinysrgb&w=800',
                        'https://images.pexels.com/photos/1571463/pexels-photo-1571463.jpeg?auto=compress&cs=tinysrgb&w=800'
                    ],
                    'description': 'Breathtaking ocean views from this luxury condo with modern amenities and beach access.',
                    'features': ['Ocean View', 'Beach Access', 'Concierge', 'Fitness Center', 'Rooftop Pool'],
                    'agent_id': agent_ids[1],
                    'year_built': 2020,
                    'parking': 1,
                    'instagram_video': {
                        'url': 'https://www.instagram.com/reel/MiAm345678/',
                        'title': 'Miami Beach Condo - Ocean views & luxury amenities! 🌊☀️ #MiamiBeach',
                        'thumbnail': 'https://images.pexels.com/photos/1571468/pexels-photo-1571468.jpeg?auto=compress&cs=tinysrgb&w=400',
                        'account': 'miami_beach_living'
                    }
                },
                {
                    'title': 'Downtown Penthouse',
                    'price': 1800000,
                    'location': 'Manhattan, NY',
                    'bedrooms': 3,
                    'bathrooms': 3,
                    'area': 2200,
                    'property_type': 'apartment',
                    'status': 'for-sale',
                    'images': [
                        'https://images.pexels.com/photos/1454804/pexels-photo-1454804.jpeg?auto=compress&cs=tinysrgb&w=800',
                        'https://images.pexels.com/photos/1454806/pexels-photo-1454806.jpeg?auto=compress&cs=tinysrgb&w=800'
                    ],
                    'description': 'Exclusive penthouse with panoramic city views, private elevator, and luxury finishes throughout.',
                    'features': ['City Views', 'Private Elevator', 'Chef\'s Kitchen', 'Master Suite', 'Terrace'],
                    'agent_id': agent_ids[0],
                    'year_built': 2022,
                    'parking': 2,
                    'instagram_video': {
                        'url': 'https://www.instagram.com/reel/NYc901234/',
                        'title': 'Manhattan Penthouse Tour - Panoramic city views & private elevator! 🏙️🏢',
                        'thumbnail': 'https://images.pexels.com/photos/1454804/pexels-photo-1454804.jpeg?auto=compress&cs=tinysrgb&w=400',
                        'account': 'manhattan_luxury'
                    }
                },
                {
                    'title': 'Charming Townhouse',
                    'price': 680000,
                    'location': 'Chicago, IL',
                    'bedrooms': 3,
                    'bathrooms': 2,
                    'area': 1600,
                    'property_type': 'townhouse',
                    'status': 'for-rent',
                    'images': [
                        'https://images.pexels.com/photos/1396132/pexels-photo-1396132.jpeg?auto=compress&cs=tinysrgb&w=800',
                        'https://images.pexels.com/photos/1396122/pexels-photo-1396122.jpeg?auto=compress&cs=tinysrgb&w=800'
                    ],
                    'description': 'Beautiful townhouse in historic neighborhood with modern updates and private patio.',
                    'features': ['Historic Charm', 'Modern Updates', 'Private Patio', 'Exposed Brick', 'High Ceilings'],
                    'agent_id': agent_ids[2],
                    'year_built': 1995,
                    'parking': 1
                }
            ]
            
            for prop_data in properties_data:
                self.create_property(prop_data)
            
            print("Firebase seeded with sample data successfully!")
            
        except Exception as e:
            print(f"Error seeding Firebase data: {e}")
            raise
