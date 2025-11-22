from cryptography.fernet import Fernet
import os
import base64
import hashlib

# Generate encryption key from SECRET_KEY
def get_encryption_key():
    secret = os.getenv('SECRET_KEY', 'dev-secret-key')
    # Create a valid Fernet key from the secret
    key = base64.urlsafe_b64encode(hashlib.sha256(secret.encode()).digest())
    return key

_cipher_suite = None

def get_cipher():
    global _cipher_suite
    if _cipher_suite is None:
        _cipher_suite = Fernet(get_encryption_key())
    return _cipher_suite

def encrypt_data(data):
    """Encrypt sensitive data"""
    if not data:
        return None
    cipher = get_cipher()
    encrypted = cipher.encrypt(data.encode())
    return encrypted.decode()

def decrypt_data(encrypted_data):
    """Decrypt sensitive data"""
    if not encrypted_data:
        return None
    try:
        cipher = get_cipher()
        decrypted = cipher.decrypt(encrypted_data.encode())
        return decrypted.decode()
    except Exception as e:
        print(f"Decryption error: {e}")
        return None
