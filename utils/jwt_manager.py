import jwt
import uuid
from functools import wraps
from models import BlacklistToken
from datetime import datetime, timezone
from flask import request, jsonify, redirect, url_for, make_response, current_app, session


class JWTBuilder:
    """
    A class to simplify JWT creation and decoding.
    """

    def __init__(self, secret_key):
        """
        Initializes the JWTBuilder with the secret key used for signing.
        Args:
            secret_key: The secret key used for signing the JWT (string).
        """
        self.secret_key = secret_key

    def convert_to_numeric_date(self, dt):
        """
        Converts a datetime object to a numeric date (seconds since the Unix epoch).
        
        :param dt: A datetime object in UTC timezone
        :return: Numeric date value (seconds since the Unix epoch)
        """
        if dt.tzinfo is None:
            raise ValueError("Datetime object must be timezone-aware.")
        return int(dt.timestamp())

    def get_expiration_time(self, expiration_time_in_seconds):
        """
        This function calculates the current numeric time and expiration numeric time based on provided expiration time in seconds.

        Args:
            expiration_time_in_seconds: The expiration time in seconds (integer).

        Returns:
            A tuple containing the current numeric time and expiration numeric time (seconds since Unix epoch).
        """
        if not isinstance(expiration_time_in_seconds, int):
            raise ValueError("Expiration time must be an integer number of seconds.")
        current_time = datetime.now(tz=timezone.utc)
        current_numeric_time = self.convert_to_numeric_date(current_time)
        expiration_numeric_time = current_numeric_time + expiration_time_in_seconds
        return current_numeric_time, expiration_numeric_time

    def create_jwt(self, user_id, user_name, expiration_time_in_seconds, issuer, audience):
        """
        Creates a JWT with user information, expiration time, and issuer.

        Args:
            user_id: The user's unique identifier (string).
            user_name: The user's name (string).
            expiration_time_in_seconds: The expiration time in seconds (integer).
            issuer: The issuer of the JWT (string).
            audience: The intended audience for the JWT (string or list of strings).

        Returns:
            A dictionary containing the encoded JWT string and the JWT header.
        """
        current_numeric_time, expiration_numeric_time = self.get_expiration_time(expiration_time_in_seconds)

        payload = {
            "sub": user_id,
            "name": user_name,
            "iat": current_numeric_time,  # Issued at time
            "exp": expiration_numeric_time,  # Expiration time
            "iss": issuer,
            "aud": audience  # Add audience claim to the payload
        }

        header = {
            "alg": "HS256",
            "typ": "JWT",
            "kid": str(uuid.uuid4())
        }

        encoded_jwt = jwt.encode(payload, self.secret_key, algorithm='HS256', headers=header)

        return {
            "encoded_jwt": encoded_jwt,
            "header": header
        }

    def decode_jwt(self, encoded_jwt):
        """
        Decodes a JWT.

        Args:
            encoded_jwt: The encoded JWT string.

        Returns:
            The decoded JWT payload.

        Raises:
            jwt.ExpiredSignatureError: If the token has expired.
            jwt.InvalidTokenError: If the token is invalid.
            jwt.InvalidAudienceError: If the audience claim is invalid.
        """
        try:
            decoded_jwt = jwt.decode(
                encoded_jwt, 
                self.secret_key, 
                algorithms=['HS256'], 
                options={"verify_aud": False} 
            )
            if decoded_jwt['aud'] not in current_app.config['ALLOWED_AUDIENCES']:
                raise jwt.InvalidAudienceError("Invalid audience.")
            return decoded_jwt
        except jwt.ExpiredSignatureError:
            raise jwt.ExpiredSignatureError("Token has expired.")
        except jwt.InvalidTokenError as e:
            raise jwt.InvalidTokenError(f"Invalid token: {str(e)}") 
        except jwt.InvalidAudienceError:
            raise jwt.InvalidAudienceError("Invalid audience.") 

def forward_to_protected_resource(user, redirect_destination, app):
    """
    Forwards the user to a protected resource after generating a JWT and setting a cookie.

    Args:
        user (object): The user object containing user ID and email.
        redirect_destination: The destination for redirection. 
            Can be:
                - A string (e.g., 'my_protected_resource')
                - A Flask blueprint function (e.g., user.create_user)
                - A view function (e.g., def home(): ...)

    Returns:
        A Flask response object with the redirect and cookie set.
    
    Example:
    @app.route('/login', methods=['POST'])
    def login():
    
    # ... login logic to authenticate the user ... 

    if user is not None:  # User authenticated successfully
        response = forward_to_protected_resource(user, 'user_dashboard', app)  # Pass app instance
        return response 
    else:
        flash('Invalid login credentials.')
        return redirect(url_for('user.login'))
    """

    jwt_builder = JWTBuilder(secret_key=current_app.config['SECRET_KEY'])
    jwt_response = jwt_builder.create_jwt(user_id=user.id, 
                                        user_name=user.email, 
                                        expiration_time_in_seconds=3600, 
                                        issuer=current_app.config['HOST'], 
                                        audience=current_app.config['ALLOWED_AUDIENCES'])
    encoded_jwt = jwt_response["encoded_jwt"]

    response = make_response(None)

    if isinstance(redirect_destination, str): 
        # If redirect_destination is a string (route name)
        response = make_response(redirect(url_for(redirect_destination)))
    elif callable(redirect_destination):
        # If redirect_destination is a function (view function or blueprint function)
        response = make_response(redirect(url_for(redirect_destination.__name__))) 
    else:
        raise ValueError("Invalid redirect_destination type. Must be a string, a function, or a blueprint function.")

    response.set_cookie('jwt', encoded_jwt) 
    return response

def jwt_required(f):
    """
    Decorator that ensures the request contains a valid JWT token.
    It decodes and verifies the JWT from the cookie before passing the request to the view function.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = None
        token = request.cookies.get('jwt')  # Get the token from the cookie

        if not token:
            return jsonify({"message": "Token is missing."}), 400

        # Create JWTBuilder instance
        jwt_builder = JWTBuilder(secret_key=current_app.config['SECRET_KEY'])

        # Decode and validate the token
        try:
            decoded_token = jwt_builder.decode_jwt(token)
            # Optionally, add decoded token to kwargs
            kwargs['decoded_token'] = decoded_token
        except jwt.ExpiredSignatureError:
            return jsonify({"message": "Token has expired."}), 401
        except jwt.InvalidTokenError:
            return jsonify({"message": "Invalid token."}), 401
        except jwt.InvalidAudienceError:
            return jsonify({"message": "Invalid audience."}), 401

        return f(*args, **kwargs)
    return decorated_function

def check_role(required_roles):
    """
    Decorator that checks if the current user has the required role(s).

    Args:
        required_roles (str or list): The required role(s) for accessing the decorated function.
            Can be a single string or a list of strings.

    Returns:
        The decorated function.
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if isinstance(required_roles, str):
                required_roles = [required_roles]

            if g.user['role'] not in required_roles:
                return jsonify({'message': 'Forbidden: Insufficient permissions.'}), 403
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def blacklist_jwt():
    """
    Blacklist the old JWT token if it exists.

    Assumes you are using Flask-Session and have a BlacklistToken model 
    (or a similar mechanism) to store blacklisted JWT IDs.
    """
    try:
        # Check if there's an old token in the session
        old_token = session.get('jwt') 

        if old_token:
            # Extract the JWT ID (jti) from the old token 
            # (Assuming your JWT payload includes a 'jti' claim)
            try:
                decoded_old_token = jwt.decode(old_token, app.config['SECRET_KEY'], algorithms=['HS256']) 
                old_jti = decoded_old_token['jti'] 
            except jwt.exceptions.InvalidTokenError:
                current_app.logger.warning("Invalid old JWT found in session.")
                old_jti = None

            if old_jti:
                # Blacklist the JWT ID
                BlacklistToken.add_to_blacklist(old_jti) 
                # Remove the old token from the session (clean up)
                session.pop('jwt', None) 
        else:
            current_app.logger.info("No old token found in the session.")
    
    except Exception as e:
        # Log any errors that occur during the process
        current_app.logger.error(f"Error blacklisting JWT: {str(e)}")
