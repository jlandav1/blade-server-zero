from flask import jsonify, flash, redirect, render_template, request, make_response, url_for
from utils import generate_csrf_token 
import json

# Response handler function
def handle_response(success, message, category, redirect_url=None, errors=None, template_name=None, template_context=None, status_code=None):
    """
    Handles both AJAX and regular HTTP responses for Flask applications.
    Returns a Flask Response object to allow.
    """
    
    # Initialize a response variable outside the if/else blocks
    response = None 
    final_status_code = None

    if request.is_json or 'X-Requested-With' in request.headers:
        # --- AJAX Request Handling ---
        final_status_code = status_code if status_code is not None else (200 if success else 400)
        
        response_data = {
            'success': success,
            'message': message,
            'category': category
        }
        if errors:
            response_data['errors'] = errors
        if redirect_url:
            response_data['redirect_url'] = redirect_url
        
        # Create a Flask Response object explicitly for JSON
        response = make_response(jsonify(response_data))
        response.status_code = final_status_code

    else:
        # --- Regular HTTP Request Handling ---           
        if errors:
            for field, error_list in errors.items():
                for error in error_list:
                    flash(f"{field.replace('_', ' ').title()}: {error}", 'error')
        
        if success and redirect_url:
            final_status_code = status_code if status_code is not None else 302
            # For redirects, make_response(redirect(url)) already creates a Response object
            response = make_response(redirect(redirect_url))
            response.status_code = final_status_code
        
        elif template_name:
            final_status_code = status_code if status_code is not None else (200 if success else 400)
            context = template_context if template_context is not None else {}
            # Create a Flask Response object explicitly for rendered template
            response_html = render_template(template_name, **context)
            response = make_response(response_html)
            response.status_code = final_status_code
            
        else:
            flash("An internal error occurred: No redirect or template specified.", "error")
            # Create a Flask Response object for the fallback redirect
            response = make_response(redirect('/'))
            response.status_code = 500

    # --- Attach CSRF Token Cookie to the Response Object ---
    if response: # Ensure response object exists
        new_token = generate_csrf_token() # Get the new CSRF token

        response.set_cookie(
            'csrf_token',
            new_token,
            secure=False,  # Set to True in production with HTTPS!
            httponly=False,  # Keep False if JS needs to read it
            samesite='Lax'
        )

        # If it's an AJAX/JSON response, also embed the token in the JSON body
        # Check if it's a JSON response and not a redirect (302)
        if response.is_json and response.status_code not in [301, 302, 303, 307, 308]:
             try:
                 response_data = response.get_json() # Get the parsed JSON data
                 response_data['new_csrf_token'] = new_token # Add the token
                 response.set_data(json.dumps(response_data)) # Update the response body
             except ValueError: # If get_json() fails (e.g., malformed JSON)
                 pass # Or log an error

    return response


# (OLD) Response handler function
# def handle_response (success, message, category, redirect_url=None, errors=None, template_name=None, template_context=None, status_code=None):
#     """
#     Handles both AJAX and regular HTTP responses for Flask applications,
#     centralizing response logic and ensuring proper Flask Response object creation.

#     Args:
#         success (bool): Indicates whether the operation (e.g., form submission, API call) was successful.
#                         This influences the default `status_code` and message `category`.
#         message (str): A human-readable message intended for the user or client.
#                        For regular requests, this is typically flashed. For AJAX, it's included in the JSON response.
#                        Example: "Your item has been saved successfully!" or "Please correct the form errors."
#         category (str): A string indicating the type or severity of the message.
#                         Common values include 'success', 'error', 'warning', 'info'.
#                         This is primarily used for Flask's `flash` messaging and can be used by the frontend
#                         to style messages appropriately.
#         redirect_url (str, optional): The URL to redirect the user to after a successful operation for
#                                       **regular HTTP requests**. If provided and `success` is True,
#                                       a `HTTP 302 Found` (or specified `status_code`) redirect response is returned.
#                                       For AJAX requests, this URL is included in the JSON response for client-side redirection.
#         errors (dict, optional): A dictionary containing validation or other specific errors.
#                                  Keys should typically be field names (strings) and values should be lists of error
#                                  messages (strings) related to that field.
#                                  Example: `{'item_name': ['This field is required'], 'price': ['Must be a number']}`.
#                                  For regular requests, these are typically flashed. For AJAX, they are included in the JSON.
#         template_name (str, optional): The name of the Jinja2 template file to render (e.g., 'items/edit.html').
#                                        This argument is used for **regular HTTP requests** when a redirect is not desired
#                                        (e.g., re-rendering a form with validation errors).
#                                        If provided, the function will return a rendered HTML response.
#         template_context (dict, optional): A dictionary of variables to pass as context to the `template_name`.
#                                           These variables will be accessible within the Jinja2 template.
#                                           Example: `{'form': my_form_instance, 'item': item_object}`.
#                                           Only applicable when `template_name` is provided.
#         status_code (int, optional): The HTTP status code to return with the response.
#                                      If not provided, a default status code is determined based on `success` and
#                                      the type of request/response:
#                                      - For successful AJAX responses: 200 OK.
#                                      - For erroneous AJAX responses: 400 Bad Request.
#                                      - For successful regular HTTP redirects: 302 Found.
#                                      - For regular HTTP renders (e.g., displaying a form with errors): 200 OK or 400 Bad Request.

#     Returns:
#         flask.Response: A Flask Response object configured with the appropriate data, headers,
#                         status code, and potentially a CSRF token cookie.
#     """
    
#     if request.is_json or 'X-Requested-With' in request.headers:
#         # --- AJAX Request Handling ---
#         # The status code for AJAX is explicitly set or defaults to 200 for success, 400 for failure.
#         # This allows the JavaScript to interpret the response correctly.
#         final_status_code = status_code if status_code is not None else (200 if success else 400)
        
#         response_data = {
#             'success': success,
#             'message': message,
#             'category': category
#         }
#         if errors:
#             response_data['errors'] = errors
#         if redirect_url:
#             response_data['redirect_url'] = redirect_url # AJAX might also use redirect_url for JS navigation
        
#         return jsonify(response_data), final_status_code
#     else:
#         # --- Regular HTTP Request Handling ---
        
#         # Flash the main message
#         flash(message, category)
        
#         # If there are field-specific errors, flash them as well, formatted nicely
#         if errors:
#             for field, error_list in errors.items():
#                 for error in error_list:
#                     # 'replace' makes 'item_name' into 'Item Name', etc.
#                     flash(f"{field.replace('_', ' ').title()}: {error}", 'error')
        
#         # Handle redirection for successful regular requests
#         if success and redirect_url:
#             final_status_code = status_code if status_code is not None else 302 # Default to 302 for redirect
#             return redirect(redirect_url), final_status_code
        
#         # If not redirecting, or if it's a non-success (e.g., validation error on a non-AJAX form),
#         # render the specified template with the provided context.
#         elif template_name:
#             final_status_code = status_code if status_code is not None else (200 if success else 400)
#             # Ensure template_context is a dictionary
#             context = template_context if template_context is not None else {}
#             return render_template(template_name, **context), final_status_code
            
#         else:
#             # Fallback if no redirect or template specified for a regular request
#             # This indicates an incomplete call to handle_response for non-AJAX
#             flash("An internal error occurred: No redirect or template specified.", "error")
#             return redirect('/'), 500 # Redirect to a safe fallback page or raise an error
        
