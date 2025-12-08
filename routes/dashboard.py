"""
Dashboard routes: main dashboard and overview
"""

from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
@login_required
def index():
    """Main dashboard page"""

    from app import document_model

    # Get document statistics
    stats = document_model.get_document_stats(current_user.id)

    # Get recent documents
    recent_documents = document_model.get_documents_by_owner(current_user.id)[:5]

    # Get pending signature requests
    pending_requests = document_model.get_pending_signatures(current_user.id)[:5]

    return render_template('dashboard/dashboard.html',
                         stats=stats,
                         recent_documents=recent_documents,
                         pending_requests=pending_requests)


@dashboard_bp.route('/profile')
@login_required
def profile():
    """User profile page"""
    return render_template('dashboard/profile.html')
