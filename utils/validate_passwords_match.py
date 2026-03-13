
from wtforms import ValidationError

class ConfirmPasswordValidator:
    def __init__(self, password_field_name, message=None):
        """
        Initialize the validator.
        
        :param password_field_name: Name of the password field to compare with.
        :param message: Custom error message if passwords do not match.
        """
        self.password_field_name = password_field_name
        self.message = message or "Passwords do not match."

    def __call__(self, form, field):
        """
        Validate that the password confirmation matches the password.
        
        :param form: The form object
        :param field: The field to validate (password confirmation field)
        """
        password = form._fields.get(self.password_field_name)
        if password.data != field.data:
            raise ValidationError(self.message)

def confirm_passwords_match(password, password_confirmation):
    """ Validate if passwords match. """
    if password != password_confirmation:
        return "Passwords do not match."
    return None