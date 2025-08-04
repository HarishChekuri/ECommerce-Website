# server/src/routes/wishlist_routes.py
from flask import Blueprint, request, jsonify
from pymongo.errors import PyMongoError
from bson.objectid import ObjectId
from routes.user_routes import token_required
from functools import wraps

# wishlist అనే blueprint ni create chestunnam.
wishlist_bp = Blueprint('wishlist_bp', __name__, url_prefix='/api/wishlist')

db = None
def set_db(database):
    global db
    db = database

@wishlist_bp.route('/', methods=['GET'])
@token_required
def get_wishlist(current_user):
    """User wishlist details ni teesukuntundi."""
    try:
        wishlist = db.wishlists.find_one({"userId": current_user['_id']})
        if not wishlist:
            return jsonify({"wishlistItems": []}), 200 # Wishlist lekapothe empty list ni pampistam.
        
        wishlist['_id'] = str(wishlist['_id'])
        wishlist['userId'] = str(wishlist['userId'])
        
        return jsonify(wishlist), 200
    except PyMongoError as e:
        return jsonify({"message": f"Database error: {str(e)}"}), 500

@wishlist_bp.route('/add', methods=['POST'])
@token_required
def add_to_wishlist(current_user):
    """Product ni wishlist lo add cheyyadaniki route."""
    data = request.get_json()
    product_id = data.get('productId')

    if not product_id:
        return jsonify({"message": "Product ID is required."}), 400

    try:
        wishlist = db.wishlists.find_one({"userId": current_user['_id']})
        product = db.products.find_one({"_id": ObjectId(product_id)})
        if not product:
            return jsonify({"message": "Product not found."}), 404

        wishlist_item = {
            "_id": product_id,
            "name": product['name'],
            "price": product['price'],
            "image": product['image'],
        }

        if wishlist:
            # Wishlist lo product already unte, update cheyyakunda response pampistam.
            for item in wishlist['wishlistItems']:
                if item['_id'] == product_id:
                    return jsonify({"message": "Product already in wishlist."}), 409
            
            wishlist['wishlistItems'].append(wishlist_item)
            
            db.wishlists.update_one(
                {"_id": wishlist['_id']},
                {"$set": {"wishlistItems": wishlist['wishlistItems']}}
            )
        else:
            new_wishlist = {
                "userId": current_user['_id'],
                "wishlistItems": [wishlist_item]
            }
            db.wishlists.insert_one(new_wishlist)

        return jsonify({"message": "Product added to wishlist successfully!"}), 200
    except PyMongoError as e:
        return jsonify({"message": f"Database error: {str(e)}"}), 500


@wishlist_bp.route('/remove/<string:product_id>', methods=['DELETE'])
@token_required
def remove_from_wishlist(current_user, product_id):
    """Product ni wishlist nundi remove cheyyadaniki route."""
    try:
        wishlist = db.wishlists.find_one({"userId": current_user['_id']})
        if not wishlist:
            return jsonify({"message": "Wishlist not found."}), 404

        updated_wishlist_items = [item for item in wishlist['wishlistItems'] if item['_id'] != product_id]

        db.wishlists.update_one(
            {"_id": wishlist['_id']},
            {"$set": {"wishlistItems": updated_wishlist_items}}
        )

        return jsonify({"message": "Product removed from wishlist."}), 200
    except PyMongoError as e:
        return jsonify({"message": f"Database error: {str(e)}"}), 500
