def get_user_credentials(form):
    """
    Extract email and password from the submitted form.
    """
    email = form.email.data
    password = form.password.data
    return email, password