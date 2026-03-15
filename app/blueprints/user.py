from flask_smorest import Blueprint
from schemas import RegisterUserSchema
from flask import Response, current_app, session, request, jsonify, redirect, url_for, make_response, render_template, flash
from flask_jwt_extended import verify_jwt_in_request, create_access_token, create_refresh_token, jwt_required, get_jwt_identity, set_refresh_cookies, set_access_cookies, get_jwt, unset_jwt_cookies
from models import BlacklistToken, TwoFactorCode, HomeAddress, ShippingAddress
from models.users import User, create_user
from itsdangerous import URLSafeSerializer, BadSignature, SignatureExpired
import time
from marshmallow import ValidationError
from datetime import datetime, timedelta, timezone
from utils import EmailValidationError, EmailUtility, verify_jwt_token, get_authenticated_user, generate_csrf_token, hash_password, check_password, create_account_verification_email, generate_activation_token, verify_logged_in_and_active_user, create_password_reset_email, password_check, verify_forgot_hashed_password_match, validate_email_format, blacklist_old_jwt, process_mfa_request, refresh_token_and_log, build_contact_us_email, block_email, get_blocked_email_list
from forms import ContactUsForm, CreateUserForm, UserLoginForm, ForgotPasswordForm, PasswordResetRequestForm, RenewActivationTokenForm, PasswordChangeForm, HomeAddressForm, ShippingAddressForm, BasicDetailsForm
from extensions import twilio
from twilio.twiml.messaging_response import MessagingResponse
import random
from proj_routes import relativepath_templates_childviewsmaincontacthtml, relativepath_templates_childviewsformsverificationtokenrenewhtml, relativepath_templates_childviewsformsregisterhtml, relativepath_templates_childviewsformsloginhtml, relativepath_templates_childviewsformsforgotpasswordhtml, relativepath_templates_childviewsformsresetpasswordhtml, relativepath_templates_childviewsprofileprofilehomehtml

blp = Blueprint('user', __name__)


@blp.route('/contact-us', methods=['GET', 'POST'])
def contact_us():
    
    from models import BlockedEmail
    from sqlalchemy.exc import SQLAlchemyError
    from utils import handle_response

    page_header = "Contact Us"
    app_name = current_app.config['APP_NAME']
    
    form = ContactUsForm()
    if request.method == 'POST':
        if form.validate_on_submit():
            name = form.name.data
            email = form.email.data
            message = form.message.data
            
            try:
                blocked = BlockedEmail.query.filter_by(value=email.lower()).first()
                if blocked:
                    current_app.logger.warning(f"Blocked email tried submitting contact form: {email}")
                    flash('This email address has been blocked from sending inquiries.', 'warning')
                    return handle_response(
                        success=False,
                        message="This email address has been blocked from sending inquiries.",
                        category="warning",
                        template_name=relativepath_templates_childviewsmaincontacthtml,
                        template_context={'form': form, 'page_header': page_header, 'app_name': app_name},
                        status_code=403
                    )
            except SQLAlchemyError as db_err:
                current_app.logger.error(f"Database error while checking blocked emails: {db_err}")
                return handle_response(
                    success=False,
                    message="Unable to verify email. Please try again later.",
                    category="error",
                    template_name=relativepath_templates_childviewsmaincontacthtml,
                    template_context={'form': form, 'page_header': page_header, 'app_name': app_name},
                    status_code=500
                )

            try:
                EmailUtility.is_valid_email(email)  # Check if the email format is valid
                domain = email.split('@')[-1]
                if not EmailUtility.has_valid_mx_record(domain):  # Check for valid MX records
                    raise EmailValidationError(f"Invalid email domain: {domain}")
            
            except EmailValidationError as e:
                flash(str(e), 'error')
                # Pass the form back to the template to retain user inputs
                return render_template(relativepath_templates_childviewsmaincontacthtml, form=form, email_error=str(e))

            app_email = current_app.config['SMTP_SENDER_EMAIL']
            user_first_name = name
            formatted_time = datetime.now(timezone.utc).strftime('%B %d, %Y at %I:%M %p UTC')
            app_name = current_app.config['APP_NAME']
            subject = f"{app_name}: [Inquiry]"

            # Plain message version
            plain_message = f"Date: {formatted_time}.\nName: {user_first_name}\nEmail: {email}\n\nQuery: {message}"

            # Build HTML message and structured data
            email_data = build_contact_us_email(user_first_name, email, message, formatted_time)

            try:
                EmailUtility.send_email(
                    recipient_email=app_email,
                    subject=subject,
                    message=plain_message,
                    html_message=email_data["html_message"],
                    inline_logo_path="static/images/my_logo.png"
                )
                flash('Thank you for your inquiry! We will get back to you soon.', 'success')
                current_app.logger.info(f"Contact us email sent to app email {app_email} for user {name}")
            except Exception as e:
                flash('Error sending email. Please try again later.', 'warning')
                current_app.logger.error(f"Failed to send contact us email to {email} for user {name}: {str(e)}")
            return render_template(relativepath_templates_childviewsmaincontacthtml, form=form, page_header=page_header, app_name=app_name)  # Redirect back to contact_us after submission
            
    # Render the template, passing the form to retain any input data or show validation errors
    return render_template(relativepath_templates_childviewsmaincontacthtml, form=form, page_header=page_header, app_name=app_name)

@blp.route('/register', methods=['GET', 'POST'])
@jwt_required(optional=True)
def register():
    form = CreateUserForm()
    user_login_form = UserLoginForm()
    renew_verification_form = RenewActivationTokenForm()
    
    # Attempt to verify JWT if present
    try:
        verify_jwt_in_request(optional=True)
        jwt_data = get_jwt()
        current_app.logger.info(f"JWT Claims: {jwt_data}")
        user = None
        if jwt_data:
            user_email = get_jwt_identity()
            user = User.find_by_email(user_email)

            if 'sub' in jwt_data:  # Check if expiration claim exists
                current_app.logger.info(f"Token's identity claim: {jwt_data['sub']}")
            else:
                current_app.logger.info(f"Token does not have an identity claim")

            if 'exp' in jwt_data:  # Check if expiration claim exists
                current_app.logger.info(f"Token has an expiration claim: {jwt_data['exp']}")
            else:
                current_app.logger.info(f"Token does not have an expiration claim")

            # If token indicates the subject is a user and their JWT has expired
        
        if user:
            # Convert JWT's expiration time to a datetime object
            now = datetime.now(timezone.utc)
            expiry_time = datetime.fromtimestamp(jwt_data['exp'], tz=timezone.utc)
            
            if user.account_status == 'active':
                if now < expiry_time:
                    flash("Logout if you wish to register a new account.", 'warning')
                    current_app.logger.info(f"User already logged as {user_email}. They were redirected to home page.")
                    return redirect(url_for('home'))
                elif now > expiry_time:
                    flash("Session expired. Please log in again.", 'error')
                    current_app.logger.info(f"Token for user {user_email} has expired. They were redirected to login.")
                    old_token = session.get('access_token_cookie')
                    current_app.logger.error(f"Access token cookie {old_token}")
                    if old_token:
                        try:
                            old_jti = get_jwt_identity()  # Retrieve the JWT ID of the old token
                            BlacklistToken.add_to_blacklist(old_jti)
                            # Remove the old token from the session (clean up)
                            session.pop('access_token_cookie', None)
                        except Exception as e:
                            current_app.logger.error(f"Error removing access token for user {user.email}: {str(e)}")
                    return redirect(url_for('user.login'))
            elif user.account_status == 'inactive':
                flash("Your account still needs to be verified. Please click the link in your email or resend the verification link.", 'error')
                return render_template(relativepath_templates_childviewsformsverificationtokenrenewhtml, form=renew_verification_form)
        else:
            current_app.logger.info(f"No user found for identity. Proceeding with registration.")
    
    # If no JWT log no valid JWT found
    except RuntimeError as e:
        current_app.logger.info("No valid JWT found or JWT processing error: %s", str(e))
    
    if request.method == 'POST':
        # Validate form (e.g., email, password, role) create activation_token, salt, user, and send email.
        if form.validate_on_submit():
            first_name = form.first_name.data
            last_name = form.last_name.data
            email = form.email.data
            user_timezone=form.timezone.data
            password = form.password.data
            password_confirmation = form.password_confirmation.data

            user = User.find_by_email(email)
        
            # Check if the email submitted in the form is already associated with another account
            if user:
                if user.account_status == 'inactive':
                    # Alert user to verify their email
                    flash("Your account still needs to be verified. Please click the link in your email or resend the verification link.", 'warning')
                    return render_template(relativepath_templates_childviewsformsverificationtokenrenewhtml, form=renew_verification_form)
                elif user.account_status == 'active':
                    # Inform user they are already logged in and provide next steps
                    current_app.logger.info("User already active: %s", email)
                    flash(f'Email is already used by another account.', 'warning')
                    return redirect(url_for("home"))
                else:
                    # Catch-all for any unexpected status
                    flash("There's an issue with your account. Please contact support.", 'error')
                    return redirect(url_for('user.contact_us'))

            # Validate email address is in correct format
            try:
                EmailUtility.is_valid_email(email)  # Check if the email format is valid
                domain = email.split('@')[-1]
                if not EmailUtility.has_valid_mx_record(domain):  # Check for valid MX records
                    raise EmailValidationError(f"No valid MX records found for domain: {domain}")
            except EmailValidationError as e:
                flash(str(e), 'error')
                app_name = current_app.config['APP_NAME']
                return render_template(relativepath_templates_childviewsformsregisterhtml, app_name, form=form, email_error=str(e))

            # Validate the password and confirmation using Marshmallow schema
            schema = RegisterUserSchema(context={'password': password})
            try:
                schema.load({
                    'first_name': first_name,
                    'last_name': last_name,
                    'email': email,
                    'password': password,
                    'password_confirmation': password_confirmation
                })
            except ValidationError as e:
                flash(str(e), 'warning') # If validation fails, flash the error message and return the form with the error
                app_name = current_app.config['APP_NAME']
                return render_template(relativepath_templates_childviewsformsregisterhtml, app_name, form=form,)
            
            # Password is ready to be hashed and stored. Obtain hash and stored values 
            password_hash, salt = hash_password(password)

            # Generate an activation token (using email as identifier, and 1-hour expiration)
            activation_token = generate_activation_token(email, expiration_seconds=3600)

            # Fetch admin emails from config (assuming it's a comma-separated string)
            admin_emails = current_app.config['ADMIN_EMAILS'].split(',')
            
            # Set user role
            if email in admin_emails:
                role = 'admin'  # Assign 'admin' role if email matches one in the list
            else:
                role = 'user' # Default to user's existing role, or 'user' if no role is assigned
            
            # Create the user
            create_user(first_name, last_name, email, password_hash, salt, activation_token, role, user_timezone)
            
            # Create message for account creation confirmation
            verification_link = f"""http://{current_app.config['APP_DOMAIN']}/user/verify/{activation_token}"""
            message = create_account_verification_email(first_name, activation_token)
            app_name = current_app.config['APP_NAME']
            subject = f'Verify your email address for {app_name}'
            html_message = f"""
            <html>
            <body>
                <p>{message}</p>
                <img src="cid:logo" alt="Company Logo" style="height: 100px;">
            </body>
            </html>
            """
            # Plain-text version fallback
            plain_message = f"Hello {first_name}, please visit {verification_link} to verify your email address and complete your signup for a {app_name} user account."

            try:
                EmailUtility.send_email(
                    recipient_email=email,
                    subject=subject,
                    message=plain_message,
                    html_message=html_message,
                    inline_logo_path="static/images/my_logo.png"
                )
                session.pop('_flashes', None)
                flash('Registration successful! Please check your email to verify your account.', 'success')
                current_app.logger.info(f"Account activation email was successfully sent to {email}.")
                return render_template(relativepath_templates_childviewsformsloginhtml, user_first_name=first_name, app_name=app_name, form=user_login_form)
            
            except Exception as e:
                flash('An unexpected error occurred while sending the email.', 'error')
                current_app.logger.error(f"Failed to send account activation email to {email}: {str(e)}")
            return render_template(relativepath_templates_childviewsformsregisterhtml, app_name=app_name, form=form)
        
    app_name = current_app.config['APP_NAME']

    return render_template(relativepath_templates_childviewsformsregisterhtml, form=form, app_name=app_name)

@blp.route('/login', methods=['GET', 'POST'])
@jwt_required(optional=True)  # Allow access to this route with or without JWT
def login():
    form = UserLoginForm()
    renew_verification_form = RenewActivationTokenForm()
    try:
        # Step 1: Get JWT Data if exists (this is for any token that might already be present)
        jwt_data = get_jwt()  # This will get the current JWT if valid
        
        if jwt_data:
            # Step 2: Extract the JWT ID (jti) and check if it's blacklisted
            jti = jwt_data.get('jti')
            if jti and BlacklistToken.is_token_blacklisted(jti):
                # Token is blacklisted, prevent login and inform user
                flash('Your session is no longer active. Please log in again.', 'warning')
                # Clear JWT cookies if present
                response = redirect(url_for('user.login'))
                unset_jwt_cookies(response)
                return response

            # Token is not blacklisted, so we proceed with the usual login process
            user_email = get_jwt_identity()  # Get the user's email from the JWT
            user = User.find_by_email(user_email)  # Query user by email

            if user:
                # Check account status
                if user.account_status != 'active':
                    flash("Your account still needs to be verified. Please click the link in your email or resend the verification link.", 'warning')
                    return render_template(relativepath_templates_childviewsformsverificationtokenrenewhtml, form=renew_verification_form)
                else:
                    flash('You are already logged in.', 'warning')
                    return redirect(url_for('home'))  # Redirect to home or dashboard
            else:
                current_app.logger.warning(f"User with email {user_email} not found in database.")
                flash('User not found.', 'danger')
                return redirect(url_for('user.login'))

        else:
            # No JWT found, proceed with login form handling (new login)
            pass  # Continue to form handling
    
    except Exception as e:
        # Handle any other errors that occur
        current_app.logger.error(f"Error occurred in login route: {str(e)}")
        flash('An error occurred. Please try again later.', 'danger')
        return redirect(url_for('user.login'))  # Redirect to login page
    
    # Render login form for GET requests or if the form is submitted
    if request.method == 'POST' and form.validate_on_submit():
        email = form.email.data 
        password = form.password.data

        email_error = validate_email_format(email)
        if email_error:
            flash(email_error, 'error')
            return render_template(relativepath_templates_childviewsformsloginhtml, form=form, email_error=email_error)

        user = User.find_by_email(email)
        if user:
            if user.account_status == 'inactive':
                flash("Your account still needs to be verified. Please click the link in your email or resend the verification link.", 'error')
                return render_template(relativepath_templates_childviewsformsverificationtokenrenewhtml, form=renew_verification_form)
            elif user.account_status == 'active':
                if check_password(password, user.password_hash, user.salt):
                    try:
                        User.update_last_login(user.id)
                    except Exception as e:
                        current_app.logger.error(f"Error updating last_login for user {user.id}: {str(e)}")

                    # Blacklist the old token if it exists (logout current session)
                    try:
                        old_token = session.get('access_token_cookie')
                        if old_token:
                            try:
                                old_jti = get_jwt_identity()
                                if old_jti is not None:
                                    BlacklistToken.add_to_blacklist(old_jti)
                                session.pop('access_token_cookie', None)
                            except Exception as e:
                                current_app.logger.error(f"Error in token blacklisting: {str(e)}")
                        
                        # Generate new JWT token for the user on successful login
                        access_token = create_access_token(identity=user.email, additional_claims={"roles": [user.role]})
                        refresh_token = create_refresh_token(identity=user.email, additional_claims={"roles": [user.role]})

                        if user.role == 'admin':
                            response = redirect(url_for("admin.dashboard"))
                            set_access_cookies(response, access_token)
                            set_refresh_cookies(response, refresh_token)
                            next_url = request.args.get('next')
                            if next_url:
                                return redirect(next_url)
                            else:
                                return response
                        else:
                            # Set cookies with new tokens
                            response = redirect(url_for("user.user_home"))
                            set_access_cookies(response, access_token)
                            set_refresh_cookies(response, refresh_token)

                            next_url = request.args.get('next')
                            if next_url:
                                return redirect(next_url)
                            else:
                                return response
                    
                    except Exception as e:
                            current_app.logger.error(f"Error during login process: {str(e)}")
                            flash("There's an issue with your account. Please contact support.", 'error')
                            return render_template(relativepath_templates_childviewsformsregisterhtml, app_name=current_app.config['APP_NAME'], form=form)
                else:
                    flash('Incorrect password. Please try again.', 'error')
                    return render_template(relativepath_templates_childviewsformsloginhtml, form=form)
        else:
            flash('User does not exist', 'info')
            return redirect(url_for('user.login'))
    
    # Render login form for GET requests
    app_name = current_app.config['APP_NAME']
    return render_template(relativepath_templates_childviewsformsloginhtml, app_name=app_name, form=form)

@blp.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    form = ForgotPasswordForm()
    # If the form is submitted and valid, handle login logic
    if form.validate_on_submit():
        email = form.email.data
        
        # Validate the email format before proceeding
        try:
            EmailUtility.is_valid_email(email)  # Check if the email format is valid
            domain = email.split('@')[-1]
            if not EmailUtility.has_valid_mx_record(domain):  # Check for valid MX records
                raise EmailValidationError(f"No valid MX records found for domain: {domain}")
        except EmailValidationError as e:
            flash(str(e), 'error')
            return render_template(relativepath_templates_childviewsformsforgotpasswordhtml, form=form, email_error=str(e))

        # Check if the user exists in the database
        user = User.find_by_email(email)
        
        if not user:
            flash('This email was not found in our records.', 'warning')
            return redirect(url_for('user.forgot_password'))
        
        first_name = user.first_name
        # Generate a password reset token using email as identifier, and 1-hour expiration
        token = generate_activation_token(user.email, expiration_seconds=3600)  # Assuming you have a method to generate tokens
        app_name = current_app.config['APP_NAME']
        password_reset_link = f"""http://{current_app.config['APP_DOMAIN']}/user/reset_password/{token}"""
        subject = f'Reset your {app_name} password'
        plain_message = f"We received a request to reset your password. Click the following link to change your password. This link will expire in 1 hour. {password_reset_link}. The {current_app.config['APP_NAME']} Team."
        html_message = create_password_reset_email(first_name, token)
        
        try:
            EmailUtility.send_email(
                recipient_email=user.email,
                subject=subject,
                message=plain_message,
                html_message=html_message,
                inline_logo_path="static/images/my_logo.png"
            )
            flash('Password reset link sent successfully.', 'success')
            current_app.logger.info(f"Password reset email sent to {email} for user ID {user.id}")
        except Exception as e:
            current_app.logger.error(f"Failed to send password reset email to {email} for user ID {user.id}: {str(e)}")
            return render_template(relativepath_templates_childviewsformsforgotpasswordhtml, form=form, email_error=str(e))

    app_name = current_app.config['APP_NAME']

    return render_template(relativepath_templates_childviewsformsforgotpasswordhtml, app_name=app_name, form=form)

@blp.route('/reset_password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    current_app.logger.info(f"Verifying password reset token: {token}")
    # Instantiate the serializer with the correct key (from your app config or another source)
    serializer = URLSafeSerializer(current_app.config['TOKEN_VALIDATION_KEY'])

    try:
        data = serializer.loads(token)
        current_app.logger.info(f"Deserialized data: {data}")
    except Exception as e:
        current_app.logger.error(f"Error deserializing token: {e}") 
    try:
        # Deserialize the token to get the email and timestamp
        data = serializer.loads(token)
        email = data['email']
        timestamp = data['timestamp']

        # Check if the token has expired
        if int(time.time()) > timestamp:
            current_app.logger.warning("Token expired for email: %s", email)
            flash('Your password reset token has expired. Try to reset your password again below.', "danger")
            response = redirect(url_for('user.forgot_password'))
            return response
    except (BadSignature, SignatureExpired) as e:
        current_app.logger.error(f"Token verification failed: {e}")
        flash('Invalid token. Please re-submit a password reset.', 'info')
        response = redirect(url_for('user.forgot_password'))
        return response
    except Exception as e:
        current_app.logger.error(f"Unexpected error during token verification: {e}")
        return jsonify({'error': 'An error occurred during verification'}), 500
    
    current_app.logger.info(f"Token verified")
    # Find the user by email
    user = User.find_by_email(email) 
    if not user:
        flash("User not found.", "danger")
        return redirect(url_for('user.forgot_password'))

    # Initialize the form for password reset
    form = PasswordResetRequestForm()
    raw_password = form.password.data
    password_confirmation = form.password_confirmation.data
    
    # Validate password match (BEFORE calling form.validate_on_submit())
    if raw_password != password_confirmation:
            flash("Passwords do not match.", "danger")
            return render_template(relativepath_templates_childviewsformsresetpasswordhtml, form=form, token=token)
        
    if form.validate_on_submit():
        old_pass = user.password_hash
        old_salt = user.salt

        # Validate password complexity
        if not password_check(raw_password):  # Assuming password_check checks for complexity
            flash("Password must be at least 6 characters long, contain at least one uppercase letter, and at least one special character.", "danger")
            return render_template(relativepath_templates_childviewsformsresetpasswordhtml, form=form, token=token)

        # Ensure new password is different from the old password
        if verify_forgot_hashed_password_match(raw_password, old_pass, old_salt):
            flash("New password must be different from the old password.", "danger")
            return render_template(relativepath_templates_childviewsformsresetpasswordhtml, form=form, token=token)

        # If all validations pass, hash the new password
        hashed_password, salt = hash_password(raw_password)
        
        # Step 5: Update the user with the new password and salt
        user.update(user, password_hash=hashed_password, salt=salt)
        
        flash("Your password has been updated successfully!", "success")
    
        # Redirect the user to the login page with a success message
        flash('Your password has been reset successfully. Please log in with your new password.', 'success')
        return redirect(url_for('user.login'))  # Or wherever your login route is located
        
    # Render the reset password form if not a POST request
    return render_template(relativepath_templates_childviewsformsresetpasswordhtml, form=form, token=token)

@blp.route('/verify/<token>', methods=['GET', 'POST'])  # Consider removing GET if not needed
def verify_email(token):
    user_login_form = UserLoginForm()
    current_app.logger.info(f"Verifying token: {token}")
    # Deserialize the token to get the email and timestamp
    current_app.logger.info('You are here')
    try:
        serializer = URLSafeSerializer(current_app.config['TOKEN_VALIDATION_KEY'])
        data = serializer.loads(token)
        email = data['email']
        timestamp = data['timestamp']

        # Check if the token has expired
        if int(time.time()) > timestamp:
            current_app.logger.warning("Token expired for email: %s", email)
            flash('Access token expired. You must request a new access token below.', 'danger')
            response = redirect(url_for('user.token_renew'))
            return response

    except (BadSignature, SignatureExpired) as e:
        current_app.logger.error(f"Token verification failed: {e}")
        flash('Invalid token. Please login.', 'info')
        response = redirect(url_for('shopnow'))
        return response
    
    except Exception as e:
        current_app.logger.error(f"Unexpected error during token verification: {e}")
        return jsonify({'error': 'An error occurred during verification'}), 500

    current_app.logger.info(f"Token verified")

    # Find the user by email
    user = User.find_by_email(email)

    # Token presented is not associated with an acount
    if not user:
        flash(f'User account not found for {email}.', 'danger')
        current_app.logger.warning("User not found for email: %s", email)
        return jsonify({'error': 'User not found'}), 404

    # Check if the user is already active
    if user.account_status == 'active':
        # Log and flash a message and redirect the user to login page
        current_app.logger.info("User already verified: %s", email)
        flash('You have already verified your account.', 'info')
        response = redirect(url_for("home"))
        return response

    # Update account status to 'active'
    User.update(user, account_status='active')

    # Define expiration time (e.g., 1 hour from now)
    expires = timedelta(hours=1)

    admin_email = current_app.config['ADMIN_EMAILS'].split(',')

    # Check if the user's email is in the list of admin emails
    if user.email in admin_email:
        user.role = 'admin'  # Assign 'admin' role if email matches one in the list
    else: # Default to user's existing role, or 'user' if no role is assigned
        user.role = user.role if user.role else 'user'

    # Create the JWT token with role and expiration time
    access_token = create_access_token(
        identity=email,  # Identity is the user's email
        expires_delta=expires,
        additional_claims={"role": user.role}  # Role claim to be added
    )

    # Store the JWT in the session
    session['access_token'] = access_token

    # Log the successful verification and token generation
    current_app.logger.info(f"User verified and session token generated: {email}")

    # Return success response or render success template
    app_name = current_app.config['APP_NAME']
    first_name = user.first_name
    
    session.pop('_flashes', None)
    flash('Registration successful! You may login.', 'success')
    current_app.logger.info(f"User Account {email} verified.")
    return render_template(relativepath_templates_childviewsformsloginhtml, app_name=app_name, user_first_name=first_name, form=user_login_form)

@blp.route('/renew-token', methods=['GET', 'POST'])
@jwt_required(optional=True)
def token_renew():
    form = RenewActivationTokenForm()
    user_login_form = UserLoginForm()
    try:
        # First, we try to verify a JWT if one is present
        verify_jwt_in_request(optional=True)
        jwt_data = get_jwt()
        if jwt_data:
            user_email = get_jwt_identity()
            user = User.find_by_email(user_email)
            if not user:
                flash('No account found with associated with the verification link. Please re-register.', 'error')
                return redirect(url_for('user.register'))
            if user and user.account_status == 'active':
                flash('You are already logged in.', 'warning')
                return redirect(url_for('home'))  # Redirect to home
    except RuntimeError:
        current_app.logger.info("No valid JWT found; proceeding with token renewal handling.")
    
    if request.method == 'POST' and form.validate_on_submit():
        email = form.email.data
        user = User.find_by_email(email)
        if not user:
            flash('No account found with this email. Please register.', 'error')
            return redirect(url_for('user.register'))
        elif user.account_status == 'active':
            blacklist_old_jwt()
            flash('Your account is already active. Please log in.', 'info')
            return redirect(url_for('user.login'))
        elif user.account_status == 'inactive':

            app_name = current_app.config['APP_NAME']
            first_name = user.first_name
            # Generate an activation token (using email as identifier, and 1-hour expiration)
            activation_token = generate_activation_token(email, expiration_seconds=3600)
            html_message = create_account_verification_email(first_name, activation_token)

            user_email = user.email
            subject = f'Verify your email address for {app_name}'
            verification_link = f"""http://{current_app.config['APP_DOMAIN']}/user/verify/{activation_token}"""
            # Plain-text version with the same link
            plain_message = f"Hi {first_name}, you are almost there! To verify your email address and complete your signup click here: {verification_link}. If you didn't create an account with us, please ignore this email. Thanks, the {current_app.config['APP_NAME']}."

            try:
                EmailUtility.send_email(
                    recipient_email=user_email,
                    subject=subject,
                    message=plain_message,
                    html_message=html_message,
                    inline_logo_path="static/images/my_logo.png"
                )
                user.update(user, activation_token=activation_token)
                session.pop('_flashes', None)
                flash('Verification email sent sucessfully!', 'success')
                current_app.logger.info(f"Account activation email was successfully sent.")
                return render_template(relativepath_templates_childviewsformsloginhtml, user_first_name=first_name, app_name=app_name, form=user_login_form)
            except Exception as e:
                flash('An unexpected error occurred while sending the email.', 'error')
                return render_template(relativepath_templates_childviewsformsverificationtokenrenewhtml, form=form)
        else:
            flash('There was an issue with your account status. Please contact support.', 'error')
            return redirect(url_for('user.contact_us'))
    return render_template(relativepath_templates_childviewsformsverificationtokenrenewhtml, form=form)

@blp.route('/logout', methods=['GET', 'POST'])
@jwt_required(optional=True)  # JWT is optional for this route (to allow logged-in and not logged-in users)
def logout():
    """Log the user out, blacklist the token, and clear cookies."""

    # Step 1: Verify if the user is logged in and their account is active
    user = verify_logged_in_and_active_user()

    if isinstance(user, Response):  # If the function returned a redirect (user not logged in or inactive)
        return user  # Redirect to login or show an error

    # Step 2: Get the current JWT data
    jwt_data = get_jwt()  # This will get the current JWT if valid

    if jwt_data:
        # Step 3: Extract the JWT ID (jti) and add it to the blacklist
        jti = jwt_data.get('jti')
        if jti:
            try:
                BlacklistToken.add_to_blacklist(jti)  # Blacklist the JWT
                current_app.logger.info(f"JWT with JTI {jti} blacklisted upon logout.")
            except Exception as e:
                current_app.logger.error(f"Failed to blacklist JWT with JTI {jti}: {str(e)}")
                flash('An error occurred while logging you out. Please try again later.', 'danger')
                return redirect(url_for('home'))  # Redirect to home or an error page

    # Step 4: Remove the JWT from the user's cookies
    response = redirect(url_for("home"))
    unset_jwt_cookies(response)

    # Step 5: Flash a message to the user and redirect them to the home page (or login)
    flash('See you next time!', 'success')
    return response

@blp.route('/profile', methods=['GET', 'POST'])
def user_profile():
    current_user = verify_logged_in_and_active_user()
    if isinstance(current_user, Response):  # If the function returned a redirect (user not logged in or inactive)
        return current_user  # Return email or redirect to login or show an error

    user_id = current_user.id
    
    phone_number = User.get_user_phone_number(user_id=user_id)  # Call class method, no user_id needed
    
    if not phone_number:
        phone_number = "Not provided"
    
    user_data = {
        'first_name': current_user.first_name,
        'last_name': current_user.last_name,
        'email': current_user.email,
        'secondary_email': current_user.secondary_email or '',
        'phone_number': phone_number or '',
    }

    # Fetch existing home addresses
    home_address = HomeAddress.get_for_user(user_id)
    if home_address:
        user_data['home_address'] = {
            'street': home_address.street,
            'secondary_address': home_address.secondary_address,
            'city': home_address.city,
            'state': home_address.state,
            'zip_code': home_address.zip_code,
            'country': home_address.country,
            'phone_number': home_address.phone_number,
        }
    else:
        user_data['home_address'] = None

    # Fetch existing shipping addresses
    shipping_address = ShippingAddress.get_for_user(user_id)
    if shipping_address:
        user_data['shipping_address'] = {
            'street': shipping_address.street,
            'secondary_address': shipping_address.secondary_address,
            'city': shipping_address.city,
            'state': shipping_address.state,
            'zip_code': shipping_address.zip_code,
            'country': shipping_address.country,
            'phone_number': shipping_address.phone_number,
        }
    else:
        user_data['shipping_address'] = None

    # Initialize forms with prefixes
    basic_details_form = BasicDetailsForm(obj=current_user, prefix="basic")
    home_address_form = HomeAddressForm(obj=home_address, prefix="home")
    shipping_address_form = ShippingAddressForm(obj=shipping_address, prefix="shipping")
    password_form = PasswordChangeForm()

    # Generate CSRF token
    csrf_token = generate_csrf_token()
    
    home_address_data = {key: getattr(home_address, key, '') for key in ['street', 'secondary_address', 'city', 'state', 'zip_code', 'country', 'phone_number']}
    shipping_address_data = {key: getattr(shipping_address, key, '') for key in ['street', 'secondary_address', 'city', 'state', 'zip_code', 'country', 'phone_number']}
    
    # Generate CSRF token
    csrf_token = generate_csrf_token()
    response = make_response( 
        render_template(
            'child_views/profile/user_profile.html',
            csrf_access_token = csrf_token,
            user_id = user_id,
            mfa_enabled=User.is_mfa_enabled(user_id=user_id),
            user_email = current_user.email,
            user_data = user_data,
            phone_number = phone_number,
            home_address_data = home_address_data,
            shipping_address_data = shipping_address_data,
            basic_details_form=basic_details_form,
            home_address_form = home_address_form,
            shipping_address_form = shipping_address_form,
            password_form = password_form
        ))

    # For POST: Use custom method to evaluate email in access_token_cookie. This bypasses the CSRF errors.
    if request.method == 'POST':
        user = get_authenticated_user()  #Use JWT in cookies to authenticate
        if not user:
            return redirect(url_for('user.login'))  # Redirect if token is invalid/missing

        # Extract user_email from payload
        user_email = request.form.get('user_email')
        if not user_email:
            return jsonify({'success': False, 'message': 'User email missing', 'category': 'error'}), 400

        # Optional: Verify JWT from cookie for added security
        jwt_email = verify_jwt_token()
        if not jwt_email or jwt_email != user_email:
            return jsonify({'success': False, 'message': 'Invalid or mismatched user identity', 'category': 'error'}), 403

        # Get user from email
        current_user = User.find_by_email(user_email)
        if not current_user:
            return jsonify({'success': False, 'message': 'User not found', 'category': 'error'}), 404

        user_id = current_user.id
        form_type = request.form.get('form_type')
        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'

        # Initialize forms for validation
        home_address_form = HomeAddressForm(prefix="home")
        shipping_address_form = ShippingAddressForm(prefix="shipping")
        basic_details_form = BasicDetailsForm(prefix="basic")
        password_form = PasswordChangeForm()

        def handle_response(success, message, category, errors=None, redirect_url=None):
            response_data = {'success': success, 'message': message, 'category': category}
            if errors:
                response_data['errors'] = errors
            if redirect_url:
                response_data['redirect_url'] = redirect_url
            if is_ajax:
                return jsonify(response_data)
            flash(message, category)
            return redirect(url_for('user.user_profile')) if success else None

        if form_type == 'home_address' and home_address_form.validate_on_submit():
            form_data = {
                'homeStreet': home_address_form.street.data,
                'homeExtra': home_address_form.secondary_address.data,
                'homeCity': home_address_form.city.data,
                'homeState': home_address_form.state.data,
                'homeZip': home_address_form.zip_code.data,
                'homeCountry': home_address_form.country.data,
                'homephoneNumber': home_address_form.phone_number.data
            }
            current_app.logger.info(f'Home address form data: {form_data}')
            
            home_address = HomeAddress.get_for_user(user_id)
            if home_address:
                success = home_address.update_from_form(form_data)
                session.pop('_flashes', None)
                message = 'Home address updated successfully' if success else 'Error updating home address'
            else:
                home_address = HomeAddress.create_from_form(user_id, form_data)
                session.pop('_flashes', None)
                message = 'Home address saved successfully' if home_address else 'Error saving home address'
                success = bool(home_address)
            
            return handle_response(success, message, 'success' if success else 'error')

        elif form_type == 'shipping_address':
            same_as_home = request.form.get('shipping-same_as_home') == 'y'
            form_data = {
                'shipStreet': shipping_address_form.street.data,
                'shipExtra': shipping_address_form.secondary_address.data,
                'shipCity': shipping_address_form.city.data,
                'shipState': shipping_address_form.state.data,
                'shipZip': shipping_address_form.zip_code.data,
                'shipCountry': shipping_address_form.country.data,
                'shipphoneNumber': shipping_address_form.phone_number.data
            }
            current_app.logger.info(f'Shipping address form data (initial): {form_data}, same_as_home: {same_as_home}')

            shipping_address = ShippingAddress.get_for_user(user_id)
            home_address = HomeAddress.get_for_user(user_id)

            if same_as_home and home_address:
                # Copy home address data if same_as_home is 'y'
                form_data = {
                    'shipStreet': home_address.street,
                    'shipExtra': home_address.secondary_address,
                    'shipCity': home_address.city,
                    'shipState': home_address.state,
                    'shipZip': home_address.zip_code,
                    'shipCountry': home_address.country,
                    'shipphoneNumber': home_address.phone_number
                }
                current_app.logger.info(f'Copied home address to shipping: {form_data}')

            if shipping_address:
                success = shipping_address.update_from_form(form_data, same_as_home=same_as_home, home_address=home_address)
                session.pop('_flashes', None)
                message = 'Shipping address updated successfully' if success else 'Error updating shipping address'
            else:
                shipping_address = ShippingAddress.create_from_form(user_id, form_data, same_as_home=same_as_home, home_address=home_address)
                session.pop('_flashes', None)
                message = 'Shipping address saved successfully' if shipping_address else 'Error saving shipping address'
                success = bool(shipping_address)
            
            return handle_response(success, message, 'success' if success else 'error')
        
        elif form_type == 'password' and password_form.validate_on_submit():
            current_password = password_form.current_password.data
            new_password = password_form.new_password.data
            confirm_password = password_form.confirm_password.data

            if new_password != confirm_password:
                return handle_response(False, 'New passwords do not match!', 'error', 'Confirm passwords must match')
            
            if not verify_forgot_hashed_password_match(current_password, current_user.password_hash, current_user.salt):
                return handle_response(False, 'Current password is incorrect.', 'danger', 'Incorrect password')
            
            try:
                success = False
                message = ''
                
                session.pop('_flashes', None)
                success, message = User.update_password(user_id, new_password)

                if not success:
                    flash(message, 'danger')
                    return handle_response(success, message, 'danger')

                # Get user's email
                email = User.get_user_email(user_id)
                if not email:
                    warning_msg = 'Password updated, but no email found for notification.'
                    flash(warning_msg, 'warning')
                    current_app.logger.warning(f"No email found for user ID {user_id} after password update")
                    return handle_response(success, warning_msg, 'warning', redirect_url=url_for('user.user_profile'))
                
                # Prepare and send confirmation email
                user_first_name = User.get_user_first_name_with_id(user_id)
                formatted_time = datetime.now(timezone.utc).strftime('%B %d, %Y at %I:%M %p UTC')
                contact_url = url_for('user.contact_us', _external=True)
                app_name = current_app.config['APP_NAME']
                subject = f"{app_name}: Password Changed"
                # HTML message with inserted contact link
                html_message = f"""
                <html>
                <body>
                    <p>Hello {user_first_name}</p>
                    <p>Your password was changed on <strong>{formatted_time}</strong>.</p>
                    <p>If this wasn't you, please <a href="{contact_url}">contact us</a> immediately.</p>
                    <p>Thanks,</p>
                    <p>The {app_name} Team</p>
                    <img src="cid:logo" alt="Company Logo" style="height: 100px;">
                </body>
                </html>
                """
                # Plain-text version with the same link
                plain_message = f"Your password was changed on {formatted_time}.\nIf this wasn't you, please {contact_url} immediately."

                try:
                    EmailUtility.send_email(
                        recipient_email=email,
                        subject=subject,
                        message=plain_message,
                        html_message=html_message,
                        inline_logo_path="static/images/my_logo.png"
                    )
                    flash('Password updated successfully. A confirmation email has been sent.', 'success')
                    current_app.logger.info(f"Password update email sent to {email} for user ID {user_id}")
                except Exception as e:
                    flash('Password updated, but failed to send confirmation email.', 'warning')
                    current_app.logger.error(f"Failed to send password update email to {email} for user ID {user_id}: {str(e)}")

                return handle_response(success, message, 'success', redirect_url=url_for('user.user_profile'))

            except Exception as e:
                current_app.logger.error(f"Error in update_password for user ID {user_id}: {str(e)}")
                flash(f"Error updating password: {str(e)}", 'error')
                return handle_response(False, str(e), 'danger', redirect_url=url_for('user.user_profile'))

        elif form_type == 'basic_details' and basic_details_form.validate_on_submit():
            # Extract form data
            first_name = basic_details_form.first_name.data
            last_name = basic_details_form.last_name.data
            email = basic_details_form.email.data
            secondary_email = basic_details_form.secondary_email.data
            phone_number = basic_details_form.phone_number.data # New phone number from form

            # Get the current user's ID
            user_id = current_user.id # Assuming current_user is the authenticated user

            # Get the current phone number from the database
            current_db_phone_number = User.get_user_phone_number(user_id)

            # Compare the new phone number with the one in the database
            # This comparison covers:
            # 1. Number changed from something to something else
            # 2. Number changed from something to None/empty
            # 3. Number changed from None/empty to something
            phone_number_changed = (current_db_phone_number != phone_number)

            # If the phone number has changed, disable MFA
            if phone_number_changed:
                mfa_disabled_successfully = User.disable_mfa(user_id)
                if not mfa_disabled_successfully:
                    # Log or handle the case where MFA couldn't be disabled
                    # (e.g., user not found, database error)
                    # You might want to flash an additional warning or adjust the primary message
                    current_app.logger.warning(f"Failed to disable MFA for user {user_id} due to phone number change.")


            # Use the update_basic_details method
            success, message = User.update_basic_details(user_id, first_name, last_name, email, secondary_email, phone_number)

            # If MFA was disabled due to phone number change, append a note to the message
            # This is optional, but provides clearer feedback to the user
            
            session.pop('_flashes', None) # Clear old messages
            if phone_number_changed and success: # Only append if the update itself was successful
                if mfa_disabled_successfully:
                    message += " (MFA has been disabled due to phone number change)"
                else:
                    message += " (Warning: MFA could not be disabled due to phone number change)"

            return handle_response(
                success,
                message,
                'success' if success else 'danger',
                redirect_url=url_for('user.user_profile') if success else None
            )

        # Handle validation errors for AJAX
        if is_ajax:
            errors = (
                home_address_form.errors if form_type == 'home_address' else
                shipping_address_form.errors if form_type == 'shipping_address' else
                password_form.errors if form_type == 'password' else
                basic_details_form.errors if form_type == 'basic_details' else {}
            )
            if errors:
                return jsonify({'success': False, 'message': 'Please correct the error(s) above.', 'category': 'error', 'errors': errors})

        # If POST fails and not AJAX, redirect with error
        flash('Form submission failed', 'error')
        return redirect(url_for('user.user_profile'))

    # Set CSRF token in a cookie
    response.set_cookie(
        'csrf_token',
        csrf_token,
        secure=False,  # Use True in production with HTTPS
        httponly=False,  # Must be False so JavaScript can read it (if needed)
        samesite='Lax'  # Prevents CSRF by limiting cookie sending
    )

    session['csrf_token'] = csrf_token
    current_app.logger.info(f'SESSION cookie --- set at (User Profile) = {csrf_token}\n')

    return response

@blp.route('/home')
def user_home():

    current_user = verify_logged_in_and_active_user()
    if isinstance(current_user, Response):  # If the function returned a redirect (user not logged in or inactive)
        return current_user  # Return email or redirect to login or show an error
    
    if current_user.role == 'admin':
        return redirect(url_for('admin.dashboard'))
    
    else:
        return render_template(relativepath_templates_childviewsprofileprofilehomehtml, user=current_user)

# POST /aj-send-mfa-code → sends verification code
# POST /aj-verify-mfa-aj → verifies user input
# POST /aj-complete-mfa-setup → finalizes MFA setup and cleanup

@blp.route('/aj-send-mfa-code', methods=['POST'])
def send_mfa_code_ajax():
    """
    Handles AJAX requests to send an MFA verification code.
    Receives JSON payload with user_id and phone_number.
    """
    
    ##### --- Process MFA request and Log Helper --- #####
    success, result = process_mfa_request(route=request.endpoint)  # Pass the current endpoint
    if not success:
        current_app.logger.error(f'MFA verification failed: {result.get_json() if hasattr(result, "get_json") else result}')
        return result  # Return the jsonify response with 400 status    
    data = result  # Parsed JSON data
    ##### --- Process MFA request and Log Helper --- #####

    user_id = data.get('user_id')
    phone_number = data.get('phone_number')

    # Check if phone number matches database and handle error response
    normalized_submitted = User.normalize_phone_number(phone_number)
    
    if not normalized_submitted:
        current_app.logger.warning(f"Submitted phone number '{phone_number}' could not be normalized for user {user_id}.")
        return jsonify({
            'success': False,
            'message': 'Add a valid phone number to your general account information.'
        }), 400
    
    # Basic validation (add more robust validation as needed)
    if not all([user_id, phone_number]):
        current_app.logger.warning('Missing user ID or phone number in send_mfa_code_ajax request.')
        return jsonify({'success': False, 'message': 'Missing user ID or phone number'}), 400

    try:
        # Call your User class method to send the MFA code
        # Assuming User.send_mfa returns (True, "Success message") or (False, "Error message")
        success, message = User.send_mfa(user_id, phone_number) 
        
        ##### --- Refresh and Log Helper --- #####
        success, result = refresh_token_and_log(route=request.endpoint)  # Pass the current endpoint
        if not success:
            current_app.logger.error(f'MFA Refresh failed: {result[0].get_json() if hasattr(result[0], "get_json") else result[0]}')
            return result  # Return the jsonify response with 400 status
        new_csrf_token = result  # Parsed token data
        ##### --- Refresh and Log Helper --- #####

        if success:
            return jsonify({'success': True, 'message': message, "new_csrf_token": new_csrf_token}), 200
        else:
            # Return appropriate error status if User.send_mfa indicates a failure
            return jsonify({'success': False, 'message': message}), 400 
    
    except Exception as e:
        current_app.logger.error(f"Error sending MFA code for user {user_id}: {e}", exc_info=True)
        return jsonify({'success': False, 'message': 'An internal server error occurred while sending the code.'}), 500

@blp.route('/aj-verify-mfa-aj', methods=['POST'])
def verify_mfa_code_ajax():
    """
    Handles AJAX POST requests to verify a submitted MFA code.
    Expects JSON payload with 'user_id', 'phone_number', and 'mfa_code'.
    Returns JSON response indicating success or failure, and two_factor_id on success.
    """

    ##### --- Process MFA request and Log Helper --- #####
    success, result = process_mfa_request(route=request.endpoint)  # Pass the current endpoint
    if not success:
        current_app.logger.error(f'MFA verification failed: {result.get_json() if hasattr(result, "get_json") else result}')
        return result  # Return the jsonify response with 400 status    
    data = result  # Parsed JSON data
    ##### --- Process MFA request and Log Helper --- #####

    user_id = data.get('user_id')
    phone_number = data.get('phone_number')
    submitted_code = data.get('mfa_code')

    # Basic validation and type conversion
    if not all([user_id, phone_number, submitted_code]):
        current_app.logger.error('Missing data for MFA verification.')
        return jsonify({'success': False, 'message': 'Missing user ID, phone number, or MFA code'}), 400
    
    try:
        # Unpack the two values returned by TwoFactorCode.verify_code
        two_factor_obj, error_message = TwoFactorCode.verify_code(user_id, phone_number, submitted_code)
        
        
        if two_factor_obj: # If two_factor_obj is not None, it means verification was successful
            # Extract the two_factor_id from the verified object
            two_factor_id = two_factor_obj.id 
            # Use a success message, since error_message would be None on success
            success_message = "MFA code verified successfully!" 
            
            ## --- Refresh and Log Helper --- ##
            success, result = refresh_token_and_log(route=request.endpoint)  # Pass the current endpoint
            if not success:
                current_app.logger.error(f'MFA Refresh failed: {result[0].get_json() if hasattr(result[0], "get_json") else result[0]}')
                return result  # Return the jsonify response with 400 status
            new_csrf_token = result  # Parsed token data
            ## --- Refresh and Log Helper --- ##

            return jsonify({'success': True, 'message': success_message, 'two_factor_id': two_factor_id, "new_csrf_token": new_csrf_token}), 200
        
        else:
            # If two_factor_obj is None, it means verification failed.
            # Use the error_message returned by verify_code.
            return jsonify({'success': False, 'message': error_message or 'Invalid MFA code.'}), 401 # Unauthorized or Bad Request

    except Exception as e:
        current_app.logger.error(f"Error verifying MFA code for user {user_id}, phone {phone_number}: {e}", exc_info=True)
        return jsonify({'success': False, 'message': 'An internal server error occurred during verification.'}), 500

@blp.route('/aj-complete-mfa-setup', methods=['POST'])
def complete_mfa_setup_ajax():
    """
    Handles AJAX POST requests to enable MFA in the database and delete the verified code.
    This route assumes the code has ALREADY been verified by a preceding step.
    Expects JSON payload with 'user_id' and 'two_factor_id'.
    Returns JSON response indicating success or failure.
    """

    ## --- Process MFA request and Log Helper --- ##
    success, result = process_mfa_request(route=request.endpoint)  # Pass the current endpoint
    if not success:
        current_app.logger.error(f'MFA verification failed: {result.get_json() if hasattr(result, "get_json") else result}')
        return result  # Return the jsonify response with 400 status    
    data = result  # Parsed JSON data
    ## --- Process MFA request and Log Helper --- ##

    user_id = data.get('user_id')
    two_factor_id = data.get('two_factor_id')

    if not all([user_id, two_factor_id]):
        current_app.logger.error('Missing data for MFA setup completion.')
        return jsonify({'success': False, 'message': 'Missing user ID or 2FA code ID'}), 400

    try:
        user_id = int(user_id)
        # two_factor_id can be an int or float from JSON, ensure it's int
        two_factor_id = int(two_factor_id)
   
    except (ValueError, TypeError) as e:
        current_app.logger.error(f"Invalid data format for MFA setup completion: {e}")
        return jsonify({'success': False, 'message': 'Invalid data format provided.'}), 400

    try:
        # 1. Enable MFA for the user
        mfa_enabled_success = User.enable_mfa(user_id)
        if not mfa_enabled_success:
            current_app.logger.error(f'Error enabling MFA for user {user_id}.')
            return jsonify({'success': False, 'message': 'Error enabling MFA for user.'}), 500

        # 2. Delete the verified code
        code_deletion_success = TwoFactorCode.delete_verified_code(two_factor_id)
        if not code_deletion_success:
            current_app.logger.error(f'Error deleting 2FA code {two_factor_id} for user {user_id}. This is a non-critical error, MFA is still enabled.')
            return jsonify({
                'success': True, # MFA was enabled despit failure to clear 2FA code.
                'message': 'MFA enabled successfully, but failed to clear 2FA code.',
                'redirect_url': url_for('user.user_profile') # Ensure this URL is correct
            }), 200 # Still return 200 OK because primary goal (MFA enable) was met if not change to jsonify({'success': False, ...}), 500

        current_app.logger.info(f'2FA code verified and MFA enabled for user ID {user_id}')
        return jsonify({
            'success': True,
            'message': 'MFA enabled successfully!',
            'redirect_url': url_for('user.user_profile') # Ensure this URL is correct
        }), 200
    
    except Exception as e:
        current_app.logger.exception(f'Error during MFA setup completion for user {user_id}: {e}')
        return jsonify({'success': False, 'message': f'An error occurred during MFA setup: {str(e)}'}), 500
    

# @blp.route('/block-email', methods=['GET', 'POST'])
# def block_email_route():

#     from utils import handle_response

#     if request.method == 'POST':
#         email_to_block = request.form.get('email', '').strip().lower()

#         if not email_to_block:
#             flash("Please enter an email address.", "warning")
#             return redirect(url_for('block.block_email_route'))

#         result = block_email(email_to_block)

#         if result["success"]:
#             flash(result["message"], "success")
#             current_app.logger.info(f"Blocked email: {email_to_block}")
#         else:
#             flash(result["message"], "warning")
#             current_app.logger.warning(f"Failed to block email: {email_to_block} — {result['message']}")

#         return redirect(url_for('admin.block_email_route'))

#     # GET request
#     try:
#         blocked_emails = get_blocked_email_list()
#         return render_template(relativepath_templates_childviewsadminblockuserhtml, blocked_emails=blocked_emails)
#     except Exception as e:
#         current_app.logger.exception("Failed to retrieve blocked email list.")
#         return handle_response(
#             success=False,
#             message="Unable to load blocked email list.",
#             category="error",
#             redirect_url=url_for('user.user_profile'),
#             status_code=500
#         )