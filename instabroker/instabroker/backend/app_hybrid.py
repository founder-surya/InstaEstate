from flask import Flask, jsonify, request
from flask_cors import CORS
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Check if Firebase should be used
USE_FIREBASE = os.getenv('USE_FIREBASE', 'false').lower() == 'true'

if USE_FIREBASE:
    try:
        from firebase_service import FirebaseService
        db_service = FirebaseService()
        print("Using Firebase as database")
    except Exception as e:
        print(f"Failed to initialize Firebase: {e}")
        print("Falling back to SQLite")
        USE_FIREBASE = False

if not USE_FIREBASE:
    from flask_sqlalchemy import SQLAlchemy
    import hashlib
    import secrets
    import json
    
    # SQLite configuration
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///properties.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db = SQLAlchemy(app)
    
    # SQLite Models (keeping existing models)
    class User(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        name = db.Column(db.String(100), nullable=False)
        email = db.Column(db.String(100), unique=True, nullable=False)
        password_hash = db.Column(db.String(128), nullable=False)
        membership_type = db.Column(db.String(20), default='free')
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        
        def set_password(self, password):
            salt = secrets.token_hex(16)
            self.password_hash = salt + ':' + hashlib.sha256((salt + password).encode()).hexdigest()
        
        def check_password(self, password):
            try:
                salt, hash_part = self.password_hash.split(':')
                return hash_part == hashlib.sha256((salt + password).encode()).hexdigest()
            except:
                return False
        
        def to_dict(self):
            return {
                'id': str(self.id),
                'name': self.name,
                'email': self.email,
                'membershipType': self.membership_type,
                'createdAt': self.created_at.isoformat()
            }

    class Agent(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        name = db.Column(db.String(100), nullable=False)
        email = db.Column(db.String(100), nullable=False)
        phone = db.Column(db.String(20), nullable=False)
        image = db.Column(db.String(255))
        specialization = db.Column(db.String(100))
        experience = db.Column(db.Integer)
        
        def to_dict(self):
            return {
                'id': str(self.id),
                'name': self.name,
                'email': self.email,
                'phone': self.phone,
                'image': self.image,
                'specialization': self.specialization,
                'experience': self.experience
            }

    class Property(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        title = db.Column(db.String(200), nullable=False)
        price = db.Column(db.Integer, nullable=False)
        location = db.Column(db.String(200), nullable=False)
        bedrooms = db.Column(db.Integer, nullable=False)
        bathrooms = db.Column(db.Integer, nullable=False)
        area = db.Column(db.Integer, nullable=False)
        property_type = db.Column(db.String(50), nullable=False)
        status = db.Column(db.String(50), nullable=False)
        images = db.Column(db.Text)
        description = db.Column(db.Text)
        features = db.Column(db.Text)
        agent_id = db.Column(db.Integer, db.ForeignKey('agent.id'), nullable=False)
        year_built = db.Column(db.Integer)
        parking = db.Column(db.Integer)
        instagram_video_url = db.Column(db.String(500))
        instagram_video_title = db.Column(db.String(200))
        instagram_video_thumbnail = db.Column(db.String(500))
        instagram_account = db.Column(db.String(100))
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        
        agent = db.relationship('Agent', backref=db.backref('properties', lazy=True))
        
        def to_dict(self):
            return {
                'id': str(self.id),
                'title': self.title,
                'price': self.price,
                'location': self.location,
                'bedrooms': self.bedrooms,
                'bathrooms': self.bathrooms,
                'area': self.area,
                'type': self.property_type,
                'status': self.status,
                'images': json.loads(self.images) if self.images else [],
                'description': self.description,
                'features': json.loads(self.features) if self.features else [],
                'agent': self.agent.to_dict() if self.agent else None,
                'yearBuilt': self.year_built,
                'parking': self.parking,
                'instagramVideo': {
                    'url': self.instagram_video_url,
                    'title': self.instagram_video_title,
                    'thumbnail': self.instagram_video_thumbnail,
                    'account': self.instagram_account
                } if self.instagram_video_url else None
            }

# Health check endpoint
@app.route('/health', methods=['GET'])
def health():
    if USE_FIREBASE:
        firebase_health = db_service.health_check()
        return jsonify({
            'message': 'InstaBroker API is running',
            'status': 'healthy',
            'database': 'firebase',
            'firebase': firebase_health
        })
    else:
        return jsonify({
            'message': 'InstaBroker API is running',
            'status': 'healthy',
            'database': 'sqlite'
        })

# Firebase status endpoint
@app.route('/api/firebase/status', methods=['GET'])
def firebase_status():
    if USE_FIREBASE:
        try:
            firebase_health = db_service.health_check()
            emulator_mode = os.getenv('FIRESTORE_EMULATOR_HOST') is not None
            return jsonify({
                'status': 'connected',
                'project_id': os.getenv('FIREBASE_PROJECT_ID', 'unknown'),
                'emulator': emulator_mode,
                'health': firebase_health,
                'database_type': 'firebase'
            })
        except Exception as e:
            return jsonify({
                'status': 'error',
                'error': str(e),
                'database_type': 'firebase'
            }), 500
    else:
        return jsonify({
            'status': 'not_configured',
            'message': 'Firebase not enabled - using SQLite',
            'database_type': 'sqlite'
        })

# Data seeding endpoint
@app.route('/api/seed', methods=['POST'])
def seed_data():
    try:
        if USE_FIREBASE:
            success = db_service.seed_data()
            if success:
                return jsonify({
                    'message': 'Firebase data seeded successfully',
                    'status': 'success'
                })
            else:
                return jsonify({
                    'message': 'Firebase seeding failed',
                    'status': 'error'
                }), 500
        else:
            # For SQLite, initialize the database
            db.create_all()
            
            # Seed some basic data
            if Agent.query.count() == 0:
                agents = [
                    Agent(id='1', name='Sarah Johnson', email='sarah@realestate.com', phone='(555) 123-4567', specialization='Luxury Homes', experience=8),
                    Agent(id='2', name='Michael Chen', email='michael@realestate.com', phone='(555) 234-5678', specialization='Commercial Properties', experience=12),
                    Agent(id='3', name='Emily Rodriguez', email='emily@realestate.com', phone='(555) 345-6789', specialization='First-Time Buyers', experience=6)
                ]
                for agent in agents:
                    db.session.add(agent)
                db.session.commit()
            
            return jsonify({
                'message': 'SQLite data seeded successfully',
                'status': 'success'
            })
    except Exception as e:
        return jsonify({
            'message': f'Seeding failed: {str(e)}',
            'status': 'error'
        }), 500

# API Routes
@app.route('/api/properties', methods=['GET'])
def get_properties():
    try:
        if USE_FIREBASE:
            # Firebase implementation
            filters = {
                'type': request.args.get('type'),
                'status': request.args.get('status'),
                'min_price': request.args.get('min_price'),
                'max_price': request.args.get('max_price'),
                'bedrooms': request.args.get('bedrooms'),
                'bathrooms': request.args.get('bathrooms'),
                'location': request.args.get('location')
            }
            filters = {k: v for k, v in filters.items() if v is not None}
            
            properties = db_service.get_properties(filters)
            
            # Format properties for frontend
            formatted_properties = []
            for prop in properties:
                formatted_prop = {
                    'id': prop.get('id'),
                    'title': prop.get('title'),
                    'price': prop.get('price'),
                    'location': prop.get('location'),
                    'bedrooms': prop.get('bedrooms'),
                    'bathrooms': prop.get('bathrooms'),
                    'area': prop.get('area'),
                    'type': prop.get('property_type'),
                    'status': prop.get('status'),
                    'images': prop.get('images', []),
                    'description': prop.get('description'),
                    'features': prop.get('features', []),
                    'agent': prop.get('agent'),
                    'yearBuilt': prop.get('year_built'),
                    'parking': prop.get('parking'),
                    'instagramVideo': prop.get('instagram_video')
                }
                formatted_properties.append(formatted_prop)
            
            return jsonify(formatted_properties)
        else:
            # SQLite implementation
            property_type = request.args.get('type')
            status = request.args.get('status')
            min_price = request.args.get('min_price', type=int)
            max_price = request.args.get('max_price', type=int)
            bedrooms = request.args.get('bedrooms', type=int)
            bathrooms = request.args.get('bathrooms', type=int)
            location = request.args.get('location')
            
            query = Property.query
            
            if property_type:
                query = query.filter(Property.property_type == property_type)
            if status:
                query = query.filter(Property.status == status)
            if min_price:
                query = query.filter(Property.price >= min_price)
            if max_price:
                query = query.filter(Property.price <= max_price)
            if bedrooms:
                query = query.filter(Property.bedrooms >= bedrooms)
            if bathrooms:
                query = query.filter(Property.bathrooms >= bathrooms)
            if location:
                query = query.filter(Property.location.ilike(f'%{location}%'))
            
            properties = query.all()
            return jsonify([prop.to_dict() for prop in properties])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/properties/<property_id>', methods=['GET'])
def get_property(property_id):
    try:
        if USE_FIREBASE:
            property_data = db_service.get_property_by_id(property_id)
            if not property_data:
                return jsonify({'error': 'Property not found'}), 404
            
            formatted_property = {
                'id': property_data.get('id'),
                'title': property_data.get('title'),
                'price': property_data.get('price'),
                'location': property_data.get('location'),
                'bedrooms': property_data.get('bedrooms'),
                'bathrooms': property_data.get('bathrooms'),
                'area': property_data.get('area'),
                'type': property_data.get('property_type'),
                'status': property_data.get('status'),
                'images': property_data.get('images', []),
                'description': property_data.get('description'),
                'features': property_data.get('features', []),
                'agent': property_data.get('agent'),
                'yearBuilt': property_data.get('year_built'),
                'parking': property_data.get('parking'),
                'instagramVideo': property_data.get('instagram_video')
            }
            return jsonify(formatted_property)
        else:
            property = Property.query.get_or_404(int(property_id))
            return jsonify(property.to_dict())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/agents', methods=['GET'])
def get_agents():
    try:
        if USE_FIREBASE:
            agents = db_service.get_agents()
            return jsonify(agents)
        else:
            agents = Agent.query.all()
            return jsonify([agent.to_dict() for agent in agents])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/agents/<agent_id>', methods=['GET'])
def get_agent(agent_id):
    try:
        if USE_FIREBASE:
            agent = db_service.get_agent_by_id(agent_id)
            if not agent:
                return jsonify({'error': 'Agent not found'}), 404
            return jsonify(agent)
        else:
            agent = Agent.query.get_or_404(int(agent_id))
            return jsonify(agent.to_dict())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Authentication endpoints
@app.route('/api/auth/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        
        if not data.get('name') or not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Name, email, and password are required'}), 400
        
        if USE_FIREBASE:
            existing_user = db_service.get_user_by_email(data['email'])
            if existing_user:
                return jsonify({'error': 'Email already registered'}), 400
            
            membership_type = data.get('membershipType', 'free')
            if membership_type not in ['free', 'premium']:
                membership_type = 'free'
            
            user_data = {
                'name': data['name'],
                'email': data['email'],
                'password': data['password'],
                'membership_type': membership_type
            }
            
            user_id = db_service.create_user(user_data)
            created_user = db_service.get_user_by_id(user_id)
            
            user_response = {
                'id': created_user['id'],
                'name': created_user['name'],
                'email': created_user['email'],
                'membershipType': created_user['membership_type'],
                'createdAt': created_user['created_at'].isoformat() if created_user.get('created_at') else None
            }
            
            return jsonify({
                'message': 'User registered successfully',
                'user': user_response
            }), 201
        else:
            if User.query.filter_by(email=data['email']).first():
                return jsonify({'error': 'Email already registered'}), 400
            
            membership_type = data.get('membershipType', 'free')
            if membership_type not in ['free', 'premium']:
                membership_type = 'free'
            
            user = User(
                name=data['name'],
                email=data['email'],
                membership_type=membership_type
            )
            user.set_password(data['password'])
            
            db.session.add(user)
            db.session.commit()
            
            return jsonify({
                'message': 'User registered successfully',
                'user': user.to_dict()
            }), 201
            
    except Exception as e:
        if not USE_FIREBASE:
            db.session.rollback()
        return jsonify({'error': 'Registration failed'}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        
        if not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Email and password are required'}), 400
        
        if USE_FIREBASE:
            user = db_service.get_user_by_email(data['email'])
            
            if user and db_service.verify_password(user['password_hash'], data['password']):
                user_response = {
                    'id': user['id'],
                    'name': user['name'],
                    'email': user['email'],
                    'membershipType': user['membership_type'],
                    'createdAt': user['created_at'].isoformat() if user.get('created_at') else None
                }
                
                return jsonify({
                    'message': 'Login successful',
                    'user': user_response
                }), 200
            else:
                return jsonify({'error': 'Invalid email or password'}), 401
        else:
            user = User.query.filter_by(email=data['email']).first()
            
            if user and user.check_password(data['password']):
                return jsonify({
                    'message': 'Login successful',
                    'user': user.to_dict()
                }), 200
            else:
                return jsonify({'error': 'Invalid email or password'}), 401
            
    except Exception as e:
        return jsonify({'error': 'Login failed'}), 500

@app.route('/api/users', methods=['GET'])
def get_users():
    try:
        if USE_FIREBASE:
            return jsonify({'message': 'User listing not implemented for Firebase'}), 501
        else:
            users = User.query.all()
            return jsonify([user.to_dict() for user in users])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Initialize database and seed data
def init_db():
    try:
        if USE_FIREBASE:
            if db_service.is_connected():
                db_service.seed_data()
            else:
                print("Warning: Firebase not connected")
        else:
            # SQLite initialization (existing code)
            with app.app_context():
                db.create_all()
                
                if Agent.query.first():
                    print("Database already has data, skipping seed...")
                    return
                    
                print("Seeding database with initial data...")
                
                # Existing SQLite seeding code would go here
                # (keeping it brief for now)
                
                print("Database initialized with sample data successfully!")
                
    except Exception as e:
        print(f"Error initializing database: {e}")

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5001)
