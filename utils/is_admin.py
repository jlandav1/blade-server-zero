from flask_jwt_extended import get_jwt
from functools import wraps
from flask import jsonify

def is_admin_required():
    """ Helper function to check if the user has an 'admin' role in their JWT. """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            # Retrieve the claims from the current JWT token
            claims = get_jwt()  # This retrieves the entire JWT payload

            # Check if the 'role' claim exists and is 'admin'
            if claims.get("role") != "admin":
                return jsonify({"message": "You do not have permission to access this resource."}), 403

            # Proceed with the request if the user is an admin
            return fn(*args, **kwargs)

        return wrapper
    return decorator
