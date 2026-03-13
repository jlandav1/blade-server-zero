from flask import request, jsonify, current_app
from functools import wraps
import jwt

def require_jwt(func):
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if auth_header:
            try:
                token = auth_header.split(" ")[1]
                payload = jwt.decode(token, current_app.config['JWT_SECRET_KEY'], algorithms=["HS256"])
                # Here you might want to attach payload to the request object or g
                request.jwt_payload = payload
                return func(*args, **kwargs)
            except jwt.ExpiredSignatureError:
                return jsonify({"message": "Token has expired"}), 401
            except jwt.InvalidTokenError:
                return jsonify({"message": "Invalid token"}), 401
        else:
            return jsonify({"message": "Missing token"}), 401
    return wrapper

# If you want specific role checks:
def check_role(role):
    def decorator(f):
        @wraps(f)
        def wrapped(*args, **kwargs):
            payload = getattr(request, 'jwt_payload', None)
            if payload and payload.get('role') == role:
                return f(*args, **kwargs)
            else:
                return jsonify({"message": "Insufficient permissions"}), 403
        return wrapped
    return decorator