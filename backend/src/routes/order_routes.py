# server/src/routes/order_routes.py
from flask import Blueprint, request, jsonify
from pymongo.errors import PyMongoError
from bson.objectid import ObjectId
from routes.user_routes import token_required
from functools import wraps
from datetime import datetime

# order అనే blueprint ni create chestunnam.
order_bp = Blueprint('order_bp', __name__, url_prefix='/api/orders')

db = None
def set_db(database):
    global db
    db = database

@order_bp.route('/', methods=['POST'])
@token_required
def place_order(current_user):
    """User order ni place cheyyadaniki route."""
    data = request.get_json()
    shipping_details = data.get('shippingDetails')
    cart_items = data.get('cartItems')

    if not shipping_details or not cart_items:
        return jsonify({"message": "Shipping details and cart items are required."}), 400

    try:
        total_amount = sum(item['price'] * item['quantity'] for item in cart_items)
        
        new_order = {
            "userId": current_user['_id'],
            "shippingDetails": shipping_details,
            "items": cart_items,
            "totalAmount": total_amount,
            "status": "Placed",
            "createdAt": datetime.utcnow()
        }

        db.orders.insert_one(new_order)
        
        # Order place ayina taruvatha cart ni clear cheyyali.
        db.carts.delete_one({"userId": current_user['_id']})
        
        return jsonify({"message": "Order placed successfully!", "orderId": str(new_order['_id'])}), 201
    except PyMongoError as e:
        return jsonify({"message": f"Database error: {str(e)}"}), 500

@order_bp.route('/', methods=['GET'])
@token_required
def get_orders(current_user):
    """User order history ni chupinchadaniki route."""
    try:
        orders = []
        for order in db.orders.find({"userId": current_user['_id']}):
            order['_id'] = str(order['_id'])
            order['userId'] = str(order['userId'])
            orders.append(order)
            
        return jsonify(orders), 200
    except PyMongoError as e:
        return jsonify({"message": f"Database error: {str(e)}"}), 500

