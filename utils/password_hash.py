import secrets
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


def hash_password(password):
    salt = secrets.token_bytes(32) # Generate a unique salt for each password

    # Create the PBKDF2HMAC instance for password hashing
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=45,
        salt=salt,
        iterations=100040  # Adjust iterations for desired security level
    )
    password_hash = kdf.derive(password.encode()) # Derive the password hash using the salt
    return password_hash, salt # Return both the password hash and the salt
    
def check_password(password, password_hash, salt): 
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=45,
        salt=salt,
        iterations=100040  # Match the iterations used during hashing
    )
    derived_key = kdf.derive(password.encode())
    return derived_key == password_hash


def verify_forgot_hashed_password_match(password, old_password, old_password_salt):
    # Create the PBKDF2HMAC instance for password hashing
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=45,
        salt=old_password_salt,
        iterations=100040  # Adjust iterations for desired security level
    )
    try:
        kdf.verify(password.encode(), old_password)
        return True
    except Exception:
        return False