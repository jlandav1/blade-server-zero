import time
from flask import current_app
from itsdangerous import URLSafeSerializer

def generate_activation_token(email, expiration_seconds=3600):  # Expires in 1 hour
    """Generate an account activation token containing user-related data, including the email and timestamp created."""
    serializer = URLSafeSerializer(current_app.config['TOKEN_VALIDATION_KEY'])
    timestamp = int(time.time()) + expiration_seconds
    data = {'email': email, 'timestamp': timestamp}
    serialized_activation_token = serializer.dumps(data)
    return serialized_activation_token

def verify_activation_token(token):
    """ Verifies the account activation token created at account, including the email and timestamp created."""
    serializer = URLSafeSerializer(current_app.config['TOKEN_VALIDATION_KEY'])
    try:
        data = serializer.loads(token)
        email = data['email']
        timestamp = data['timestamp']
        if timestamp < time.time():
            return False  # Token has expired
        return True  # Token is valid
    except Exception as e:
        return False  # Invalid token

def generate_token(user_id, user_role=None, issued_at=None, expiration_time=3600, issuer_id=None, use_context=None, permissions=None):
    """Generate a login token containing user-related data, including the role."""
    if issued_at is None:
        issued_at = int(time.time())  # Default to current time if not provided
    
    # Calculate expiration timestamp
    expiration_timestamp = issued_at + expiration_time
    
    # Prepare the token payload, including the issue time
    data = {
        'user_id': user_id,
        'user_role': user_role,
        'issued_at': issued_at,
        'expiration_time': expiration_timestamp,
        'issuer_id': issuer_id,
        'use_context': use_context,
        'permissions': permissions,
    }

    # Serialize the data
    serializer = URLSafeSerializer(current_app.config['TOKEN_VALIDATION_KEY'])
    serialized_token = serializer.dumps(data)

    return serialized_token

def verify_session_token(session_token):
    """Verify the login token and ensure it is valid, including the user's role."""
    serializer = URLSafeSerializer(current_app.config['TOKEN_VALIDATION_KEY'])
    try:
        # Deserialize the token
        data = serializer.loads(session_token)

        # Extract necessary fields - optional fields data.get fields: user_id, issued_at, use_context, permissions
        
        expiration_time = data.get('expiration_time')
        user_role = data.get('user_role')
        
        # Check if the token has expired
        if expiration_time < time.time():
            return False  # Token has expired

        # Verify that the user's role is 'user' - optional checks (e.g., issuer_id, permissions, etc.)
        if user_role != 'user':
            return False  # Invalid role

        return True  # Token is valid and role is 'user'
    except Exception as e:
        return False  # Token is invalid or expired
