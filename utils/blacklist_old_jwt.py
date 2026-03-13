from flask_jwt_extended import get_jwt
from flask import session, current_app



def blacklist_old_jwt():
    """
    Blacklist the old JWT token if it exists.
    """
    from models import BlacklistToken
    
    try:
        # Check if there's an old token in the session
        old_token = session.get('access_token_cookie')
        
        if old_token:
            # Attempt to get the full JWT from the request
            old_jwt = get_jwt()  # This should extract the JWT from the request if available
            
            if old_jwt and 'jti' in old_jwt:
                # Extract the JWT ID (jti) and blacklist it
                old_jti = old_jwt['jti']
                BlacklistToken.add_to_blacklist(old_jti)
                # Remove the old token from the session (clean up)
                session.pop('access_token_cookie', None)
            else:
                current_app.logger.error("JWT is missing or invalid in the request.")
        else:
            current_app.logger.info("No old token found in the session.")
    
    except Exception as e:
        # Log any errors that occur during the process
        current_app.logger.error(f"Error blacklisting JWT: {str(e)}")


