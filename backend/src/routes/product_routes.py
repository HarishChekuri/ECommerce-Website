# server/src/routes/product_routes.py
from flask import Blueprint, request, jsonify
from pymongo.errors import PyMongoError
from bson.objectid import ObjectId
from functools import wraps
# user_routes nundi token_required ni import cheyyadam.
from routes.user_routes import token_required

# product అనే blueprint ni create chestunnam.
product_bp = Blueprint('product_bp', __name__, url_prefix='/api/products')

db = None
def set_db(database):
    global db
    db = database


# Admin access kosam oka dummy decorator.
# Ikkada token_required tho paatu admin role check cheyyali.
# Ippudu simple ga oka decorator ni create chesam.
def admin_required(f):
    @wraps(f)
    def decorated_admin(*args, **kwargs):
        # Ikkada admin authentication logic undali.
        # token_required ni use chesi user ni identify cheyyali.
        # Ippudu temporary ga antha OK ani anukundam.
        return f(*args, **kwargs)
    return decorated_admin


@product_bp.route('/', methods=['POST'])
@token_required # Admin ki token avasaram
@admin_required
def add_product(current_user): # token_required decorator nundi current_user ni teesukuntundi.
    """Admin kosam kotha product add cheyadaniki route."""
    data = request.get_json()
    if not data or not data.get('name') or not data.get('price'):
        return jsonify({"message": "Product name and price are required."}), 400

    try:
        new_product = {
            "name": data['name'],
            "image": data.get('image', ''),
            "price": float(data['price']),
            "description": data.get('description', ''),
            "category": data.get('category', 'All'),
            "stock": int(data.get('stock', 0)),
            "ratings": data.get('ratings', {"rate": 0, "count": 0})
        }
        db.products.insert_one(new_product)
        return jsonify({"message": "Product added successfully!"}), 201
    except (ValueError, TypeError) as e:
        return jsonify({"message": f"Invalid data format: {str(e)}"}), 400
    except PyMongoError as e:
        return jsonify({"message": f"Database error: {str(e)}"}), 500


@product_bp.route('/', methods=['GET'])
def get_products():
    """Andariki products list chupinchadaniki route."""
    try:
        products = []
        for product in db.products.find():
            product['_id'] = str(product['_id'])
            products.append(product)
        
        return jsonify(products), 200
    except PyMongoError as e:
        return jsonify({"message": f"Database error: {str(e)}"}), 500


@product_bp.route('/<string:product_id>', methods=['GET'])
def get_product_by_id(product_id):
    """Oka product details chupinchadaniki route."""
    try:
        product = db.products.find_one({"_id": ObjectId(product_id)})
        if not product:
            return jsonify({"message": "Product not found."}), 404
        
        product['_id'] = str(product['_id'])
        return jsonify(product), 200
    except PyMongoError as e:
        return jsonify({"message": f"Database error: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"message": f"Invalid product ID format: {str(e)}"}), 400


@product_bp.route('/<string:product_id>', methods=['PUT'])
@token_required
@admin_required
def update_product(current_user, product_id):
    """Admin kosam product details update cheyadaniki route."""
    data = request.get_json()
    if not data:
        return jsonify({"message": "No data provided for update."}), 400
    
    # Immutable field _id ni remove cheyyadam
    data.pop('_id', None)
    
    try:
        result = db.products.update_one(
            {"_id": ObjectId(product_id)},
            {"$set": data}
        )
        if result.matched_count == 0:
            return jsonify({"message": "Product not found."}), 404
        
        return jsonify({"message": "Product updated successfully!"}), 200
    except PyMongoError as e:
        return jsonify({"message": f"Database error: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"message": f"An unexpected error occurred: {str(e)}"}), 500


@product_bp.route('/<string:product_id>', methods=['DELETE'])
@token_required
@admin_required
def delete_product(current_user, product_id):
    """Admin kosam product ni delete cheyadaniki route."""
    try:
        result = db.products.delete_one({"_id": ObjectId(product_id)})
        if result.deleted_count == 0:
            return jsonify({"message": "Product not found."}), 404
        
        return jsonify({"message": "Product deleted successfully!"}), 200
    except PyMongoError as e:
        return jsonify({"message": f"Database error: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"message": f"An unexpected error occurred: {str(e)}"}), 500
