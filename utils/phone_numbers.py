from wtforms.validators import ValidationError
import re

# Custom Jinja2 filter for phone number formatting
def phone_format(value):
    if not value:
        return ""
    # Ensure the value is a string and has 10 digits
    value = str(value).strip()
    if len(value) == 10:
        return f"({value[:3]}) {value[3:6]}-{value[6:]}"
    return value  # Return as-is if not 10 digits

def has_minimum_digits(min_digits=10):
    def _validator(form, field):
        digits = re.findall(r'\d', field.data or '')
        if len(digits) < min_digits:
            raise ValidationError(f'Phone number must contain at least {min_digits} digits.')
    return _validator
