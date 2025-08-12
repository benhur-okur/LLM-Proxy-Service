from cryptography.fernet import Fernet
from flask import current_app


def encrypt_api_key(plain_text_key: str) -> str:
    """Encrypts the API key for secure storage"""
    key = current_app.config['MASTER_ENCRYPTION_KEY']
    fernet = Fernet(key.encode())
    return fernet.encrypt(plain_text_key.encode()).decode()


def decrypt_api_key(encrypted_key: str) -> str:
    """Decrypts the stored encrypted API key"""
    key = current_app.config['MASTER_ENCRYPTION_KEY']
    fernet = Fernet(key.encode())
    return fernet.decrypt(encrypted_key.encode()).decode()
