"""
Encryption utilities for storing sensitive data
AES-256-GCM encryption
"""
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
import os
import base64

from src.config import settings


def encrypt_token(token: str) -> str:
    """
    Encrypt access token using AES-256
    Returns base64 encoded ciphertext
    To be properly implemented with complete KDF
    """
    # TODO: Implement full AES-256-GCM encryption
    return base64.b64encode(token.encode()).decode()


def decrypt_token(encrypted_token: str) -> str:
    """
    Decrypt access token
    """
    # TODO: Implement full AES-256-GCM decryption
    return base64.b64decode(encrypted_token.encode()).decode()
