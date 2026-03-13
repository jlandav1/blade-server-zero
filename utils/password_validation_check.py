import re
from wtforms import ValidationError

class PasswordStrengthValidator:
    def __init__(self, message=None):
        self.message = message or "Password does not meet strength requirements."

    def __call__(self, form, field):
        if not password_check(field.data):
            raise ValidationError(self.message)
        

def password_check(password: str) -> bool:
    """
    Validates the given password against the following criteria:
    - At least 6 characters long.
    - Contains at least one uppercase letter (A-Z).
    - Contains at least one special character (e.g., !, @, #, $, %, etc.).

    Args:
        password (str): The password string to validate.

    Returns:
        bool: True if the password meets the criteria, False otherwise.
    """
    
    # Check if the password is at least 6 characters long
    if len(password) < 6:
        return False

    # Check if the password contains at least one uppercase letter
    if not re.search(r'[A-Z]', password):
        return False

    # Check if the password contains at least one special character
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return False

    # If all checks pass, return True
    return True

