from flask_jwt_extended import create_access_token 

def generate_fresh_jwt(user):
    """
    Generate a new JWT token for the user.
    """
    token = create_access_token(identity=user.email, additional_claims={"role": user.role})
    return token
