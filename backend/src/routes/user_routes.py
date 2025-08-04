# server/src/routes/user_routes.py
from flask import Blueprint, request, jsonify
from pymongo.errors import PyMongoError
import bcrypt
import os
import jwt
from datetime import datetime, timedelta
from bson.objectid import ObjectId
from functools import wraps

# user అనే blueprint ni create chestunnam.
user_bp = Blueprint('user_bp', __name__, url_prefix='/api/users')

# MongoDB database instance ni store cheyyadaniki oka variable.
db = None

# main app nundi database instance ni set cheyyadaniki oka function.
def set_db(database):
    global db
    db = database

def create_jwt_token(user_id):
    """User id tho JWT token create cheyyadaniki function."""
    # Token expiry time 24 hours ki set chesam.
    payload = {
        'exp': datetime.utcnow() + timedelta(days=1),
        'iat': datetime.utcnow(),
        'sub': str(user_id) # MongoDB ObjectId ni string ga marustunnam.
    }
    return jwt.encode(
        payload,
        os.getenv('SECRET_KEY'), # .env nundi secret key teesukuntundi.
        algorithm='HS256'
    )

def token_required(f):
    """Protected routes kosam decorator. Request lo token verify chestundi."""
    # Ee line `decorated_function` ki original function name ni isthundi.
    @wraps(f) 
    def decorated_function(*args, **kwargs):
        token = None
        # Request headers lo token ni chustundi.
        if 'x-access-token' in request.headers:
            token = request.headers['x-access-token']
        
        if not token:
            return jsonify({'message': 'Token is missing!'}), 401
        
        try:
            data = jwt.decode(token, os.getenv('SECRET_KEY'), algorithms=['HS256'])
            # Ikkada token nundi vachina string ni ObjectId ga convert chestunnam.
            current_user = db.users.find_one({"_id": ObjectId(data['sub'])})
            if not current_user:
                return jsonify({'message': 'Token is invalid!'}), 401
        except Exception as e:
            return jsonify({'message': 'Token is invalid!', 'error': str(e)}), 401
        
        return f(current_user, *args, **kwargs)
    return decorated_function


@user_bp.route('/signup', methods=['POST'])
def signup():
    # Frontend nundi vachina JSON data ni theesukuntunnam.
    data = request.get_json()
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')

    # Basic input validation.
    if not name or not email or not password:
        return jsonify({"message": "Name, email, and password are required"}), 400

    try:
        # User already exist ayyindo ledo check cheyyali.
        if db.users.find_one({"email": email}):
            return jsonify({"message": "User with this email already exists."}), 409
        
        # Password ni encrypt cheyyadaniki salt generate cheyyali.
        # bcrypt library ni use chesi password ni hash chestunnam.
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        
        # Kotha user document ni create cheyyadam.
        new_user = {
            "name": name,
            "email": email,
            "password": hashed_password.decode('utf-8')
        }
        
        # Kotha user ni 'users' collection lo save cheyyadam.
        db.users.insert_one(new_user)
        
        # Success response pampinchadam.
        return jsonify({"message": "User registered successfully!"}), 201

    except PyMongoError as e:
        # Database operations lo error vaste ee block run avutundi.
        return jsonify({"message": f"Database error: {str(e)}"}), 500
    
    except Exception as e:
        # General error vaste ee block run avutundi.
        return jsonify({"message": f"An unexpected error occurred: {str(e)}"}), 500


@user_bp.route('/login', methods=['POST'])
def login():
    # Frontend nundi vachina JSON data ni theesukuntunnam.
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    # Basic input validation.
    if not email or not password:
        return jsonify({"message": "Email and password are required"}), 400

    try:
        # Database lo user ni find cheyyadam.
        user = db.users.find_one({"email": email})
        
        # User dhorakapothe error message chupinchadam.
        if not user:
            return jsonify({"message": "Invalid credentials."}), 401
        
        # User dhorikithe password ni match cheyyadam.
        # bcrypt.checkpw() method tho stored hashed password ni, input password ni compare chestundi.
        if bcrypt.checkpw(password.encode('utf-8'), user['password'].encode('utf-8')):
            # Password match aithe JWT token ni create chesi response lo pampinchadam.
            # user['_id'] ni id ga pampistunnam.
            token = create_jwt_token(user['_id'])
            return jsonify({"message": "Login successful!", "token": token}), 200
        else:
            # Password match kakapothe error message pampinchadam.
            return jsonify({"message": "Invalid credentials."}), 401

    except PyMongoError as e:
        return jsonify({"message": f"Database error: {str(e)}"}), 500

    except Exception as e:
        return jsonify({"message": f"An unexpected error occurred: {str(e)}"}), 500

# Kotha route: User profile ni update cheyyadaniki
@user_bp.route('/profile', methods=['PUT'])
@token_required
def update_profile(current_user):
    data = request.get_json()
    name = data.get('name')
    
    if not name:
        return jsonify({"message": "Name is required."}), 400
    
    try:
        db.users.update_one(
            {"_id": current_user['_id']},
            {"$set": {"name": name}}
        )
        return jsonify({"message": "Profile updated successfully!"}), 200
    except PyMongoError as e:
        return jsonify({"message": f"Database error: {str(e)}"}), 500


@user_bp.route('/protected', methods=['GET'])
@token_required
def protected_route(current_user):
    """Token validate chesina taruvata matrame ee route access avuthundi."""
    return jsonify({
        "message": "This is a protected route! Welcome!",
        "user": {
            "name": current_user['name'],
            "email": current_user['email']
        }
    })
