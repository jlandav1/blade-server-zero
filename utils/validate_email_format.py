from utils import EmailUtility

def validate_email_format(email):
    """ Validate email format and check for valid MX records. """
    try:
        EmailUtility.is_valid_email(email)  # Check if the email format is valid
        domain = email.split('@')[-1]
        if not EmailUtility.has_valid_mx_record(domain):  # Check for valid MX records
            raise EmailValidationError(f"No valid MX records found for domain: {domain}")
    except EmailValidationError as e:
        return str(e)  # Return error message if validation fails
    return None
