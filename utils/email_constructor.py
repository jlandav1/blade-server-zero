from flask import current_app
from datetime import datetime
from jinja2 import Template

def create_account_verification_email(first_name, activation_token):
    """
    Constructs a verification email message.

    Args:
        first_name (str): The first name of the user.
        activation_token (str): The token used for email verification.

    Returns:
        str: The formatted email message.
    """
    # Construct the verification link
    verification_link = f"""http://{current_app.config['APP_DOMAIN']}/user/verify/{activation_token}"""

    # Create the email message
    message = f"""
    <html>
        <body>
            <p>Hi {first_name},</p>
            <p>You are almost there!</p>
            <p>To verify your email address and complete your signup <a href="{verification_link}">click here.</a></p>
            <p>If you didn't create an account with us, please ignore this email.</p>
            <p>Thanks,</p>
            <p>The {current_app.config['APP_NAME']} Team</p>
        </body>
    </html>
    """
    
    return message

def create_password_reset_email(first_name, token):
    """
    Constructs a password reset email message.

    Args:
        first_name (str): The first name of the user.
        password_reset_token (str): The token used for password reset.

    Returns:
        str: The formatted email message.
    """
    # Construct the verification link
    password_reset_link = f"""http://{current_app.config['APP_DOMAIN']}/user/reset_password/{token}""" 

    # Create the email message

    message = f"""
    <html>
    <body>
        <p>Hi {first_name},</p>
        <p>We received a request to reset your password. Click <a href="{password_reset_link}">password reset link</a> to change your password. This link will expire in 1 hour.</p>
        <p>If you did not request a password reset, please ignore this email.</p>
        <p>Thanks,</p>
        <p>The {current_app.config['APP_NAME']} Team</p>
    </body>
    """
    
    return message

def build_contact_us_email(user_first_name: str, email: str, message: str, formatted_time: str) -> dict:
    """
    Construct styled HTML and plain-text messages for a contact inquiry.

    Args:
        user_first_name (str): The name of the user submitting the inquiry.
        email (str): The sender's contact email.
        message (str): The inquiry message.
        formatted_time (str): Pre-formatted date/time string (e.g., 'June 26, 2025 at 04:15 PM UTC').

    Returns:
        dict: Contains 'subject', 'plain_message', and 'html_message' for sending.
    """

    plain_message = f"""
    CONTACT US - INQUIRY

    Date: {formatted_time}
    From: {user_first_name}
    Contact Email: {email}
    Request:
    {message}
    """

    html_template_str = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Contact Us Inquiry</title>
        <style type="text/css">
            body {
                font-family: Arial, sans-serif;
                background-color: #f7f7f7;
                margin: 0; /* Remove default body margin */
                padding: 0;
                color: #333;
                -webkit-text-size-adjust: 100%; /* Prevent font scaling on iOS */
                -ms-text-size-adjust: 100%; /* Prevent font scaling on Windows Mobile */
            }
            table {
                border-collapse: collapse;
                mso-table-lspace: 0pt; /* Remove spacing between tables in Outlook */
                mso-table-rspace: 0pt;
            }
            td {
                padding: 0;
                font-size: 16px;
                line-height: 1.6;
            }
            img {
                -ms-interpolation-mode: bicubic; /* Better image scaling in Outlook */
                border: 0;
                height: auto; /* Ensure image scales */
                max-width: 100%; /* Ensure image fits container */
                outline: none;
                text-decoration: none;
            }
            a {
                text-decoration: none;
                color: #0066cc;
            }
            h1 {
                color: #0066cc;
                font-size: 24px;
                margin-top: 0;
                margin-bottom: 20px;
                line-height: 1.2;
                font-weight: bold;
            }
            p {
                font-size: 16px;
                line-height: 1.6;
                margin-top: 8px;
                margin-bottom: 8px;
            }
            strong {
                font-weight: bold;
            }
            .text-center {
                text-align: center;
            }
        </style>
    </head>
    <body style="font-family: Arial, sans-serif; background-color: #f7f7f7; margin: 0; padding: 0; color: #333; -webkit-text-size-adjust: 100%; -ms-text-size-adjust: 100%;">

        <table role="presentation" cellspacing="0" cellpadding="0" border="0" width="100%" style="background-color: #f7f7f7;">
            <tr>
                <td align="center" style="padding: 20px 0;">
                    <table role="presentation" cellspacing="0" cellpadding="0" border="0" width="100%" style="max-width: 600px; background: #ffffff; border-radius: 8px; box-shadow: 0 0 10px rgba(0,0,0,0.05);">
                        <tr>
                            <td style="padding: 30px; font-family: Arial, sans-serif; font-size: 16px; line-height: 1.6; color: #333;">
                                <h1 style="color: #0066cc; font-size: 24px; margin-top: 0; margin-bottom: 20px; line-height: 1.2; font-weight: bold;">Contact Us – Inquiry</h1>
                                <p style="margin-top: 8px; margin-bottom: 8px;"><strong>Date:</strong> <span style="color: #555;">{{ formatted_time }}</span></p>
                                <p style="margin-top: 8px; margin-bottom: 8px;"><strong>From:</strong> <span style="color: #555;">{{ user_first_name }}</span></p>
                                <p style="margin-top: 8px; margin-bottom: 8px;"><strong>Contact Email:</strong> <span style="color: #0066cc;"><a href="mailto:{{ email }}" style="text-decoration: none; color: #0066cc;">{{ email }}</a></span></p>
                                <p style="margin-top: 20px; margin-bottom: 8px;"><strong>Request:</strong></p>
                                <p style="margin-top: 8px; margin-bottom: 20px; white-space: pre-wrap; word-wrap: break-word;">{{ message }}</p>

                                <div style="margin-top: 30px; text-align: center;">
                                    <img src="cid:logo" alt="Company Logo" style="height: 80px; max-width: 200px; display: inline-block; border: 0;" />
                                </div>
                            </td>
                        </tr>
                    </table>
                    </td>
            </tr>
        </table>
        </body>
    </html>
    """

    html_template = Template(html_template_str)
    html_message = html_template.render(
        user_first_name=user_first_name,
        email=email,
        message=message,
        formatted_time=formatted_time
    )

    return {
        "subject": "New Contact Inquiry",
        "plain_message": plain_message.strip(),
        "html_message": html_message
    }

# Send Email with Image
# from flask_mail import Mail, Message
# import base64
# from email.mime.image import MIMEImage
# from io import BytesIO

# app = Flask(__name__)

# # Configure Flask-Mail with SMTP settings
# app.config['MAIL_SERVER'] = 'smtp.example.com'  # Replace with your SMTP server
# app.config['MAIL_PORT'] = 587
# app.config['MAIL_USE_TLS'] = True
# app.config['MAIL_USERNAME'] = 'your_email@example.com'
# app.config['MAIL_PASSWORD'] = 'your_password'
# app.config['MAIL_DEFAULT_SENDER'] = 'your_email@example.com'

# mail = Mail(app)

# @app.route('/')
# def index():
#     # Return the HTML content for your email
#     return render_template('index.html')

# def send_email_with_image():
#     msg = Message('Subject: Test Email with Image', recipients=['recipient@example.com'])
    
#     # HTML body for email, referencing the image as an inline image (base64 encoded)
#     msg.html = render_template('email_template.html')
    
#     # Attach the image to the email body
#     with app.open_resource("static/images/logo_large.svg") as img:
#         img_data = img.read()
#         image = MIMEImage(img_data)
#         image.add_header('Content-ID', '<logo>')  # This will be referenced in the HTML <img> tag
#         msg.attach(image)

#     # Send the email
#     with app.app_context():
#         mail.send(msg)

# if __name__ == "__main__":
#     app.run(debug=True)


# templates/email_template.html

# <!DOCTYPE html>
# <html lang="en">
# <head>
#     <meta charset="UTF-8">
#     <meta name="viewport" content="width=device-width, initial-scale=1.0">
#     <title>Email with Embedded Image</title>
# </head>
# <body>
#     <h1>Hello!</h1>
#     <p>This is an email with an embedded image.</p>
#     <img src="cid:logo" alt="Logo">
# </body>
# </html>