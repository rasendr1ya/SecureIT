"""
Cryptographic utilities for SecureIT Digital Signature Platform
Implements RSA key generation, digital signing, and signature verification
"""

from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.backends import default_backend
import hashlib
import base64


def generate_key_pair(password: str) -> tuple:
    """
    Generate RSA key pair (2048-bit) for digital signatures

    Args:
        password (str): Password to encrypt the private key

    Returns:
        tuple: (private_pem, public_pem, fingerprint)
            - private_pem: Encrypted private key in PEM format (bytes)
            - public_pem: Public key in PEM format (bytes)
            - fingerprint: SHA-256 hash of public key (first 16 chars)
    """
    # Generate private key (2048-bit RSA)
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
        backend=default_backend()
    )

    # Serialize private key (encrypted with password)
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.BestAvailableEncryption(password.encode())
    )

    # Generate public key
    public_key = private_key.public_key()
    public_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )

    # Generate public key fingerprint (SHA-256 hash, first 16 chars)
    fingerprint = hashlib.sha256(public_pem).hexdigest()[:16]

    return private_pem, public_pem, fingerprint


def load_private_key(private_pem: bytes, password: str):
    """
    Load and decrypt private key from PEM format

    Args:
        private_pem (bytes): Encrypted private key in PEM format
        password (str): Password to decrypt the private key

    Returns:
        Private key object

    Raises:
        ValueError: If password is incorrect or key format is invalid
    """
    try:
        private_key = serialization.load_pem_private_key(
            private_pem,
            password=password.encode(),
            backend=default_backend()
        )
        return private_key
    except Exception as e:
        raise ValueError(f"Failed to load private key: {str(e)}")


def load_public_key(public_pem: bytes):
    """
    Load public key from PEM format

    Args:
        public_pem (bytes): Public key in PEM format

    Returns:
        Public key object

    Raises:
        ValueError: If key format is invalid
    """
    try:
        public_key = serialization.load_pem_public_key(
            public_pem,
            backend=default_backend()
        )
        return public_key
    except Exception as e:
        raise ValueError(f"Failed to load public key: {str(e)}")


def hash_document(file_path: str) -> str:
    """
    Generate SHA-256 hash of document for integrity verification

    Args:
        file_path (str): Path to the document file

    Returns:
        str: Hexadecimal SHA-256 hash of the document
    """
    sha256_hash = hashlib.sha256()

    # Read file in chunks to handle large files efficiently
    with open(file_path, 'rb') as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)

    return sha256_hash.hexdigest()


def hash_bytes(data: bytes) -> str:
    """
    Generate SHA-256 hash of bytes data

    Args:
        data (bytes): Data to hash

    Returns:
        str: Hexadecimal SHA-256 hash
    """
    return hashlib.sha256(data).hexdigest()


def sign_document_hash(private_key, document_hash: str) -> str:
    """
    Sign document hash with RSA private key using PSS padding

    Args:
        private_key: RSA private key object
        document_hash (str): SHA-256 hash of the document (hex string)

    Returns:
        str: Base64 encoded signature

    Note:
        Uses PSS (Probabilistic Signature Scheme) padding for better security
    """
    # Sign the hash using PSS padding
    signature = private_key.sign(
        document_hash.encode(),
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )

    # Return base64 encoded signature for easy storage/transmission
    return base64.b64encode(signature).decode('utf-8')


def verify_signature(public_key, signature_b64: str, document_hash: str) -> bool:
    """
    Verify digital signature using RSA public key

    Args:
        public_key: RSA public key object
        signature_b64 (str): Base64 encoded signature
        document_hash (str): SHA-256 hash of the document (hex string)

    Returns:
        bool: True if signature is valid, False otherwise

    Note:
        - Verifies that the signature was created by the corresponding private key
        - Verifies that the document hasn't been modified (hash matches)
    """
    try:
        # Decode base64 signature
        signature = base64.b64decode(signature_b64)

        # Verify signature
        public_key.verify(
            signature,
            document_hash.encode(),
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        return True
    except Exception as e:
        print(f"Signature verification failed: {e}")
        return False


def get_public_key_fingerprint(public_pem: bytes) -> str:
    """
    Calculate fingerprint of a public key

    Args:
        public_pem (bytes): Public key in PEM format

    Returns:
        str: SHA-256 fingerprint (first 16 characters)
    """
    return hashlib.sha256(public_pem).hexdigest()[:16]


def export_private_key(private_key, password: str) -> bytes:
    """
    Export private key to PEM format with password encryption

    Args:
        private_key: RSA private key object
        password (str): Password to encrypt the private key

    Returns:
        bytes: Encrypted private key in PEM format
    """
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.BestAvailableEncryption(password.encode())
    )
    return private_pem


def export_public_key(public_key) -> bytes:
    """
    Export public key to PEM format

    Args:
        public_key: RSA public key object

    Returns:
        bytes: Public key in PEM format
    """
    public_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )
    return public_pem
