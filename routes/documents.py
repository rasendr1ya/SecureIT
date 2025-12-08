"""
Document routes: upload, list, view, download
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
import os
import uuid
from datetime import datetime

from utils.crypto import hash_document
from utils.validators import validate_pdf_file, validate_required_field, validate_text_length, sanitize_filename
from utils.pdf_handler import validate_pdf, get_pdf_page_count

documents_bp = Blueprint('documents', __name__)


@documents_bp.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    """Upload document for signing"""

    from app import document_model, user_model

    if request.method == 'POST':
        # Get form data
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        signer_id = request.form.get('signer_id', '').strip()

        # Validate inputs
        is_valid, error = validate_required_field(title, 'Title')
        if not is_valid:
            flash(error, 'danger')
            return redirect(url_for('documents.upload'))

        is_valid, error = validate_text_length(title, 'Title', 3, 200)
        if not is_valid:
            flash(error, 'danger')
            return redirect(url_for('documents.upload'))

        is_valid, error = validate_text_length(description, 'Description', 0, 1000)
        if not is_valid:
            flash(error, 'danger')
            return redirect(url_for('documents.upload'))

        is_valid, error = validate_required_field(signer_id, 'Signer')
        if not is_valid:
            flash(error, 'danger')
            return redirect(url_for('documents.upload'))

        # Validate file
        if 'file' not in request.files:
            flash('No file uploaded', 'danger')
            return redirect(url_for('documents.upload'))

        file = request.files['file']
        is_valid, error = validate_pdf_file(file)
        if not is_valid:
            flash(error, 'danger')
            return redirect(url_for('documents.upload'))

        # Check file size
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)

        if file_size > current_app.config['MAX_CONTENT_LENGTH']:
            flash('File size exceeds maximum limit (10MB)', 'danger')
            return redirect(url_for('documents.upload'))

        try:
            # Generate unique filename
            original_filename = sanitize_filename(file.filename)
            unique_filename = f"{uuid.uuid4()}_{original_filename}"
            file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)

            # Save file
            file.save(file_path)

            # Validate PDF
            if not validate_pdf(file_path):
                os.remove(file_path)
                flash('Invalid PDF file', 'danger')
                return redirect(url_for('documents.upload'))

            # Calculate document hash
            doc_hash = hash_document(file_path)

            # Get signer information
            signer = user_model.get_user_by_id(signer_id)
            if not signer:
                os.remove(file_path)
                flash('Invalid signer selected', 'danger')
                return redirect(url_for('documents.upload'))

            # Create document record
            document_id = document_model.create_document(
                title=title,
                description=description,
                owner_id=current_user.id,
                owner_name=current_user.full_name,
                original_file_path=file_path,
                document_hash=doc_hash,
                requested_signer_id=signer_id,
                requested_signer_name=signer['full_name']
            )

            if document_id:
                flash('Document uploaded successfully! Signature request sent.', 'success')
                return redirect(url_for('documents.detail', document_id=document_id))
            else:
                os.remove(file_path)
                flash('Error creating document record', 'danger')

        except Exception as e:
            flash(f'Error uploading document: {str(e)}', 'danger')

    # Get list of users for signer selection (exclude current user)
    from app import user_model
    users = user_model.get_all_users(exclude_user_id=current_user.id)

    return render_template('documents/upload.html', users=users)


@documents_bp.route('/list')
@login_required
def list_documents():
    """List user's documents"""

    from app import document_model

    # Get filter parameters
    status = request.args.get('status', '')
    search = request.args.get('search', '').strip()

    if search:
        documents = document_model.search_documents(current_user.id, search)
    elif status:
        documents = document_model.get_documents_by_owner(current_user.id, status)
    else:
        documents = document_model.get_documents_by_owner(current_user.id)

    return render_template('documents/list.html',
                         documents=documents,
                         current_status=status,
                         search_query=search)


@documents_bp.route('/<document_id>')
@login_required
def detail(document_id):
    """View document details"""

    from app import document_model, verification_model

    document = document_model.get_document_by_id(document_id)

    if not document:
        flash('Document not found', 'danger')
        return redirect(url_for('documents.list_documents'))

    # Check if user has access (owner or signer)
    if document['owner_id'] != current_user.id and document['requested_signer_id'] != current_user.id:
        flash('You do not have permission to view this document', 'danger')
        return redirect(url_for('documents.list_documents'))

    # Get verification history
    verifications = verification_model.get_verifications_by_document(document_id)

    return render_template('documents/detail.html',
                         document=document,
                         verifications=verifications)


@documents_bp.route('/download/<document_id>/<file_type>')
@login_required
def download(document_id, file_type):
    """Download document (original or signed)"""

    from app import document_model

    document = document_model.get_document_by_id(document_id)

    if not document:
        flash('Document not found', 'danger')
        return redirect(url_for('documents.list_documents'))

    # Check if user has access
    if document['owner_id'] != current_user.id and document['requested_signer_id'] != current_user.id:
        flash('You do not have permission to download this document', 'danger')
        return redirect(url_for('documents.list_documents'))

    # Determine file path
    if file_type == 'original':
        file_path = document['original_file_path']
        filename = f"{document['title']}_original.pdf"
    elif file_type == 'signed':
        if not document['signed_file_path']:
            flash('Signed document not available', 'warning')
            return redirect(url_for('documents.detail', document_id=document_id))
        file_path = document['signed_file_path']
        filename = f"{document['title']}_signed.pdf"
    else:
        flash('Invalid file type', 'danger')
        return redirect(url_for('documents.detail', document_id=document_id))

    # Check if file exists
    if not os.path.exists(file_path):
        flash('File not found on server', 'danger')
        return redirect(url_for('documents.detail', document_id=document_id))

    return send_file(
        file_path,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=sanitize_filename(filename)
    )


@documents_bp.route('/delete/<document_id>', methods=['POST'])
@login_required
def delete(document_id):
    """Delete document (owner only)"""

    from app import document_model

    document = document_model.get_document_by_id(document_id)

    if not document:
        flash('Document not found', 'danger')
        return redirect(url_for('documents.list_documents'))

    # Check if user is owner
    if document['owner_id'] != current_user.id:
        flash('You do not have permission to delete this document', 'danger')
        return redirect(url_for('documents.list_documents'))

    # Delete files
    try:
        if os.path.exists(document['original_file_path']):
            os.remove(document['original_file_path'])

        if document.get('signed_file_path') and os.path.exists(document['signed_file_path']):
            os.remove(document['signed_file_path'])

        if document.get('signature_metadata') and document['signature_metadata'].get('qr_code_path'):
            qr_path = document['signature_metadata']['qr_code_path']
            if os.path.exists(qr_path):
                os.remove(qr_path)
    except Exception as e:
        print(f"Error deleting files: {e}")

    # Delete from database
    if document_model.delete_document(document_id, current_user.id):
        flash('Document deleted successfully', 'success')
    else:
        flash('Error deleting document', 'danger')

    return redirect(url_for('documents.list_documents'))
