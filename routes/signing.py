"""
Signing routes: sign documents with digital signature
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
import os
import json
from datetime import datetime

from utils.crypto import load_private_key, sign_document_hash, hash_document
from utils.qr_generator import generate_qr_code, create_signature_metadata
from utils.pdf_handler import embed_qr_to_pdf
from utils.validators import validate_required_field

signing_bp = Blueprint('signing', __name__)


@signing_bp.route('/pending')
@login_required
def pending():
    """View pending signature requests"""

    from app import document_model

    # Get documents waiting for user's signature
    pending_documents = document_model.get_pending_signatures(current_user.id)

    return render_template('signing/pending.html', documents=pending_documents)


@signing_bp.route('/sign/<document_id>', methods=['GET', 'POST'])
@login_required
def sign(document_id):
    """Sign a document"""

    from app import document_model

    document = document_model.get_document_by_id(document_id)

    if not document:
        flash('Document not found', 'danger')
        return redirect(url_for('signing.pending'))

    # Check if user is the requested signer
    if document['requested_signer_id'] != current_user.id:
        flash('You are not authorized to sign this document', 'danger')
        return redirect(url_for('signing.pending'))

    # Check if document is still pending
    if document['status'] != 'pending':
        flash('This document has already been processed', 'warning')
        return redirect(url_for('documents.detail', document_id=document_id))

    if request.method == 'POST':
        # Get form data
        private_key_text = request.form.get('private_key', '').strip()
        key_password = request.form.get('key_password', '')

        # Validate inputs
        is_valid, error = validate_required_field(private_key_text, 'Private key')
        if not is_valid:
            flash(error, 'danger')
            return render_template('signing/sign.html', document=document)

        is_valid, error = validate_required_field(key_password, 'Key password')
        if not is_valid:
            flash(error, 'danger')
            return render_template('signing/sign.html', document=document)

        try:
            # Load private key
            private_key = load_private_key(private_key_text.encode(), key_password)

            # Sign document hash
            signature = sign_document_hash(private_key, document['document_hash'])

            # Create signature metadata for QR code
            qr_metadata = create_signature_metadata(
                signature=signature,
                document_hash=document['document_hash'],
                signer_fingerprint=current_user.public_key_fingerprint,
                signer_name=current_user.full_name,
                organization=current_user.organization,
                verify_url=f"{current_app.config['APP_URL']}/verify"
            )

            # Generate QR code
            qr_filename = f"qr_{document_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}.png"
            qr_path = os.path.join(current_app.config['QR_FOLDER'], qr_filename)
            generate_qr_code(qr_metadata, qr_path)

            # Prepare signature metadata for PDF
            pdf_signature_metadata = {
                'signer_name': current_user.full_name,
                'organization': current_user.organization,
                'signed_at': qr_metadata['signed_at'],
                'signer_fingerprint': current_user.public_key_fingerprint,
                'original_hash': document['document_hash']  # For tampering detection
            }

            # Create signed PDF with embedded QR code
            signed_filename = f"signed_{os.path.basename(document['original_file_path'])}"
            signed_path = os.path.join(current_app.config['SIGNED_FOLDER'], signed_filename)

            embed_qr_to_pdf(
                original_pdf_path=document['original_file_path'],
                qr_code_path=qr_path,
                signature_metadata=pdf_signature_metadata,
                output_path=signed_path
            )

            # Calculate signed document hash for verification
            signed_doc_hash = hash_document(signed_path)

            # Update document in database
            success = document_model.sign_document(
                document_id=document_id,
                signature=signature,
                signed_file_path=signed_path,
                signed_document_hash=signed_doc_hash,
                qr_code_data=json.dumps(qr_metadata),
                qr_code_path=qr_path,
                signer_fingerprint=current_user.public_key_fingerprint
            )

            if success:
                flash('Document signed successfully!', 'success')
                return redirect(url_for('documents.detail', document_id=document_id))
            else:
                # Clean up files
                if os.path.exists(qr_path):
                    os.remove(qr_path)
                if os.path.exists(signed_path):
                    os.remove(signed_path)
                flash('Error updating document status', 'danger')

        except ValueError as e:
            flash(f'Invalid private key or password: {str(e)}', 'danger')
        except Exception as e:
            flash(f'Error signing document: {str(e)}', 'danger')

    return render_template('signing/sign.html', document=document)


@signing_bp.route('/reject/<document_id>', methods=['POST'])
@login_required
def reject(document_id):
    """Reject a signature request"""

    from app import document_model

    document = document_model.get_document_by_id(document_id)

    if not document:
        flash('Document not found', 'danger')
        return redirect(url_for('signing.pending'))

    # Check if user is the requested signer
    if document['requested_signer_id'] != current_user.id:
        flash('You are not authorized to reject this request', 'danger')
        return redirect(url_for('signing.pending'))

    # Check if document is still pending
    if document['status'] != 'pending':
        flash('This document has already been processed', 'warning')
        return redirect(url_for('documents.detail', document_id=document_id))

    # Reject signature request
    if document_model.reject_signature_request(document_id):
        flash('Signature request rejected', 'info')
    else:
        flash('Error rejecting signature request', 'danger')

    return redirect(url_for('signing.pending'))
