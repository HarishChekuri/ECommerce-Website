from flask import Blueprint, request, jsonify
from pymongo.errors import PyMongoError
import bcrypt
import os
import jwt
from datetime import datetime, timedelta
from bson.objectid import ObjectId
from functools import wraps

user_bp = Blueprint('user_bp', __name__, url_prefix='/api/users')
db = None
def set_db(database):
    global db
    db = database

def create_jwt_token(user_id):
    payload = {
        'exp': datetime.utcnow() + timedelta(days=1),
        'iat': datetime.utcnow(),
        'sub': str(user_id) 
    }
    return jwt.encode(
        payload,
        os.getenv('SECRET_KEY'), 
        algorithm='HS256'
    )

def token_required(f):
    @wraps(f) 
    def decorated_function(*args, **kwargs):
        token = None
        if 'x-access-token' in request.headers:
            token = request.headers['x-access-token']
        
        if not token:
            return jsonify({'message': 'Token is missing!'}), 401
        
        try:
            data = jwt.decode(token, os.getenv('SECRET_KEY'), algorithms=['HS256'])
            current_user = db.users.find_one({"_id": ObjectId(data['sub'])})
            if not current_user:
                return jsonify({'message': 'Token is invalid!'}), 401
        except Exception as e:
            return jsonify({'message': 'Token is invalid!', 'error': str(e)}), 401
        
        return f(current_user, *args, **kwargs)
    return decorated_function


@user_bp.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')

    if not name or not email or not password:
        return jsonify({"message": "Name, email, and password are required"}), 400

    try:
        if db.users.find_one({"email": email}):
            return jsonify({"message": "User with this email already exists."}), 409
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        
        new_user = {
            "name": name,
            "email": email,
            "password": hashed_password.decode('utf-8')
        }
        
        db.users.insert_one(new_user)
        
        return jsonify({"message": "User registered successfully!"}), 201

    except PyMongoError as e:
        return jsonify({"message": f"Database error: {str(e)}"}), 500
    
    except Exception as e:
        return jsonify({"message": f"An unexpected error occurred: {str(e)}"}), 500


@user_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({"message": "Email and password are required"}), 400

    try:
        user = db.users.find_one({"email": email})
        
        if not user:
            return jsonify({"message": "Invalid credentials."}), 401
        
        if bcrypt.checkpw(password.encode('utf-8'), user['password'].encode('utf-8')):
            token = create_jwt_token(user['_id'])
            return jsonify({"message": "Login successful!", "token": token}), 200
        else:
            return jsonify({"message": "Invalid credentials."}), 401

    except PyMongoError as e:
        return jsonify({"message": f"Database error: {str(e)}"}), 500

    except Exception as e:
        return jsonify({"message": f"An unexpected error occurred: {str(e)}"}), 500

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
    return jsonify({
        "message": "This is a protected route! Welcome!",
        "user": {
            "name": current_user['name'],
            "email": current_user['email']
        }
    })
