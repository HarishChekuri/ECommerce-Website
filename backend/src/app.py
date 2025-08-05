from flask import Flask, jsonify
from flask_cors import CORS
from pymongo import MongoClient
import os
from dotenv import load_dotenv
from routes.user_routes import user_bp, set_db as set_user_db
from routes.product_routes import product_bp, set_db as set_product_db
from routes.cart_routes import cart_bp, set_db as set_cart_db
from routes.order_routes import order_bp, set_db as set_order_db
from routes.wishlist_routes import wishlist_bp, set_db as set_wishlist_db 
from bson.objectid import ObjectId

load_dotenv()

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "http://localhost:3000"}})

try:
    mongo_uri = os.getenv("MONGO_URI")
    if not mongo_uri:
        raise ValueError("MONGO_URI is not set in the environment variables.")
    
    client = MongoClient(mongo_uri)
    db = client.ecommerce_db
    print("Successfully connected to MongoDB!")
    
    set_user_db(db)
    set_product_db(db)
    set_cart_db(db)
    set_order_db(db)
    set_wishlist_db(db) 

except Exception as e:
    print(f"Error connecting to MongoDB: {e}")
    db = None

app.register_blueprint(user_bp)
app.register_blueprint(product_bp)
app.register_blueprint(cart_bp)
app.register_blueprint(order_bp)
app.register_blueprint(wishlist_bp) 

@app.route('/')
def home():
    return "Hello, this is the E-commerce Backend!"

# To run the Server.
if __name__ == '__main__':
    app.run(debug=True, port=5000)
