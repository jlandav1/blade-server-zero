import re
from wtforms.validators import DataRequired, Length, ValidationError


def validate_no_special_chars(form, field):
    """
    Validator to ensure a field contains only letters, numbers, and spaces.
    Raises ValidationError if any other characters are found.

    This validator is general and can be applied to any text-based field.
    """
    # This regex searches for the PRESENCE of any character that is NOT:
    # a letter (a-z, A-Z), a number (0-9), or a whitespace character (\s).
    if re.search(r'[^a-zA-Z0-9\s]', field.data):
        raise ValidationError('This field can only contain letters, numbers, and spaces.')

class PriceValidator:
    def __call__(self, form, field):
        try:
            # Convert to float to check if it's a valid number
            value = float(field.data)
            # Check if the number has exactly two decimal places
            if not field.data.endswith('.00') and not (field.data[-2] != '0' or field.data[-1] != '0'):
                raise ValidationError('Price must be a number with exactly two decimal places.')
        except ValueError:
            raise ValidationError('Invalid number format. Please enter a number with two decimal places.')
   
class FileSize:
    """
    Validator to check the size of an uploaded file.
    Works with Werkzeug FileStorage objects (common for Flask-WTF FileField).
    """
    def __init__(self, max_size_mb, message=None):
        self.max_size_bytes = max_size_mb * 1024 * 1024 # Convert MB to Bytes
        if not message:
            message = f'File size must not exceed {max_size_mb} MB.'
        self.message = message

    def __call__(self, form, field):
        if field.data: # Only validate if a file was actually uploaded
            if hasattr(field.data, 'seek') and hasattr(field.data, 'tell'):
                # For FileStorage objects, get size by seeking to end and telling position
                field.data.seek(0, 2)
                size = field.data.tell()
                field.data.seek(0) # Reset pointer to beginning for subsequent processing
            elif hasattr(field.data, 'get_size'): # Some other file-like objects might have this method
                size = field.data.get_size()
            else:
                # If it's not a recognizable file object, treat as invalid or skip
                size = 0 # Or raise a different error if it's not the expected type

            if size > self.max_size_bytes:
                raise ValidationError(self.message)
            
class PasswordStrength:
    """
    Validator to enforce password complexity rules.
    """
    def __init__(self, min_length=8, require_uppercase=True, require_lowercase=True,
                 require_digit=True, require_symbol=True, message=None):
        self.min_length = min_length
        self.require_uppercase = require_uppercase
        self.require_lowercase = require_lowercase
        self.require_digit = require_digit
        self.require_symbol = require_symbol
        self.default_message = (
            f"Password must be at least {self.min_length} characters long, "
            f"{'include uppercase letters, ' if require_uppercase else ''}"
            f"{'lowercase letters, ' if require_lowercase else ''}"
            f"{'numbers, ' if require_digit else ''}"
            f"{'and symbols.' if require_symbol else ''}"
        ).strip().rstrip(',') + '.' # Clean up trailing comma and ensure period
        self.message = message if message else self.default_message

    def __call__(self, form, field):
        password = field.data

        if len(password) < self.min_length:
            raise ValidationError(self.message)
        if self.require_uppercase and not re.search(r'[A-Z]', password):
            raise ValidationError(self.message)
        if self.require_lowercase and not re.search(r'[a-z]', password):
            raise ValidationError(self.message)
        if self.require_digit and not re.search(r'\d', password):
            raise ValidationError(self.message)
        # Using a broad set of common symbols
        if self.require_symbol and not re.search(r'[!@#$%^&*()_+={}\[\]:;"\'<>,.?/\\|`~-]', password):
            raise ValidationError(self.message)

class UniqueImageIdField:
    """
    Validator to check if a field's value already exists in the database.
    """
    def __init__(self, model, field, message=None):
        self.model = model # This will be ImageFileInformation
        self.field = field # This will be 'image_id'
        if not message:
            message = 'This value is already in use.'
        self.message = message

    def __call__(self, form, field_obj):
        value = field_obj.data

        existing_record = self.model.query.filter(getattr(self.model, self.field) == value).first()
        if hasattr(form, 'obj') and form.obj:
            if existing_record and existing_record.image.id == form.obj.id:
                 existing_record = None # It's the same image being edited, so it's still unique for this instance

        if existing_record:
            raise ValidationError(self.message)

class UniqueField:
    """
    Validator to check if a field's value already exists in the database.
    """
    def __init__(self, model, field, message=None):
        self.model = model
        self.field = field # The attribute name on the model (e.g., 'username', 'email')
        if not message:
            message = 'This value is already in use.'
        self.message = message

    def __call__(self, form, field_obj):
        # Get the value to check
        value = field_obj.data

        # Construct the query dynamically based on the model and field name
        # Example for SQLAlchemy:
        query = self.model.query.filter(getattr(self.model, self.field) == value)

        # If it's an edit form, exclude the current object being edited
        # Assumes the form has an 'obj' attribute holding the model instance
        if hasattr(form, 'obj') and form.obj and form.obj.id is not None:
            # Assuming 'id' is the primary key attribute name
            query = query.filter(self.model.id != form.obj.id)

        if query.first(): # If a record is found, it's not unique
            raise ValidationError(self.message)