def existing_user(email):
    """ Check if the email is already associated with another account. """
    from models import User
    user = User.find_by_email(email)
    if user:
        return True
    return False
