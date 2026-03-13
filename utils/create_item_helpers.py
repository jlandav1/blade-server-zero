from models import Category, Subcategory
from wtforms.validators import ValidationError


class FileAllowed(object):
    """
    Custom validator for checking allowed file extensions.
    """
    def __init__(self, allowed_extensions, message=None):
        self.allowed_extensions = allowed_extensions
        self.message = message or 'File type not allowed. Allowed extensions are: {0}'.format(', '.join(allowed_extensions))

    def __call__(self, form, field):
        if field.data and not '.' in field.data.filename and \
           not field.data.filename.rsplit('.', 1)[1].lower() in self.allowed_extensions: 
            raise ValidationError(self.message)

def validate_price(form, field):
    """Validate that price is a positive number with two decimal places."""
    try:
        price = float(field.data)
        if price <= 0:
            raise ValueError("Price must be greater than 0.")
        # Get the number of decimal places using math.modf
        num_decimal_places = len(str(price).split(".")[1]) if "." in str(price) else 0
        if num_decimal_places != 2:
            raise ValueError("Price must have exactly two decimal places.")
    except ValueError:
        raise ValidationError("Price must be a valid number with two decimal places (e.g., 10.99).")

def validate_category_and_subcategory(form, field):
    """Ensure that the category and subcategory IDs exist in the database."""
    # Validate category_id
    category = Category.query.get(form.category_id.data)
    if category is None:
        raise ValidationError("Invalid category ID.")
    
    # Validate subcategory_id
    subcategory = Subcategory.query.get(form.subcategory_id.data)
    if subcategory is None:
        raise ValidationError("Invalid subcategory ID.")
    
def validate_quantity(form, field):
    """Validate that quantity is a positive integer."""
    if field.data is None or field.data == '':  # Check if data is None or empty string
        raise ValidationError("Quantity cannot be empty.")  # Optionally raise a validation error for empty fields
    
    try:
        quantity_in_stock = int(field.data)  # Convert the value to integer
        if quantity_in_stock <= 0:
            raise ValueError("Quantity must be greater than 0.")
    except ValueError:
        raise ValidationError("Quantity must be a valid integer.")
