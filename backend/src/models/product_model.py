# server/src/models/product_model.py
# Ee file lo products schema ni define chestam.

def get_product_schema():
    """
    Returns the schema for a product document.
    Deenini manam product validation kosam use cheyyochu.
    """
    return {
        "name": str,
        "image": str,  # Image URL ni store cheyyadaniki.
        "price": float,
        "description": str,
        "category": str,
        "stock": int,
        "ratings": {
            "rate": float,
            "count": int
        }
    }
