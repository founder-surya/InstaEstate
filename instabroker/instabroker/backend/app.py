from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
import hashlib
import secrets

app = Flask(__name__)
CORS(app)

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///properties.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    membership_type = db.Column(db.String(20), default='free')  # free, premium
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        """Hash and set password"""
        salt = secrets.token_hex(16)
        self.password_hash = salt + ':' + hashlib.sha256((salt + password).encode()).hexdigest()
    
    def check_password(self, password):
        """Check if provided password matches hash"""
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
    property_type = db.Column(db.String(50), nullable=False)  # house, apartment, condo, townhouse
    status = db.Column(db.String(50), nullable=False)  # for-sale, for-rent, sold
    images = db.Column(db.Text)  # JSON string of image URLs
    description = db.Column(db.Text)
    features = db.Column(db.Text)  # JSON string of features
    agent_id = db.Column(db.Integer, db.ForeignKey('agent.id'), nullable=False)
    year_built = db.Column(db.Integer)
    parking = db.Column(db.Integer)
    # Instagram video details
    instagram_video_url = db.Column(db.String(500))  # Instagram video/reel URL
    instagram_video_title = db.Column(db.String(200))  # Video title/caption
    instagram_video_thumbnail = db.Column(db.String(500))  # Video thumbnail URL
    instagram_account = db.Column(db.String(100))  # Instagram account username
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    agent = db.relationship('Agent', backref=db.backref('properties', lazy=True))
    
    def to_dict(self):
        import json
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

# API Routes
@app.route('/api/properties', methods=['GET'])
def get_properties():
    # Get query parameters for filtering
    property_type = request.args.get('type')
    status = request.args.get('status')
    min_price = request.args.get('min_price', type=int)
    max_price = request.args.get('max_price', type=int)
    bedrooms = request.args.get('bedrooms', type=int)
    bathrooms = request.args.get('bathrooms', type=int)
    location = request.args.get('location')
    
    # Build query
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

@app.route('/api/properties/<int:property_id>', methods=['GET'])
def get_property(property_id):
    property = Property.query.get_or_404(property_id)
    return jsonify(property.to_dict())

@app.route('/api/agents', methods=['GET'])
def get_agents():
    agents = Agent.query.all()
    return jsonify([agent.to_dict() for agent in agents])

@app.route('/api/agents/<int:agent_id>', methods=['GET'])
def get_agent(agent_id):
    agent = Agent.query.get_or_404(agent_id)
    return jsonify(agent.to_dict())

# Authentication endpoints
@app.route('/api/auth/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get('name') or not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Name, email, and password are required'}), 400
        
        # Check if user already exists
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'Email already registered'}), 400
        
        # Validate membership type
        membership_type = data.get('membershipType', 'free')
        if membership_type not in ['free', 'premium']:
            membership_type = 'free'
        
        # Create new user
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
        db.session.rollback()
        return jsonify({'error': 'Registration failed'}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        
        if not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Email and password are required'}), 400
        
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
    """Admin endpoint to list all users (for development purposes)"""
    users = User.query.all()
    return jsonify([user.to_dict() for user in users])

# Initialize database and seed data
def init_db():
    try:
        with app.app_context():
            db.create_all()
            
            # Check if data already exists
            if Agent.query.first():
                print("Database already has data, skipping seed...")
                return
                
            print("Seeding database with initial data...")
            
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
            
            for agent_data in agents_data:
                agent = Agent(**agent_data)
                db.session.add(agent)
            
            db.session.commit()
            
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
                user = User(
                    name=user_data['name'],
                    email=user_data['email'],
                    membership_type=user_data['membership_type']
                )
                user.set_password(user_data['password'])
                db.session.add(user)
            
            db.session.commit()
            
            # Seed properties
            import json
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
                    'images': json.dumps([
                        'https://images.pexels.com/photos/1643383/pexels-photo-1643383.jpeg?auto=compress&cs=tinysrgb&w=800',
                        'https://images.pexels.com/photos/1571460/pexels-photo-1571460.jpeg?auto=compress&cs=tinysrgb&w=800'
                    ]),
                    'description': 'Stunning modern loft in the heart of downtown with floor-to-ceiling windows, hardwood floors, and premium finishes throughout.',
                    'features': json.dumps(['Hardwood Floors', 'Floor-to-ceiling Windows', 'Modern Kitchen', 'In-unit Laundry', 'Balcony']),
                    'agent_id': 1,
                    'year_built': 2018,
                    'parking': 1,
                    'instagram_video_url': 'https://www.instagram.com/reel/CxYz123456/',
                    'instagram_video_title': 'Modern Downtown Loft Tour - Floor-to-ceiling windows & premium finishes! 🏙️✨',
                    'instagram_video_thumbnail': 'https://images.pexels.com/photos/1643383/pexels-photo-1643383.jpeg?auto=compress&cs=tinysrgb&w=400',
                    'instagram_account': 'rsland_properties'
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
                    'images': json.dumps([
                        'https://images.pexels.com/photos/1396122/pexels-photo-1396122.jpeg?auto=compress&cs=tinysrgb&w=800',
                        'https://images.pexels.com/photos/1396132/pexels-photo-1396132.jpeg?auto=compress&cs=tinysrgb&w=800'
                    ]),
                    'description': 'Magnificent family estate featuring spacious rooms, gourmet kitchen, and beautifully landscaped grounds.',
                    'features': json.dumps(['Swimming Pool', 'Gourmet Kitchen', 'Walk-in Closets', 'Home Theater', 'Wine Cellar']),
                    'agent_id': 1,
                    'year_built': 2015,
                    'parking': 3,
                    'instagram_video_url': 'https://www.instagram.com/reel/BvHs789012/',
                    'instagram_video_title': 'Beverly Hills Estate Walk-through - Swimming pool, home theater & wine cellar! 🏡🍷',
                    'instagram_video_thumbnail': 'https://images.pexels.com/photos/1396122/pexels-photo-1396122.jpeg?auto=compress&cs=tinysrgb&w=400',
                    'instagram_account': 'luxury_homes_la'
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
                    'images': json.dumps([
                        'https://images.pexels.com/photos/1438832/pexels-photo-1438832.jpeg?auto=compress&cs=tinysrgb&w=800',
                        'https://images.pexels.com/photos/1438834/pexels-photo-1438834.jpeg?auto=compress&cs=tinysrgb&w=800'
                    ]),
                    'description': 'Perfect family home in a quiet neighborhood with updated kitchen and spacious backyard.',
                    'features': json.dumps(['Updated Kitchen', 'Spacious Backyard', 'Garage', 'Fireplace', 'Hardwood Floors']),
                    'agent_id': 3,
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
                    'images': json.dumps([
                        'https://images.pexels.com/photos/1571468/pexels-photo-1571468.jpeg?auto=compress&cs=tinysrgb&w=800',
                        'https://images.pexels.com/photos/1571463/pexels-photo-1571463.jpeg?auto=compress&cs=tinysrgb&w=800'
                    ]),
                    'description': 'Breathtaking ocean views from this luxury condo with modern amenities and beach access.',
                    'features': json.dumps(['Ocean View', 'Beach Access', 'Concierge', 'Fitness Center', 'Rooftop Pool']),
                    'agent_id': 2,
                    'year_built': 2020,
                    'parking': 1,
                    'instagram_video_url': 'https://www.instagram.com/reel/MiAm345678/',
                    'instagram_video_title': 'Miami Beach Condo - Ocean views & luxury amenities! 🌊☀️ #MiamiBeach',
                    'instagram_video_thumbnail': 'https://images.pexels.com/photos/1571468/pexels-photo-1571468.jpeg?auto=compress&cs=tinysrgb&w=400',
                    'instagram_account': 'miami_beach_living'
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
                    'images': json.dumps([
                        'https://images.pexels.com/photos/1454804/pexels-photo-1454804.jpeg?auto=compress&cs=tinysrgb&w=800',
                        'https://images.pexels.com/photos/1454806/pexels-photo-1454806.jpeg?auto=compress&cs=tinysrgb&w=800'
                    ]),
                    'description': 'Exclusive penthouse with panoramic city views, private elevator, and luxury finishes throughout.',
                    'features': json.dumps(['City Views', 'Private Elevator', 'Chef\'s Kitchen', 'Master Suite', 'Terrace']),
                    'agent_id': 1,
                    'year_built': 2022,
                    'parking': 2,
                    'instagram_video_url': 'https://www.instagram.com/reel/NYc901234/',
                    'instagram_video_title': 'Manhattan Penthouse Tour - Panoramic city views & private elevator! 🏙️🏢',
                    'instagram_video_thumbnail': 'https://images.pexels.com/photos/1454804/pexels-photo-1454804.jpeg?auto=compress&cs=tinysrgb&w=400',
                    'instagram_account': 'manhattan_luxury'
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
                    'images': json.dumps([
                        'https://images.pexels.com/photos/1396132/pexels-photo-1396132.jpeg?auto=compress&cs=tinysrgb&w=800',
                        'https://images.pexels.com/photos/1396122/pexels-photo-1396122.jpeg?auto=compress&cs=tinysrgb&w=800'
                    ]),
                    'description': 'Beautiful townhouse in historic neighborhood with modern updates and private patio.',
                    'features': json.dumps(['Historic Charm', 'Modern Updates', 'Private Patio', 'Exposed Brick', 'High Ceilings']),
                    'agent_id': 3,
                    'year_built': 1995,
                    'parking': 1
                }
            ]
            
            for prop_data in properties_data:
                property = Property(**prop_data)
                db.session.add(property)
            
            db.session.commit()
            print("Database initialized with sample data successfully!")
            
    except Exception as e:
        print(f"Error initializing database: {e}")
        import traceback
        traceback.print_exc()

# Add a simple health check endpoint
@app.route('/health')
def health_check():
    return jsonify({'status': 'healthy', 'message': 'RSLand API is running'})

@app.route('/')
def home():
    return jsonify({
        'message': 'Welcome to RSLand API',
        'endpoints': {
            'properties': '/api/properties',
            'agents': '/api/agents',
            'health': '/health'
        }
    })

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5001)
