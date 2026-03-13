from utils import check_password

def verify_user_in_database(email, password):
    """
    Verify if the user exists in the database and if the password is correct.
    """
    from models import User

    user = User.find_by_email(email)
    if user and check_password(password, user.password_hash, user.salt):
        return user
    return None

