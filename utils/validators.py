"""
Input validation utilities for security and data integrity
"""

import os
import re
from werkzeug.utils import secure_filename
from typing import Optional


def validate_email(email: str) -> bool:
    """
    Validate email address format

    Args:
        email (str): Email address to validate

    Returns:
        bool: True if valid email format
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_username(username: str) -> tuple:
    """
    Validate username format

    Args:
        username (str): Username to validate

    Returns:
        tuple: (is_valid: bool, error_message: str)

    Rules:
        - 3-50 characters
        - Alphanumeric and underscores only
        - Must start with letter
    """
    if not username:
        return False, "Username is required"

    if len(username) < 3:
        return False, "Username must be at least 3 characters"

    if len(username) > 50:
        return False, "Username must not exceed 50 characters"

    if not username[0].isalpha():
        return False, "Username must start with a letter"

    if not re.match(r'^[a-zA-Z0-9_]+$', username):
        return False, "Username can only contain letters, numbers, and underscores"

    return True, ""


def validate_password(password: str) -> tuple:
    """
    Validate password strength

    Args:
        password (str): Password to validate

    Returns:
        tuple: (is_valid: bool, error_message: str)

    Rules:
        - Minimum 8 characters
        - At least one uppercase letter
        - At least one lowercase letter
        - At least one number
    """
    if not password:
        return False, "Password is required"

    if len(password) < 8:
        return False, "Password must be at least 8 characters"

    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"

    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter"

    if not re.search(r'\d', password):
        return False, "Password must contain at least one number"

    return True, ""


def validate_file_extension(filename: str, allowed_extensions: set) -> bool:
    """
    Validate file extension

    Args:
        filename (str): Filename to validate
        allowed_extensions (set): Set of allowed extensions (e.g., {'pdf'})

    Returns:
        bool: True if file has allowed extension
    """
    if '.' not in filename:
        return False

    extension = filename.rsplit('.', 1)[1].lower()
    return extension in allowed_extensions


def validate_file_size(file_size: int, max_size: int) -> bool:
    """
    Validate file size

    Args:
        file_size (int): File size in bytes
        max_size (int): Maximum allowed size in bytes

    Returns:
        bool: True if file size is within limit
    """
    return 0 < file_size <= max_size


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename to prevent path traversal and other attacks

    Args:
        filename (str): Original filename

    Returns:
        str: Sanitized filename
    """
    # Use Werkzeug's secure_filename
    sanitized = secure_filename(filename)

    # Additional sanitization: remove any remaining special characters
    sanitized = re.sub(r'[^\w\s.-]', '', sanitized)

    return sanitized


def validate_pdf_file(file) -> tuple:
    """
    Validate uploaded PDF file

    Args:
        file: FileStorage object from Flask request

    Returns:
        tuple: (is_valid: bool, error_message: str)
    """
    if not file:
        return False, "No file provided"

    if file.filename == '':
        return False, "No file selected"

    # Check file extension
    if not validate_file_extension(file.filename, {'pdf'}):
        return False, "Only PDF files are allowed"

    # Check file content type
    if file.content_type != 'application/pdf':
        return False, "Invalid file type. Only PDF files are accepted"

    return True, ""


def validate_required_field(value: Optional[str], field_name: str) -> tuple:
    """
    Validate required field

    Args:
        value (str): Field value
        field_name (str): Name of field for error message

    Returns:
        tuple: (is_valid: bool, error_message: str)
    """
    if not value or (isinstance(value, str) and not value.strip()):
        return False, f"{field_name} is required"

    return True, ""


def validate_text_length(text: str, field_name: str, min_length: int = 1, max_length: int = 1000) -> tuple:
    """
    Validate text field length

    Args:
        text (str): Text to validate
        field_name (str): Name of field
        min_length (int): Minimum length
        max_length (int): Maximum length

    Returns:
        tuple: (is_valid: bool, error_message: str)
    """
    if not text:
        text = ""

    length = len(text.strip())

    if length < min_length:
        return False, f"{field_name} must be at least {min_length} characters"

    if length > max_length:
        return False, f"{field_name} must not exceed {max_length} characters"

    return True, ""
