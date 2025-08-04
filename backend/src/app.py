# app.py
from flask import Flask, jsonify
from flask_cors import CORS
from pymongo import MongoClient
import os
from dotenv import load_dotenv
from routes.user_routes import user_bp, set_db as set_user_db
from routes.product_routes import product_bp, set_db as set_product_db
from routes.cart_routes import cart_bp, set_db as set_cart_db
from routes.order_routes import order_bp, set_db as set_order_db
from routes.wishlist_routes import wishlist_bp, set_db as set_wishlist_db # Kotha wishlist blueprint ni import chesamu.
from bson.objectid import ObjectId

# .env file nundi environment variables ni load chestundi.
load_dotenv()

# Flask app instance ni create cheyyadam.
app = Flask(__name__)

# React frontend and Flask backend madhya communication kosam CORS ni enable cheyyali.
# Manam React app default ga run chese port ni allow chesam.
CORS(app, resources={r"/*": {"origins": "http://localhost:3000"}})

# MongoDB database ki connect avvadam.
try:
    mongo_uri = os.getenv("MONGO_URI")
    if not mongo_uri:
        raise ValueError("MONGO_URI is not set in the environment variables.")
    
    client = MongoClient(mongo_uri)
    db = client.ecommerce_db
    print("Successfully connected to MongoDB!")
    
    # All routes lo database instances ni set cheyyadam.
    set_user_db(db)
    set_product_db(db)
    set_cart_db(db)
    set_order_db(db)
    set_wishlist_db(db) # Wishlist routes lo database ni set chesamu.

except Exception as e:
    print(f"Error connecting to MongoDB: {e}")
    db = None

# Routes ni app ki register cheyyadam.
app.register_blueprint(user_bp)
app.register_blueprint(product_bp)
app.register_blueprint(cart_bp)
app.register_blueprint(order_bp)
app.register_blueprint(wishlist_bp) # Kotha wishlist blueprint ni register chesamu.

# Welcome route.
@app.route('/')
def home():
    return "Hello, this is the E-commerce Backend!"

# Server ni run cheyyadam.
if __name__ == '__main__':
    app.run(debug=True, port=5000)
