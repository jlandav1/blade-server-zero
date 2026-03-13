

class EmailValidationError(Exception):
    """Raised when email validation fails."""
    def __init__(self, message="Email validation failed", email=None, error_code=None):
        """
        Initialize EmailValidationError with optional email and error code.
        
        Args:
            message (str): The error message (default: "Email validation failed").
            email (str, optional): The email address that failed validation.
            error_code (str, optional): A specific code for the error (e.g., "INVALID_FORMAT", "NO_MX_RECORD").
        """
        self.email = email
        self.error_code = error_code
        # Construct detailed message
        full_message = message
        if email:
            full_message += f" for email: {email}"
        if error_code:
            full_message += f" (Error code: {error_code})"
        super().__init__(full_message)
        self.message = full_message

    def to_dict(self):
        """Convert the exception to a dictionary for API responses or logging."""
        return {
            "error_type": self.__class__.__name__,
            "message": self.message,
            "email": self.email,
            "error_code": self.error_code
        }

class ConfigurationError(Exception):
    """Raised when required configuration is missing."""
    def __init__(self, message="Missing required configuration", missing_keys=None):
        """
        Initialize ConfigurationError with optional missing configuration keys.
        
        Args:
            message (str): The error message (default: "Missing required configuration").
            missing_keys (list, optional): List of configuration keys that are missing.
        """
        self.missing_keys = missing_keys or []
        # Construct detailed message
        full_message = message
        if missing_keys:
            full_message += f". Missing keys: {', '.join(missing_keys)}"
        super().__init__(full_message)
        self.message = full_message

    def to_dict(self):
        """Convert the exception to a dictionary for API responses or logging."""
        return {
            "error_type": self.__class__.__name__,
            "message": self.message,
            "missing_keys": self.missing_keys
        }

class EmailSendError(Exception):
    """Raised when sending an email fails."""
    def __init__(self, message="Failed to send email", recipient=None, smtp_error=None):
        """
        Initialize EmailSendError with optional recipient and SMTP error details.
        
        Args:
            message (str): The error message (default: "Failed to send email").
            recipient (str, optional): The recipient email address.
            smtp_error (Exception, optional): The underlying SMTP exception, if applicable.
        """
        self.recipient = recipient
        self.smtp_error = smtp_error
        # Construct detailed message
        full_message = message
        if recipient:
            full_message += f" to recipient: {recipient}"
        if smtp_error:
            full_message += f" (SMTP error: {str(smtp_error)})"
        super().__init__(full_message)
        self.message = full_message

    def to_dict(self):
        """Convert the exception to a dictionary for API responses or logging."""
        return {
            "error_type": self.__class__.__name__,
            "message": self.message,
            "recipient": self.recipient,
            "smtp_error": str(self.smtp_error) if self.smtp_error else None
        }