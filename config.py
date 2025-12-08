import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Application configuration"""

    # Flask
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')

    # MongoDB
    MONGODB_URI = os.getenv('MONGODB_URI')
    MONGODB_DB_NAME = os.getenv('MONGODB_DB_NAME', 'secureit')

    # Upload folders
    UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', 'storage/uploads')
    SIGNED_FOLDER = os.getenv('SIGNED_FOLDER', 'storage/signed_documents')
    QR_FOLDER = os.getenv('QR_FOLDER', 'storage/qr_codes')
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH', 10485760))

    # Application
    APP_NAME = os.getenv('APP_NAME', 'SecureIT')
    APP_URL = os.getenv('APP_URL', 'http://localhost:8000')

    # Security
    SESSION_COOKIE_SECURE = os.getenv('SESSION_COOKIE_SECURE', 'False') == 'True'
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'

    # Allowed extensions
    ALLOWED_EXTENSIONS = {'pdf'}
