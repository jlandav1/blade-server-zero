import re
import os
import ssl
import smtplib
import logging
import dns.resolver
from flask import current_app
from wtforms.validators import Email, ValidationError
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from utils.exceptions import EmailValidationError, ConfigurationError, EmailSendError


# Set up logging
logger = logging.getLogger(__name__)


class CustomEmailValidator(Email):
    def __call__(self, form, field):
        # First, run the base Email validator
        super().__call__(form, field)

        email = field.data
        try:
            EmailUtility.validate_email(email)
        except EmailValidationError as e:
            raise ValidationError(str(e))
        except Exception as e:
            logger.error(f"Unexpected error during email validation: {str(e)}")
            raise ValidationError("An unexpected error occurred while validating the email.")
        
class EmailValidationError(Exception):
    """Custom exception for email validation errors."""
    pass


class EmailUtility:
    # Define domains you want to explicitly disallow

    BLOCKED_LIST = [
        'ericjonesmyemail@gmail.com',
        "malicious.domain", # Blocking entire domain
        "baduser@another.net",
        "tempmail.com",     # Common for disposable email services
        "spam.net"
    ]
        
    DISALLOWED_DOMAINS = {
        # Gmail misspellings
        'gmail.co', 'gmal.com', 'gmial.com', 'gmaill.com', 'gmai.com', 'gamil.com',
        'gnail.com', 'gmsil.com', 'gmaik.com', 'gmail.con', 'gmail.cmo', 'gmail.cm',
        'g-mail.com', 'ggmail.com', 'gmmail.com', 'gmail.org', 'gmail.net',

        # Yahoo misspellings
        'yaho.com', 'yahooo.com', 'yhaoo.com', 'yahho.com', 'yaoo.com', 'yahool.com',
        'yahoo.cm', 'yahoo.co', 'yahoo.con', 'yagoo.com', 'yah00.com', 'yahooo.cm',
        'yahoo.org', 'yahoo.net',

        # Hotmail/Outlook misspellings
        'hotmal.com', 'hotmail.co', 'hotmaill.com', 'hotmai.com', 'hotmial.com',
        'hotnail.com', 'hotmsil.com', 'hotmail.cm', 'hotmail.con', 'hotmaik.com',
        'outllook.com', 'outlok.com', 'outlookk.com', 'outloook.com', 'outloock.com',
        'outlook.co', 'outlook.cm', 'outlook.con', 'outl00k.com', '0utlook.com',

        # AOL misspellings
        'aoll.com', 'ao1.com', 'a0l.com', 'aol.cm', 'aol.co', 'aol.con', 'aolcom.com',
        'aol.org', 'aol.net',

        # iCloud misspellings
        'iclod.com', 'icould.com', 'icloud.co', 'icloud.cm', 'icloud.con', 'icluod.com',
        'icloudcom.com', 'icl0ud.com', '1cloud.com',

        # ProtonMail misspellings
        'protonmal.com', 'protonmail.co', 'protonmail.cm', 'protonmaill.com',
        'protnmail.com', 'protonmai.com', 'protonmail.con', 'prontonmail.com',

        # Common disposable/temporary email domains (optional, for stricter validation)
        'mailinator.com', 'tempmail.com', '10minutemail.com', 'guerrillamail.com',
        'disposabl.email', 'throwawaymail.com', 'yopmail.com', 'trashmail.com',
        'getnada.com', 'sharklasers.com',

        # Generic or suspicious typos
        'gmx.co', 'gmx.cm', 'zoho.co', 'zoho.cm', 'inbox.co', 'inbox.cm',
        'email.com', 'eamil.com', 'emial.com', 'mail.cm', 'mail.co',
    }

    @staticmethod
    def is_valid_email(email):
        """Validate email format using a regular expression."""
        regex = r"^[a-z0-9!#$%&'*+/=?^_`{|}~-]+(?:\.[a-z0-9!#$%&'*+/=?^_`{|}~-]+)*@" \
                r"(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z]{2,}$"
        return re.match(regex, email, re.IGNORECASE) is not None

    @staticmethod
    def has_valid_mx_record(domain):
        """Check if the domain has valid MX records."""
        try:
            records = dns.resolver.resolve(domain, 'MX')
            return len(records) > 0
        except Exception as e:
            logger.error("Error checking MX records for domain %s: %s", domain, str(e))
            return False

    @classmethod
    def validate_email(cls, email):
        """Run full validation: format, disallowed domain, and MX record."""
        if not cls.is_valid_email(email):
            raise EmailValidationError("Email format is invalid.")
        
        domain = email.split('@')[-1].lower()
        if domain in cls.DISALLOWED_DOMAINS:
            raise EmailValidationError(f"Email domain '{domain}' is not allowed. Did you mean '.com'?")
        
        if not cls.has_valid_mx_record(domain):
            raise EmailValidationError(f"No valid MX records found for domain: {domain}")


    # OLD
    # @classmethod
    # def send_email(cls, recipient_email, subject, message):
    #     """Send an email to the specified recipient."""
    #     server = None  # Initialize server

    #     # Validate the email format
    #     if not cls.is_valid_email(recipient_email):
    #         raise EmailValidationError(f"Invalid email format: {recipient_email}")

    #     # Extract domain from email for MX record check
    #     domain = recipient_email.split('@')[-1]
    #     if not cls.has_valid_mx_record(domain):
    #         raise EmailValidationError(f"No valid MX records found for domain: {domain}")

    #     try:
    #         smtp_server_host = current_app.config['SMTP_SERVER_HOST']
    #         smtp_port = current_app.config['SMTP_PORT']
    #         sender_email = current_app.config['SMTP_SENDER_EMAIL']
    #         sender_password = current_app.config['SMTP_SENDER_PASSWORD']

    #         # Establishing a secure connection to the SMTP server
    #         server = smtplib.SMTP(smtp_server_host, smtp_port)
    #         server.starttls()  # TLS encryption enabled

    #         # Logging in with sender's credentials
    #         server.login(sender_email, sender_password)

    #         # Constructing the email message
    #         email_message = f'Subject: {subject}\n\n{message}'

    #         # Sending the email
    #         server.sendmail(sender_email, recipient_email, email_message)
    #         logger.info("Email sent successfully to %s!", recipient_email)

    #     except smtplib.SMTPException as e:
    #         logger.error("An error occurred while sending the email: %s", str(e))
    #         raise  # Optionally re-raise the exception to handle it upstream
    #     except EmailValidationError as e:
    #         logger.error(str(e))
    #         raise  # Re-raise to propagate the error
    #     except Exception as e:
    #         logger.error("An unexpected error occurred: %s", str(e))
    #         raise  # Re-raise to propagate the error
    #     finally:
    #         # Closing the connection to the SMTP server
    #         if server is not None:
    #             try:
    #                 server.quit()
    #             except Exception as e:
    #                 logger.error("Error while closing the SMTP server connection: %s", str(e))

    # @classmethod
    # def send_email(cls, recipient_email, subject, message, html_message=None, inline_logo_path=None):
    #     """Send a plain text and HTML email with optional inline logo image."""
    #     server = None

    #     if not cls.is_valid_email(recipient_email):
    #         raise EmailValidationError(f"Invalid email format: {recipient_email}")
        
    #     domain = recipient_email.split('@')[-1]
    #     if not cls.has_valid_mx_record(domain):
    #         raise EmailValidationError(f"No valid MX records found for domain: {domain}")

    #     try:
    #         smtp_server_host = current_app.config['SMTP_SERVER_HOST']
    #         smtp_port = current_app.config['SMTP_PORT']
    #         sender_email = current_app.config['SMTP_SENDER_EMAIL']
    #         sender_password = current_app.config['SMTP_SENDER_PASSWORD']

    #         server = smtplib.SMTP(smtp_server_host, smtp_port)
    #         server.starttls()
    #         server.login(sender_email, sender_password)

    #         # Construct message
    #         msg_root = MIMEMultipart("related")
    #         msg_root["Subject"] = subject
    #         msg_root["From"] = sender_email
    #         msg_root["To"] = recipient_email

    #         msg_alternative = MIMEMultipart("alternative")
    #         msg_root.attach(msg_alternative)

    #         # Plain text version
    #         msg_alternative.attach(MIMEText(message, "plain"))

    #         # HTML version
    #         if html_message:
    #             msg_alternative.attach(MIMEText(html_message, "html"))

    #         # Attach logo inline if provided
    #         if inline_logo_path and os.path.exists(inline_logo_path):
    #             with open(inline_logo_path, "rb") as img_file:
    #                 logo = MIMEImage(img_file.read())
    #                 logo.add_header("Content-ID", "<logo>")
    #                 logo.add_header("Content-Disposition", "inline", filename=os.path.basename(inline_logo_path))
    #                 msg_root.attach(logo)

    #         # Send
    #         server.sendmail(sender_email, recipient_email, msg_root.as_string())
    #         logger.info("Email with logo sent successfully to %s!", recipient_email)

    #     except Exception as e:
    #         logger.error("Error sending email: %s", str(e))
    #         raise
    #     finally:
    #         if server:
    #             try:
    #                 server.quit()
    #             except Exception as e:
    #                 logger.error("Error closing SMTP server connection: %s", str(e))

    @classmethod
    def send_email(cls, recipient_email, subject, message, html_message=None, inline_logo_path=None, bcc_emails=None):
        """Send a plain text and HTML email with optional inline logo image embedded in HTML."""
        server = None

        # Validate email format and MX records
        if not cls.is_valid_email(recipient_email):
            raise EmailValidationError(f"Invalid email format: {recipient_email}")
        
        domain = recipient_email.split('@')[-1]
        if not cls.has_valid_mx_record(domain):
            raise EmailValidationError(f"No valid MX records found for domain: {domain}")

        # Validate BCC emails if provided
        if bcc_emails:
            if not isinstance(bcc_emails, list):
                raise EmailValidationError("BCC emails must be provided as a list")
            for bcc in bcc_emails:
                if not cls.is_valid_email(bcc):
                    raise EmailValidationError(f"Invalid BCC email format: {bcc}")

        try:
            # Load SMTP configuration from environment or app config
            smtp_server_host = current_app.config.get('SMTP_SERVER_HOST', os.getenv('SMTP_SERVER_HOST'))
            smtp_port = current_app.config.get('SMTP_PORT', os.getenv('SMTP_PORT', 587))
            sender_email = current_app.config.get('SMTP_SENDER_EMAIL', os.getenv('SMTP_SENDER_EMAIL'))
            sender_password = current_app.config.get('SMTP_SENDER_PASSWORD', os.getenv('SMTP_SENDER_PASSWORD'))

            if not all([smtp_server_host, smtp_port, sender_email, sender_password]):
                raise ConfigurationError("Missing required SMTP configuration")

            # Initialize SMTP connection
            server = smtplib.SMTP(smtp_server_host, smtp_port, timeout=10)
            server.starttls(context=ssl.create_default_context())
            server.login(sender_email, sender_password)

            # Construct message
            msg_root = MIMEMultipart("related")
            msg_root["Subject"] = subject
            msg_root["From"] = sender_email
            msg_root["To"] = recipient_email
            if bcc_emails:
                msg_root["Bcc"] = ", ".join(bcc_emails)

            msg_alternative = MIMEMultipart("alternative")
            msg_root.attach(msg_alternative)

            # Plain text version
            msg_alternative.attach(MIMEText(message, "plain", "utf-8"))

            # HTML version with inline logo
            if html_message and inline_logo_path and os.path.exists(inline_logo_path):
                # Only embed logo if it's referenced in the HTML or needs to be added
                logo_needed = '<img src="cid:logo"' in html_message or '</body>' in html_message
                if logo_needed:
                    # Append logo before </body> if not already included
                    if '<img src="cid:logo"' not in html_message and '</body>' in html_message:
                        html_message = html_message.replace(
                            '</body>', 
                            '<img src="cid:logo" alt="Logo" style="max-width:100px;height:auto;display:block;"></body>'
                        )
                    msg_alternative.attach(MIMEText(html_message, "html", "utf-8"))

                    # Embed logo inline
                    try:
                        with open(inline_logo_path, "rb") as img_file:
                            logo = MIMEImage(img_file.read(), name=os.path.basename(inline_logo_path))
                            logo.add_header("Content-ID", "<logo>")
                            msg_root.attach(logo)
                    except Exception as e:
                        logger.warning("Failed to embed logo: %s", str(e))
                else:
                    # Attach HTML without embedding pattern matching
                    msg_alternative.attach(MIMEText(html_message, "html", "utf-8"))
            elif html_message:
                # Attach HTML without logo
                msg_alternative.attach(MIMEText(html_message, "html", "utf-8"))

            # Send email
            recipients = [recipient_email] + (bcc_emails or [])
            server.sendmail(sender_email, recipients, msg_root.as_string())
            logger.info("Email sent successfully to %s with BCC: %s", recipient_email, bcc_emails or "None")

        except smtplib.SMTPAuthenticationError:
            logger.error("SMTP authentication failed for %s", sender_email)
            raise EmailSendError("Authentication failed")
        except smtplib.SMTPException as e:
            logger.error("SMTP error while sending email to %s: %s", recipient_email, str(e))
            raise EmailSendError(f"Failed to send email: {str(e)}")
        except Exception as e:
            logger.error("Unexpected error sending email to %s: %s", recipient_email, str(e))
            raise EmailSendError(f"Unexpected error: {str(e)}")
        finally:
            if server:
                try:
                    server.quit()
                except Exception as e:
                    logger.warning("Error closing SMTP server connection: %s", str(e))

# Example Usage

# Example 1: Send plain text email

# EmailService.send_email(
#     recipient_email="recipient@example.com",
#     subject="Welcome!",
#     message="Hello, welcome to our service!"
# )
# print("Plain text email sent successfully")

# # Example 2: Send HTML email with inline logo
# html_content = """
# <html>
#     <body>
#         <h1>Welcome to Our Service</h1>
#         <p>This is an HTML email with an inline logo.</p>
#     </body>
# </html>
# """
# EmailService.send_email(
#     recipient_email="recipient@example.com",
#     subject="Welcome with Logo!",
#     message="Hello, welcome to our service!",
#     html_message=html_content,
#     inline_logo_path="path/to/logo.png"  # Ensure this file exists
# )
# print("HTML email with logo sent successfully")

# # Example 3: Send email with BCC
# EmailService.send_email(
#     recipient_email="recipient@example.com",
#     subject="Newsletter",
#     message="Here is our latest newsletter!",
#     bcc_emails=["bcc1@example.com", "bcc2@example.com"]
# )
# print("Email with BCC sent successfully")

# # Example 4: Trigger validation error
# EmailService.send_email(
#     recipient_email="invalid-email",
#     subject="Test",
#     message="This will fail"
# )

# except EmailValidationError as e:
# print(f"Validation error: {str(e)}")
# except ConfigurationError as e:
# print(f"Configuration error: {str(e)}")
# except EmailSendError as e:
# print(f"Send error: {str(e)}")
# except Exception as e:
# print(f"Unexpected error: {str(e)}")