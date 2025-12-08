"""
Authentication routes: register, login, logout
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session, send_file
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.crypto import generate_key_pair
from utils.validators import validate_email, validate_username, validate_password, validate_required_field
from io import BytesIO

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """User registration with RSA key pair generation"""

    # Redirect if already logged in
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        # Get form data
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        full_name = request.form.get('full_name', '').strip()
        organization = request.form.get('organization', '').strip()

        # Import models
        from app import user_model

        # Validate inputs
        is_valid, error = validate_required_field(username, 'Username')
        if not is_valid:
            flash(error, 'danger')
            return render_template('auth/register.html')

        is_valid, error = validate_username(username)
        if not is_valid:
            flash(error, 'danger')
            return render_template('auth/register.html')

        is_valid, error = validate_required_field(email, 'Email')
        if not is_valid:
            flash(error, 'danger')
            return render_template('auth/register.html')

        if not validate_email(email):
            flash('Invalid email format', 'danger')
            return render_template('auth/register.html')

        is_valid, error = validate_password(password)
        if not is_valid:
            flash(error, 'danger')
            return render_template('auth/register.html')

        if password != confirm_password:
            flash('Passwords do not match', 'danger')
            return render_template('auth/register.html')

        is_valid, error = validate_required_field(full_name, 'Full name')
        if not is_valid:
            flash(error, 'danger')
            return render_template('auth/register.html')

        is_valid, error = validate_required_field(organization, 'Organization')
        if not is_valid:
            flash(error, 'danger')
            return render_template('auth/register.html')

        # Check if user already exists
        if user_model.user_exists(username=username, email=email):
            flash('Username or email already exists', 'danger')
            return render_template('auth/register.html')

        try:
            # Generate RSA key pair
            private_pem, public_pem, fingerprint = generate_key_pair(password)

            # Create user in database
            user_id = user_model.create_user(
                username=username,
                email=email,
                password=password,
                full_name=full_name,
                organization=organization,
                public_key=public_pem,
                public_key_fingerprint=fingerprint
            )

            if user_id:
                # Store private key in session for download
                session['private_key'] = private_pem.decode('utf-8')
                session['username'] = username
                session['key_fingerprint'] = fingerprint

                flash('Account created successfully! Please download your private key.', 'success')
                return redirect(url_for('auth.download_key'))
            else:
                flash('Error creating account. Please try again.', 'danger')

        except Exception as e:
            flash(f'Error during registration: {str(e)}', 'danger')

    return render_template('auth/register.html')


@auth_bp.route('/download-key')
def download_key():
    """Page to download private key after registration"""

    if 'private_key' not in session:
        flash('No private key available for download', 'warning')
        return redirect(url_for('auth.login'))

    return render_template('auth/download_key.html',
                         username=session.get('username'),
                         fingerprint=session.get('key_fingerprint'))


@auth_bp.route('/download-key-file')
def download_key_file():
    """Download private key as .pem file"""

    if 'private_key' not in session:
        flash('No private key available for download', 'warning')
        return redirect(url_for('auth.login'))

    private_key = session['private_key']
    username = session.get('username', 'user')

    # Create file in memory
    mem = BytesIO()
    mem.write(private_key.encode('utf-8'))
    mem.seek(0)

    # Clear private key from session
    session.pop('private_key', None)
    session.pop('username', None)
    session.pop('key_fingerprint', None)

    return send_file(
        mem,
        mimetype='application/x-pem-file',
        as_attachment=True,
        download_name=f'{username}_private_key.pem'
    )


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""

    # Redirect if already logged in
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        # Import models and User class
        from app import user_model, User

        # Validate inputs
        if not username or not password:
            flash('Please enter username and password', 'danger')
            return render_template('auth/login.html')

        # Authenticate user
        user_data = user_model.authenticate(username, password)

        if user_data:
            # Create User object and log in
            user = User(user_data)
            login_user(user, remember=True)

            flash(f'Welcome back, {user.full_name}!', 'success')

            # Redirect to next page or dashboard
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            return redirect(url_for('dashboard.index'))
        else:
            flash('Invalid username or password', 'danger')

    return render_template('auth/login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    """User logout"""
    logout_user()
    flash('You have been logged out successfully', 'info')
    return redirect(url_for('index'))


@auth_bp.route('/profile')
@login_required
def profile():
    """User profile page"""
    return render_template('auth/profile.html')
