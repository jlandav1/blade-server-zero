import random
from extensions import twilio
from flask_smorest import Blueprint
from datetime import datetime, timedelta, timezone
from twilio.twiml.messaging_response import MessagingResponse
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt, unset_jwt_cookies
from models import User, Item, TwoFactorCode, HomeAddress, ShippingAddress, BlacklistToken
from forms import PasswordChangeForm, HomeAddressForm, ShippingAddressForm, BasicDetailsForm
from flask import session, abort, make_response, render_template, jsonify, redirect, Response, url_for, flash, request, current_app
from utils import verify_admin_logged_in_and_active, get_authenticated_user, generate_csrf_token, verify_jwt_token, verify_forgot_hashed_password_match, roles_required, verify_logged_in_and_active_user, validate_email_format, process_mfa_request, refresh_token_and_log, block_email, get_blocked_email_list
from proj_routes import relativepath_templates_childviewsadmindashboardhtml, relativepath_templates_childviewsadminblockuserhtml, relativepath_templates_childviewsadminlistusershtml, relativepath_templates_childviewsprofileadminprofilehtml, relativepath_templates_childviewsprofileprofilehomehtml

blp = Blueprint('admin', __name__)

@blp.route('/list-users')
def list_users():

    current_user = verify_admin_logged_in_and_active()
    if isinstance(current_user, Response):  # If the function returned a redirect (user not logged in or inactive)
        return current_user  # Redirect to login or show an error

    user_email = current_user

    current_user = User.find_by_email(user_email)

    # Get user's first name to personalize dashboard
    user_name = User.get_user_first_name_with_email(user_email)
    
    try:
        # Request all users from the database
        users = User.get_users()  
        
        if users is None:
            flash("Error fetching users.", "error")
            return redirect(url_for('admin.list_users'))
        
        # Structure the data properly with user and last_login
        user_data = []
        for user in users:
            formatted_last_login = user.last_login.strftime('%m-%d-%Y') if user.last_login else 'No login recorded'
            user_data.append({
                'user': user,  # User object - attributes will be accessed in the jinja template
                'last_login': formatted_last_login  # Format the last login date or show 'No login recorded'
            })

        # Return the rendered template with serialized user data
        return render_template(relativepath_templates_childviewsadminlistusershtml, users=user_data, user_name=user_name)
    except Exception as e:
        # Handle any exceptions that might occur
        current_app.logger.error(f"An error occurred: {str(e)}")
        return jsonify({"error": "An unexpected error occurred."}), 500

@blp.route('/dashboard')
def dashboard():
    current_user = verify_admin_logged_in_and_active()
    if isinstance(current_user, Response):  # If the function returned a redirect (user not logged in or inactive)
        return current_user  # Redirect to login or show an error

    user_email = current_user

    # Get user's first name to personalize dashboard
    user_name = User.get_user_first_name_with_email(user_email)

    # Fetch basic data for the dashboard
    total_users = User.query.count()
    total_items = Item.query.count()

    # Fetch recent orders or other data (simplified in your example)
    recent_orders = "Car Radio"
    top_selling_items = "Baby Chairs"
    
    # Render the dashboard template and pass the necessary data
    return render_template(
        relativepath_templates_childviewsadmindashboardhtml,
        total_users=total_users,
        total_items=total_items,
        recent_orders=recent_orders,
        top_selling_items=top_selling_items,
        user_name=user_name 
    )

@blp.route('/profile', methods=['GET', 'POST'])
def admin_profile():
    current_user = verify_admin_logged_in_and_active()
    if isinstance(current_user, Response):  # If the function returned a redirect (user not logged in or inactive)
        return current_user  # Return email or redirect to login or show an error

    current_user = User.find_by_email(current_user)

    user_id = current_user.id
    
    phone_number = User.get_user_phone_number(user_id=user_id)
    
    if not phone_number:
        phone_number = "Not provided"

    user_data = {
        'first_name': current_user.first_name,
        'last_name': current_user.last_name,
        'email': current_user.email,
        'secondary_email': current_user.secondary_email or '',
        'role': current_user.role,
        'phone_number': phone_number or '',
    }

    # Fetch existing addresses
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

    # Render the template with the form and CSRF token
    
    # Generate CSRF token
    session.pop('_flashes', None) #clear flashed messages
    csrf_token = generate_csrf_token()
    response = make_response( 
        render_template(
            relativepath_templates_childviewsprofileadminprofilehtml,
            csrf_access_token=csrf_token,
            user_id = user_id, # mfa
            mfa_enabled=User.is_mfa_enabled(user_id=user_id), # mfa
            user_email = current_user.email,
            user_data = user_data,
            phone_number=phone_number, # mfa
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
            return redirect(url_for('admin.admin_profile')) if success else None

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
            
            session.pop('_flashes', None)
            success, message = User.update_password(user_id, new_password)
            return handle_response(success, message, 'success' if success else 'danger', redirect_url=url_for('admin.admin_profile') if success else None)

        elif form_type == 'basic_details' and basic_details_form.validate_on_submit():
            # Extract form data
            first_name = basic_details_form.first_name.data
            last_name = basic_details_form.last_name.data
            email = basic_details_form.email.data
            secondary_email = basic_details_form.secondary_email.data
            phone_number = basic_details_form.phone_number.data

            # Get the current user's ID
            user_id = current_user.id 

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
                    # onsider adding a flash warning or adjust the primary message
                    current_app.logger.warning(f"Failed to disable MFA for user {user_id} due to phone number change.")

            # Use the update_basic_details method
            success, message = User.update_basic_details(user_id, first_name, last_name, email, secondary_email, phone_number)

            # If MFA was disabled due to phone number change, append a note to the message            
            session.pop('_flashes', None) # Clear old messages
            if phone_number_changed and success: # Only append if the update itself was successful
                if mfa_disabled_successfully:
                    message += " (Text authentification disabled because phone number changed)"
                else:
                    message += " (Warning: Text authentification could not be disabled due to phone number change)"

            return handle_response(
                success,
                message,
                'success' if success else 'danger',
                redirect_url=url_for('admin.admin_profile') if success else None)
 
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
        return redirect(url_for('admin.admin_profile'))

    # Set CSRF token in a cookie
    response.set_cookie(
        'csrf_token',
        csrf_token,
        httponly=False,
        secure=False,
        samesite='Lax'
    )
    session['csrf_token'] = csrf_token
    current_app.logger.info(f'SESSION cookie --- set at (User Profile) = {csrf_token}\n')

    return response

@blp.route('/home')
def admin_home():
    current_user = verify_logged_in_and_active_user()
    if isinstance(current_user, Response):  # If the function returned a redirect (user not logged in or inactive)
        return current_user  # Return email or redirect to login or show an error
    
    if current_user.role == 'admin':
        return redirect(url_for('admin.dashboard'))
    
    else:
        return render_template(relativepath_templates_childviewsprofileprofilehomehtml, user=current_user)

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
        # Call your Users class method to send the MFA code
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
                'redirect_url': url_for('admin.admin_profile') # Ensure this URL is correct
            }), 200 # Still return 200 OK because primary goal (MFA enable) was met if not change to jsonify({'success': False, ...}), 500

        current_app.logger.info(f'2FA code verified and MFA enabled for user ID {user_id}')
        return jsonify({
            'success': True,
            'message': 'MFA enabled successfully!',
            'redirect_url': url_for('admin.admin_profile') # Ensure this URL is correct
        }), 200
    
    except Exception as e:
        current_app.logger.exception(f'Error during MFA setup completion for user {user_id}: {e}')
        return jsonify({'success': False, 'message': f'An error occurred during MFA setup: {str(e)}'}), 500

# Route to handle incoming SMS (if the user texts back the code)
@blp.route("/sms", methods=["POST"])
def sms_reply():
    # Validate the Twilio request using TwilioClient
    if not twilio.validate_twilio_request():
        current_app.logger.warning(f'Invalid Twilio request received at /sms: {request.url}')
        return "Invalid request", 403

    # Process the incoming message
    incoming_msg = request.form.get("Body", "").strip()
    user_phone = request.form.get("From")
    stored_code = session.get("2fa_code")
    stored_phone = session.get("2fa_phone_number")

    # Create a TwiML response
    resp = MessagingResponse()

    if not stored_code or not stored_phone:
        current_app.logger.warning(f'No 2FA code or phone number found in session for incoming message from {user_phone}.')
        resp.message("No 2FA session found. Please start the verification process again.")
        return str(resp)

    if user_phone != stored_phone:
        current_app.logger.warning(f'Phone number mismatch: {user_phone} does not match stored {stored_phone}.')
        resp.message("Phone number does not match the verification session.")
        return str(resp)

    if incoming_msg == stored_code:
        current_app.logger.info(f'2FA code verified successfully for phone {user_phone}.')
        resp.message("2FA code verified successfully!")
        session.pop("2fa_code", None)  # Clear the code after verification
        session.pop("2fa_phone_number", None)  # Clear the phone number
    else:
        current_app.logger.info(f'Invalid 2FA code received from {user_phone}: {incoming_msg}.')
        resp.message("Invalid 2FA code. Please try again.")

    return str(resp)

@blp.route('/block-email', methods=['GET', 'POST'])
def block_email_route():
    
    from utils import handle_response
    from models.blocked import unblock_email_value

    current_user = verify_admin_logged_in_and_active()
    if isinstance(current_user, Response):  # If the function returned a redirect (user not logged in or inactive)
        return current_user  # Redirect to login or show an error
    
    if request.method == 'POST':
        email_to_block = request.form.get('email', '').strip().lower()
        unblock_email = request.form.get('unblock_email', '').strip().lower()

        if unblock_email:
            # Handle Unblock Request
            try:
                success = unblock_email_value(unblock_email)
                if success:
                    flash(f"{unblock_email} has been unblocked.", "success")
                    current_app.logger.info(f"Unblocked email: {unblock_email}")
                else:
                    flash(f"{unblock_email} was not found in the blocked list.", "warning")
            except Exception as e:
                flash('Failed to unblock email.', 'danger')
                current_app.logger.exception(f"Unblocking failed for {unblock_email}: {str(e)}")
            return redirect(url_for('admin.block_email_route'))

        if not email_to_block:
            flash("Please enter an email address to block.", "warning")
            return redirect(url_for('admin.block_email_route'))

        result = block_email(email_to_block)
        if result["success"]:
            flash(result["message"], "success")
            current_app.logger.info(f"Blocked email: {email_to_block}")
        else:
            flash(result["message"], "warning")
            current_app.logger.warning(f"Block failed: {result['message']}")

        return redirect(url_for('admin.block_email_route'))

    # GET request
    try:
        blocked_emails = get_blocked_email_list()
        return render_template(relativepath_templates_childviewsadminblockuserhtml, blocked_emails=blocked_emails)
    except Exception as e:
        current_app.logger.exception("Failed to retrieve blocked email list.")
        return handle_response(
            success=False,
            message="Unable to load blocked email list.",
            category="error",
            redirect_url=url_for('user.user_profile'),
            status_code=500
        )
    
