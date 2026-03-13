from flask import redirect, url_for, request


def handle_redirect(access_token, redirect_destination):
    """ Handles the redirect after successful login """
    from utils import set_access_cookies
    
    # Dynamically generate the redirect URL based on the provided destination
    response = redirect(url_for(redirect_destination))  # Use the passed redirect_destination here
    set_access_cookies(response, access_token)  # Set the JWT token as a cookie

    # Check if there's a 'next' URL in the request args and redirect to it if available
    next_url = request.args.get('next')
    if next_url:
        return redirect(next_url)
    else:
        return response  # Default redirect to the specified destination
