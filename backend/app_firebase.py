from flask import Flask, jsonify, request
from flask_cors import CORS
import os
from firebase_service import FirebaseService

app = Flask(__name__)
CORS(app)

# Initialize Firebase service
firebase_service = FirebaseService()

# Health check endpoint
@app.route('/health', methods=['GET'])
def health():
    firebase_health = firebase_service.health_check()
    return jsonify({
        'message': 'RSLand API is running',
        'status': 'healthy',
        'firebase': firebase_health
    })

# API Routes
@app.route('/api/properties', methods=['GET'])
def get_properties():
    try:
        # Get query parameters for filtering
        filters = {
            'type': request.args.get('type'),
            'status': request.args.get('status'),
            'min_price': request.args.get('min_price'),
            'max_price': request.args.get('max_price'),
            'bedrooms': request.args.get('bedrooms'),
            'bathrooms': request.args.get('bathrooms'),
            'location': request.args.get('location')
        }
        
        # Remove None values
        filters = {k: v for k, v in filters.items() if v is not None}
        
        properties = firebase_service.get_properties(filters)
        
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
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/properties/<property_id>', methods=['GET'])
def get_property(property_id):
    try:
        property_data = firebase_service.get_property_by_id(property_id)
        if not property_data:
            return jsonify({'error': 'Property not found'}), 404
        
        # Format property for frontend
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
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/agents', methods=['GET'])
def get_agents():
    try:
        agents = firebase_service.get_agents()
        return jsonify(agents)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/agents/<agent_id>', methods=['GET'])
def get_agent(agent_id):
    try:
        agent = firebase_service.get_agent_by_id(agent_id)
        if not agent:
            return jsonify({'error': 'Agent not found'}), 404
        return jsonify(agent)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Authentication endpoints
@app.route('/api/auth/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get('name') or not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Name, email, and password are required'}), 400
        
        # Check if user already exists
        existing_user = firebase_service.get_user_by_email(data['email'])
        if existing_user:
            return jsonify({'error': 'Email already registered'}), 400
        
        # Validate membership type
        membership_type = data.get('membershipType', 'free')
        if membership_type not in ['free', 'premium']:
            membership_type = 'free'
        
        # Create new user
        user_data = {
            'name': data['name'],
            'email': data['email'],
            'password': data['password'],
            'membership_type': membership_type
        }
        
        user_id = firebase_service.create_user(user_data)
        
        # Get created user data (without password)
        created_user = firebase_service.get_user_by_id(user_id)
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
        
    except Exception as e:
        return jsonify({'error': 'Registration failed'}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        
        if not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Email and password are required'}), 400
        
        user = firebase_service.get_user_by_email(data['email'])
        
        if user and firebase_service.verify_password(user['password_hash'], data['password']):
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
            
    except Exception as e:
        return jsonify({'error': 'Login failed'}), 500

@app.route('/api/users', methods=['GET'])
def get_users():
    """Admin endpoint to list all users (for development purposes)"""
    try:
        # This would need to be implemented in firebase_service if needed
        return jsonify({'message': 'User listing not implemented'}), 501
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Initialize Firebase and seed data
def init_firebase():
    try:
        if firebase_service.is_connected():
            firebase_service.seed_data()
        else:
            print("Warning: Firebase not connected, running without database")
    except Exception as e:
        print(f"Error initializing Firebase: {e}")

if __name__ == '__main__':
    init_firebase()
    app.run(debug=True, host='0.0.0.0', port=5001)
