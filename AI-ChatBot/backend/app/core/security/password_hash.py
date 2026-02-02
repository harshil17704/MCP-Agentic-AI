from passlib.context import CryptContext

context = CryptContext(schemes=["sha256_crypt"], deprecated = "auto")

class PasswordHash:
    """
    Security class for hashing and verifying passwords using the configured
    password hashing context.

    This class provides:
    - `hash()` for generating a secure hash from a plaintext password.
    - `verify()` for validating a plaintext password against a stored hash.
    """
    # Static method to hash password
    @staticmethod
    def hash(password : str):
        return context.hash(password)

    # Static method to verify password
    @staticmethod
    def verify(password : str, hashed_password : str):
        return context.verify(password, hashed_password)
