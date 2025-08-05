def get_product_schema():
    return {
        "name": str,
        "image": str, 
        "price": float,
        "description": str,
        "category": str,
        "stock": int,
        "ratings": {
            "rate": float,
            "count": int
        }
    }
