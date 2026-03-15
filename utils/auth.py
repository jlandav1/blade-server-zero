import jwt
import json
import secrets
from models import User
from functools import lru_cache
from flask import flash, session, abort, redirect, url_for, request, current_app, render_template, jsonify
from flask_jwt_extended import jwt_required, get_jwt, verify_jwt_in_request, get_jwt_identity
from utils import generate_activation_token, create_account_verification_email, EmailUtility
from proj_routes import relativepath_templates_childviewsformresponseregistrationconfirmationhtml, relativepath_static_imagesmylogopng, relativepath_templates_childviewsformsverificationtokenrenewhtml



def determine_if_the_user_is_admin_from_token():
    # Get the current user's JWT claims (this is equivalent to decoding the token)
    claims = get_jwt()  # This gives you the full JWT payload (claims)
    
    # Access specific claims like 'roles'
    user_roles = claims.get("roles", [])

    # Check if "admin" exists in the list of roles and return boolean
    if "admin" in user_roles:
        is_admin = True
    else:
        is_admin = False

    # Return the result as JSON
    return {"is_admin": is_admin}  # Just return the dictionary, not jsonify yet
  
def roles_required(roles):
        
    """
    Custom decorator to enforce role-based access control.
    This decorator checks if the user has at least one of the required roles.
    
    Note: You need to provide endpoint name in the route definition 
    [e.g., endpoint='/create-new-user' --- in --- @blp.route('/create_user', methods=[], endpoint='/create-new-user')]
    given @roles_required decorator wraps the function in a way that could lead to multiple routes sharing the same endpoint name, resulting in the AssertionError
    
    """

    def decorator(fn):
        @jwt_required()
        def wrapper(*args, **kwargs):

            # Get full JWT claims
            claims = get_jwt()  # Retrieve all claims from the JWT

            # Get roles from JWT claims
            user_roles = claims.get("roles", [])  # Access 'roles' from claims

            # Check if the user has at least one of the required roles
            if not any(role in user_roles for role in roles):
                return jsonify({"msg": "Access forbidden: insufficient permissions"}), 403

            return fn(*args, **kwargs)
        wrapper.__name__ = fn.__name__  # Preserve original function name avoid assertion error for routing name conflicts
        return wrapper
    return decorator

def handle_inactive_account(user, email, form):
    activation_token = generate_activation_token(email, expiration_seconds=3600)
    user.update(user, activation_token=activation_token)  # Assuming update method can update itself
    first_name = user.first_name
    app_name = current_app.config['APP_NAME']
    subject = f'Verify your email address for {app_name}'
    verification_link = f"""http://{current_app.config['APP_DOMAIN']}/user/verify/{activation_token}"""
    plain_message = f"Hello {first_name}, please visit {verification_link} to verify your email address and complete your signup for a {app_name} user account."
    html_message = create_account_verification_email(first_name, activation_token)  

    try:
        EmailUtility.send_email(
            recipient_email=email,
            subject=subject,
            message=plain_message,
            html_message=html_message,
            inline_logo_path=relativepath_static_imagesmylogopng)
        session.pop('_flashes', None)
        return render_template(relativepath_templates_childviewsformresponseregistrationconfirmationhtml, user_first_name=user.first_name, app_name=app_name)
    except Exception as e:
        current_app.logger.error(f"Failed to send verification email: {str(e)}")
        flash('An unexpected error occurred while sending the email.', 'error')
        return render_template(relativepath_templates_childviewsformsverificationtokenrenewhtml, form=form)
    
def get_user_email_from_jwt_cookie():
    access_token_cookie = request.cookies.get('access_token_cookie')
    if access_token_cookie:
        try:
            # Decode and verify the JWT
            decoded_token = jwt.decode(
                access_token_cookie,
                current_app.config['JWT_SECRET_KEY'],  # Replace with your secret key
                algorithms=['HS256']  # Replace with your algorithm
            )
            return decoded_token.get('sub') #Returns the sub claim.
        except jwt.ExpiredSignatureError:
            current_app.logger.warning("JWT Expired")
            return None
        except jwt.InvalidTokenError:
            current_app.logger.warning("Invalid JWT")
            return None
        except KeyError:
            current_app.logger.warning("Sub claim not found in JWT")
            return None
    return None

def verify_logged_in_and_active_user():
    """Verify that the user is logged in and has an active account."""

    # Lazy import User model to avoid circular import issues
    from models import User

    user_email = get_user_email_from_jwt_cookie()

    if not user_email:
        return redirect(url_for('user.login'))  # Redirect if no identity found

    user = User.find_by_email(user_email)  # Fetch user by email

    if not user:
        flash('User not found.', 'danger')
        return redirect(url_for('user.login'))  # Redirect to login if user not found

    if user.account_status != 'active':
        flash('User account inactive. Please provide different account details or re-register.', 'danger')
        return redirect(url_for('user.register')) # Redirect to token renew

    return user  # Return user object if valid and active

def verify_admin_logged_in_and_active():
    """Verify that the user is logged in, active, and an admin. Returns email on success, redirect on failure."""

    # Lazy import User model to avoid circular import issues
    from models import User

    user_email = get_user_email_from_jwt_cookie()

    if not user_email:
        flash('Authentication required.', 'danger')
        return redirect(url_for('user.login'))  # Redirect if no identity found

    user = User.find_by_email(user_email)  # Fetch user by email

    if not user:
        flash('User not found.', 'danger')
        return redirect(url_for('user.login'))  # Redirect to login if user not found

    user_role = user.role
    if user_role != 'admin':
        flash('You do not have access to this resource', 'danger')
        return redirect(url_for('home'))

    if user.account_status != 'active':
        flash('User account inactive. Please provide different account details or re-register.', 'danger')
        return redirect(url_for('user.register'))  # Redirect to register

    return user_email

def eligible_to_register():
    """Check if a user is eligible to register (not logged in or not an active user)."""
    try:
        verify_jwt_in_request(optional=True)  # This will not throw an error if no token is present
        current_user_email = get_jwt_identity()
    except RuntimeError:
        current_user_email = None  # If no token or token is invalid

    if current_user_email is None:
        return True

    user = User.find_by_email(current_user_email)  # Fetch user by email

    if not user:
        return True  # User not found in database, eligible for registration

    # Check if user's account status is not 'active'
    if user.account_status != 'active':
        flash('Your account still needs to be verified. Please click the link in your email or resend the verification link.', 'warning')
        return redirect(url_for('user.login'))  # Redirect to login if account is inactive

    # If user is active and logged in, they are not eligible to register
    flash('You are already logged in. Please log out if you wish to register for a new account.', 'info')
    return redirect(url_for('home'))  # Redirect to a dashboard or profile page

def eligible_to_login():
    """Check if a user is eligible to login (not logged in or not an active user).
    
    Returns:
        tuple: A tuple containing:
            - bool: True if user is eligible to login, False otherwise.
            - str: Message describing the status or action needed.
    """
    current_app.logger.error("Checking if user is eligible to login")
    try:
        # Attempt to verify JWT in the request
        current_app.logger.error("Attempting to verify JWT in request...")
        current_app.logger.error(f"Authorization Header: {request.headers.get('Authorization')}")
        verify_jwt_in_request(optional=True)  # This will not throw an error if no token is present
        current_user_email = get_jwt_identity()  # Get the identity (e.g., email) from the JWT
        current_app.logger.error(f"JWT Identity retrieved and current user email is: {current_user_email}")
    except RuntimeError:
        current_user_email = None  # If no token or invalid token
        current_app.logger.error("JWT Identity is None (no valid token or token has expired)")

    if current_user_email:
        current_app.logger.error(f"JWT Identity retrieved: {current_user_email}")
    else:
        current_app.logger.error("JWT Identity is None (no valid token or token has expired)")

    # Fetch user by email if JWT token is valid
    user = User.find_by_email(current_user_email)

    if not user:
        current_app.logger.error(f"User with email {current_user_email} not found in database.")
        return True, "User not found, eligible to register or login."

    # Check if user's account status is 'active'
    if user.account_status != 'active':
        return False, "Account needs verification. Please check your email."

    # If user is active and logged in, they are not eligible to register
    return False, "User is already logged in."

def get_authenticated_user():
    user_email = verify_jwt_token()
    if not user_email:
        return None

    user = User.find_by_email(user_email)
    if not user:
        flash('User not found', 'error')
        return None

    return user

def verify_jwt_token():
    """Manually verify JWT from access_token_cookie and return user email."""
    cookies = request.cookies
    token = cookies.get('access_token_cookie')
    if not token:
        return None
    try:
        # Decode and verify the JWT
        secret_key = current_app.config['JWT_SECRET_KEY']
        payload = jwt.decode(token, secret_key, algorithms=['HS256'])
        return payload.get('sub')
    except jwt.ExpiredSignatureError:
        flash('Session expired. Please log in again.', 'error')
        return None
    except jwt.InvalidTokenError:
        flash('Invalid token. Please log in again.', 'error')
        return None

# Utility: Manual CSRF validation



def generate_csrf_token():
    """Generate a random CSRF token."""
    return secrets.token_hex(25)

def validate_csrf(route=None, logger=None):
    """
    Validate the CSRF token by comparing header and session tokens.
    
    Args:
        route: Optional route identifier (defaults to request.endpoint if None) for logging context.
        logger: Optional logger instance (defaults to current_app.logger if None).
        
    Raises:
        abort: 403 if CSRF tokens mismatch.
    """
    logger = logger or current_app.logger
    route = route or getattr(request, 'endpoint', 'unknown_route')  # Default to endpoint or 'unknown_route'

    header_token = request.headers.get("X-CSRFToken")
    session_token = session.get("csrf_token")

    logger.info(f"Recieved from route: ({route})")
    logger.info(f"HEADER --- entering validation: {header_token}")
    logger.info(f"SESSION --- entering validation: {session_token}\n\n")

    if header_token != session_token:
        logger.error(f"CSRF token mismatch for route ({route})")
        abort(403, description="CSRF token mismatch")

def process_mfa_request(route=None, logger=None):
    """
    Process an MFA verification request, validating CSRF and ensuring JSON input.
    
    Args:
        route: Optional route identifier (defaults to request.endpoint if None).
        logger: Optional logger instance (defaults to current_app.logger if None).
        
    Returns:
        tuple: (success: bool, data_or_response: dict or str) 
              - (True, data) if successful, where data is the parsed JSON.
              - (False, response) if failed, where response is a jsonify dict.
              
    Raises:
        Exception: If validation or parsing fails unexpectedly.
    """
    logger = logger or current_app.logger
    route = route or request.endpoint  # Default to current endpoint if not provided

    # Log CSRF tokens from different sources with route
    token_from_cookie = request.cookies.get("csrf_token")
    logger.info(f'Route function: ({route})')
    logger.info(f'COOKIE --- on arrival: {token_from_cookie}')
    logger.info(f"SESSION --- on arrival: {session.get('csrf_token')}")
    logger.info(f"HEADER --- on arrival: {request.headers.get('X-CSRFToken')}\n\n")

    # Validate CSRF
    validate_csrf()

    # Check if request is JSON
    if not request.is_json:
        logger.error('Request must be JSON for MFA verification.')
        return False, jsonify({'success': False, 'message': 'Request must be JSON'}), 400

    # Parse JSON data
    data = request.get_json()
    return True, data

def attach_csrf_token(response):
    new_token = generate_csrf_token()
    response.set_cookie('csrf_token', new_token, httponly=False, samesite='Lax')
    response_data = response.get_json()
    response_data['new_csrf_token'] = new_token
    response.set_data(json.dumps(response_data))
    return response

def refresh_token_and_log(route=None):
    """
    Refresh the CSRF token, update the session, and log the action.
    
    Args:
        route: Optional route identifier (defaults to request.endpoint if None) for logging context.
        
    Returns:
        tuple: (success: bool, result: str or jsonify) 
              - (True, new_token) if successful, where new_token is the refreshed CSRF token.
              - (False, jsonify_response) if failed, with an error message and 400 status.
    """
    route = route or getattr(request, 'endpoint', 'unknown_route')  # Default to endpoint or 'unknown_route'

    try:
        # Generate a new CSRF token
        refreshed_token = generate_csrf_token()  # Assumes this function is defined (e.g., from Flask-WTF)
        session['csrf_token'] = refreshed_token
        current_app.logger.info(f'SESSION --- new csrf token passed from ({route}): {refreshed_token}\n')
        return True, refreshed_token

    except Exception as e:
        current_app.logger.error(f'Failed to refresh CSRF token for route ({route}): {e}', exc_info=True)
        return False, (jsonify({'success': False, 'message': 'Failed to refresh CSRF token.'}), 400)


