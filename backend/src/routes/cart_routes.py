# server/src/routes/cart_routes.py
from flask import Blueprint, request, jsonify
from pymongo.errors import PyMongoError
from bson.objectid import ObjectId
# User routes nundi token_required ni import cheyyadam chala mukhyam.
from routes.user_routes import token_required
from functools import wraps

# cart అనే blueprint ni create chestunnam.
cart_bp = Blueprint('cart_bp', __name__, url_prefix='/api/cart')

db = None
def set_db(database):
    global db
    db = database
    
@cart_bp.route('', methods=['GET']) # Route lo chivarini slash ledu.
@token_required
def get_cart(current_user):
    """User cart details ni teesukuntundi."""
    try:
        cart = db.carts.find_one({"userId": current_user['_id']})
        if not cart:
            return jsonify({"cartItems": []}), 200
        
        cart['_id'] = str(cart['_id'])
        cart['userId'] = str(cart['userId'])
        
        return jsonify(cart), 200
    except PyMongoError as e:
        return jsonify({"message": f"Database error: {str(e)}"}), 500

@cart_bp.route('/add', methods=['POST'])
@token_required
def add_to_cart(current_user):
    """Product ni cart lo add cheyyadaniki route."""
    data = request.get_json()
    product_id = data.get('productId')
    quantity = data.get('quantity', 1)

    if not product_id:
        return jsonify({"message": "Product ID is required."}), 400

    try:
        cart = db.carts.find_one({"userId": current_user['_id']})
        product = db.products.find_one({"_id": ObjectId(product_id)})
        if not product:
            return jsonify({"message": "Product not found."}), 404

        cart_item = {
            "_id": product_id,
            "name": product['name'],
            "price": product['price'],
            "image": product['image'],
            "quantity": int(quantity)
        }

        if cart:
            product_exists = False
            for item in cart['cartItems']:
                if item['_id'] == product_id:
                    item['quantity'] += int(quantity)
                    product_exists = True
                    break
            
            if not product_exists:
                cart['cartItems'].append(cart_item)
            
            db.carts.update_one(
                {"_id": cart['_id']},
                {"$set": {"cartItems": cart['cartItems']}}
            )
        else:
            new_cart = {
                "userId": current_user['_id'],
                "cartItems": [cart_item]
            }
            db.carts.insert_one(new_cart)

        return jsonify({"message": "Product added to cart successfully!"}), 200
    except PyMongoError as e:
        return jsonify({"message": f"Database error: {str(e)}"}), 500


@cart_bp.route('/remove/<string:product_id>', methods=['DELETE'])
@token_required
def remove_from_cart(current_user, product_id):
    """Product ni cart nundi remove cheyyadaniki route."""
    try:
        cart = db.carts.find_one({"userId": current_user['_id']})
        if not cart:
            return jsonify({"message": "Cart not found."}), 404

        updated_cart_items = [item for item in cart['cartItems'] if item['_id'] != product_id]

        db.carts.update_one(
            {"_id": cart['_id']},
            {"$set": {"cartItems": updated_cart_items}}
        )

        return jsonify({"message": "Product removed from cart."}), 200
    except PyMongoError as e:
        return jsonify({"message": f"Database error: {str(e)}"}), 500


@cart_bp.route('/update-quantity/<string:product_id>', methods=['PUT'])
@token_required
def update_quantity(current_user, product_id):
    """Cart lo product quantity ni update cheyyadaniki route."""
    data = request.get_json()
    new_quantity = data.get('quantity')

    if not new_quantity or new_quantity < 1:
        return jsonify({"message": "Quantity must be at least 1."}), 400

    try:
        cart = db.carts.find_one({"userId": current_user['_id']})
        if not cart:
            return jsonify({"message": "Cart not found."}), 404
        
        updated_cart_items = []
        product_found = False
        for item in cart['cartItems']:
            if item['_id'] == product_id:
                item['quantity'] = new_quantity
                product_found = True
            updated_cart_items.append(item)

        if not product_found:
            return jsonify({"message": "Product not found in cart."}), 404

        db.carts.update_one(
            {"_id": cart['_id']},
            {"$set": {"cartItems": updated_cart_items}}
        )

        return jsonify({"message": "Product quantity updated."}), 200
    except PyMongoError as e:
        return jsonify({"message": f"Database error: {str(e)}"}), 500
