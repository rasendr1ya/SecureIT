"""
QR Code generation and parsing utilities for signature verification
"""

import qrcode
import json
import os
from datetime import datetime
from typing import Dict, Optional


def generate_qr_code(signature_data: Dict[str, str], output_path: str) -> str:
    """
    Generate QR Code from signature metadata

    Args:
        signature_data (dict): Dictionary containing:
            - signature: Base64 encoded digital signature
            - doc_hash: SHA-256 hash of the document
            - signer_fp: Signer's public key fingerprint
            - signed_at: ISO format timestamp
            - verify_url: URL for verification (optional)
        output_path (str): Path to save the QR code image

    Returns:
        str: Path to the generated QR code image

    Note:
        - Uses high error correction level for better reliability
        - QR code contains JSON string with all verification data
        - Can be scanned by any QR reader
    """
    # Convert dictionary to JSON string
    qr_data = json.dumps(signature_data)

    # Create QR Code instance with high error correction
    qr = qrcode.QRCode(
        version=None,  # Auto-size based on data
        error_correction=qrcode.constants.ERROR_CORRECT_H,  # Highest error correction
        box_size=10,
        border=4,
    )

    # Add data and optimize
    qr.add_data(qr_data)
    qr.make(fit=True)

    # Create image
    img = qr.make_image(fill_color="black", back_color="white")

    # Save to file
    img.save(output_path)

    return output_path


def parse_qr_data(qr_string: str) -> Optional[Dict]:
    """
    Parse QR code data string into dictionary

    Args:
        qr_string (str): JSON string from QR code

    Returns:
        dict: Parsed signature data or None if invalid

    Note:
        Expected format:
        {
            "signature": "base64_signature",
            "doc_hash": "sha256_hash",
            "signer_fp": "fingerprint",
            "signed_at": "ISO_timestamp",
            "verify_url": "verification_url"
        }
    """
    try:
        data = json.loads(qr_string)

        # Validate required fields
        required_fields = ['signature', 'doc_hash', 'signer_fp', 'signed_at']
        if not all(field in data for field in required_fields):
            return None

        return data
    except json.JSONDecodeError:
        return None


def create_signature_metadata(
    signature: str,
    document_hash: str,
    signer_fingerprint: str,
    signer_name: str,
    organization: str,
    verify_url: str = ""
) -> Dict[str, str]:
    """
    Create signature metadata dictionary for QR code

    Args:
        signature (str): Base64 encoded signature
        document_hash (str): SHA-256 hash of document
        signer_fingerprint (str): Signer's public key fingerprint
        signer_name (str): Full name of signer
        organization (str): Signer's organization
        verify_url (str): URL for verification page

    Returns:
        dict: Signature metadata for QR code generation
    """
    return {
        'signature': signature,
        'doc_hash': document_hash,
        'signer_fp': signer_fingerprint,
        'signer_name': signer_name,
        'organization': organization,
        'signed_at': datetime.utcnow().isoformat() + 'Z',
        'verify_url': verify_url
    }


def validate_qr_data(data: Dict) -> bool:
    """
    Validate QR code data structure

    Args:
        data (dict): Parsed QR code data

    Returns:
        bool: True if data structure is valid
    """
    required_fields = ['signature', 'doc_hash', 'signer_fp', 'signed_at']

    # Check all required fields exist
    if not all(field in data for field in required_fields):
        return False

    # Check data types
    if not all(isinstance(data[field], str) for field in required_fields):
        return False

    # Check signature is not empty
    if not data['signature'] or not data['doc_hash'] or not data['signer_fp']:
        return False

    return True
