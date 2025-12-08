"""
SecureIT - Digital Signature Platform
Main Flask application for secure document signing with RSA cryptography
"""

from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_login import LoginManager, login_required, current_user
from pymongo import MongoClient
from config import Config
import os

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Initialize MongoDB connection
try:
    client = MongoClient(app.config['MONGODB_URI'], serverSelectionTimeoutMS=5000)
    # Test connection
    client.server_info()
    db = client[app.config['MONGODB_DB_NAME']]
    print("✓ MongoDB connection successful")
except Exception as e:
    print(f"✗ MongoDB connection failed: {e}")
    print("Please check your MONGODB_URI in .env file")
    db = None

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'info'

# Import models
from models.user import UserModel
from models.document import DocumentModel
from models.verification import VerificationModel

# Initialize models
if db is not None:
    user_model = UserModel(db)
    document_model = DocumentModel(db)
    verification_model = VerificationModel(db)
else:
    user_model = None
    document_model = None
    verification_model = None

# User loader for Flask-Login
class User:
    """User class for Flask-Login"""

    def __init__(self, user_data):
        self.id = user_data['_id']
        self.username = user_data['username']
        self.email = user_data['email']
        self.full_name = user_data['full_name']
        self.organization = user_data['organization']
        self.public_key = user_data['public_key']
        self.public_key_fingerprint = user_data['public_key_fingerprint']

    def is_authenticated(self):
        return True

    def is_active(self):
        return True

    def is_anonymous(self):
        return False

    def get_id(self):
        return self.id


@login_manager.user_loader
def load_user(user_id):
    """Load user for Flask-Login session management"""
    if user_model is None:
        return None

    user_data = user_model.get_user_by_id(user_id)
    if user_data:
        return User(user_data)
    return None


# Create upload directories if they don't exist
def create_upload_directories():
    """Create necessary directories for file uploads"""
    directories = [
        app.config['UPLOAD_FOLDER'],
        app.config['SIGNED_FOLDER'],
        app.config['QR_FOLDER']
    ]

    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✓ Created directory: {directory}")


# Import and register blueprints
from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.documents import documents_bp
from routes.signing import signing_bp
from routes.verification import verification_bp

app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(dashboard_bp, url_prefix='/dashboard')
app.register_blueprint(documents_bp, url_prefix='/documents')
app.register_blueprint(signing_bp, url_prefix='/signing')
app.register_blueprint(verification_bp, url_prefix='/verify')


# Main routes
@app.route('/')
def index():
    """Landing page"""
    return render_template('index.html')


@app.errorhandler(404)
def not_found(error):
    """404 error handler"""
    return render_template('errors/404.html'), 404


@app.errorhandler(500)
def internal_error(error):
    """500 error handler"""
    return render_template('errors/500.html'), 500


# Template context processor
@app.context_processor
def inject_app_info():
    """Inject app information into all templates"""
    return {
        'app_name': app.config['APP_NAME'],
        'app_url': app.config['APP_URL']
    }


if __name__ == '__main__':
    # Create upload directories
    create_upload_directories()

    # Check if database is connected
    if db is None:
        print("\n⚠️  WARNING: MongoDB is not connected!")
        print("The application will not work properly without a database.")
        print("Please configure MONGODB_URI in your .env file.\n")

    # Run Flask app
    print(f"\n🚀 Starting {app.config['APP_NAME']}...")
    print(f"📍 Running on: {app.config['APP_URL']}\n")

    app.run(
        debug=True,
        host='0.0.0.0',
        port=8000
    )
