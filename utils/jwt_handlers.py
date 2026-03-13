from models import BlacklistToken
from flask import redirect, url_for, flash
from flask_jwt_extended import unset_jwt_cookies

def expired_token_callback(jwt_header, jwt_payload):
    """Handle expired JWTs by blacklisting them."""
    # Get the JWT ID (JTI)
    jti = jwt_payload['jti']
    # Blacklist the expired token
    BlacklistToken.add_to_blacklist(jti)
    # Prepare the response (redirect to login page)
    response = redirect(url_for('user.login'))
    # Clear any existing JWT cookies
    unset_jwt_cookies(response)
    # Flash a warning message to the user
    flash('Your session has expired. Please log in again.', 'warning')
    # Return the response (redirect to login page)
    return response

# Callback for checking if token is in blacklist
def check_if_token_is_blacklisted(jwt_header, jwt_payload):
    """Check if the token is blacklisted."""
    jti = jwt_payload['jti']  # Get JWT ID from payload
    return BlacklistToken.is_token_blacklisted(jti)  # Return True if blacklisted, False if not
