"""
Verification routes: verify document signatures (public access)
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from werkzeug.utils import secure_filename
import os
import json
import uuid
from datetime import datetime

from utils.crypto import load_public_key, verify_signature, hash_document
from utils.validators import validate_pdf_file, sanitize_filename
from utils.pdf_handler import validate_pdf, extract_metadata_from_pdf
from utils.qr_generator import parse_qr_data, validate_qr_data

verification_bp = Blueprint('verification', __name__)


@verification_bp.route('/')
def index():
    """Main verification page (public access)"""
    return render_template('verification/verify.html')


@verification_bp.route('/upload', methods=['POST'])
def upload_verify():
    """Verify document by uploading PDF"""

    from app import document_model, user_model, verification_model

    # Validate file
    if 'file' not in request.files:
        flash('No file uploaded', 'danger')
        return redirect(url_for('verification.index'))

    file = request.files['file']
    is_valid, error = validate_pdf_file(file)
    if not is_valid:
        flash(error, 'danger')
        return redirect(url_for('verification.index'))

    try:
        # Save temporary file
        temp_filename = f"verify_{uuid.uuid4()}_{sanitize_filename(file.filename)}"
        temp_path = os.path.join(current_app.config['UPLOAD_FOLDER'], temp_filename)
        file.save(temp_path)

        # Validate PDF
        if not validate_pdf(temp_path):
            os.remove(temp_path)
            flash('Invalid PDF file', 'danger')
            return redirect(url_for('verification.index'))

        # Calculate document hash
        doc_hash = hash_document(temp_path)

        # Try to find document in database by hash (original or signed)
        document = document_model.get_document_by_hash(doc_hash)

        # If not found, try to find by signed document hash
        if not document:
            # Search for document where signed_document_hash matches
            from bson.objectid import ObjectId
            doc_result = document_model.collection.find_one({
                "signed_document_hash": doc_hash,
                "status": "signed"
            })
            if doc_result:
                # Convert ObjectId to string for consistency
                doc_result['_id'] = str(doc_result['_id'])
                doc_result['owner_id'] = str(doc_result['owner_id'])
                doc_result['requested_signer_id'] = str(doc_result['requested_signer_id'])
                document = doc_result

        verification_result = {
            'verified_at': datetime.utcnow(),
            'document_hash': doc_hash,
            'method': 'upload'
        }

        if not document:
            # Try to extract metadata to detect tampering
            pdf_metadata = extract_metadata_from_pdf(temp_path)

            if pdf_metadata and pdf_metadata.get('secureit_original_hash'):
                # This is a signed PDF with SecureIT metadata
                original_hash = pdf_metadata['secureit_original_hash']

                # Try to find document by original hash
                tampered_doc = document_model.get_document_by_hash(original_hash)

                if tampered_doc:
                    # Document found! This means it was tampered (hash changed)
                    verification_result['status'] = 'invalid'
                    verification_result['message'] = 'Document has been modified after signing'
                    verification_result['tampering_detected'] = True
                    verification_result['signature_valid'] = False
                    verification_result['hash_match'] = False
                    verification_result['document'] = tampered_doc

                    # Get signer info
                    signer = user_model.get_user_by_fingerprint(
                        pdf_metadata['secureit_signer_fingerprint']
                    )
                    if signer:
                        verification_result['signer'] = signer

                    os.remove(temp_path)
                    return render_template('verification/result.html', result=verification_result)

            # Document not found - not signed through our platform
            verification_result['status'] = 'unknown'
            verification_result['message'] = 'Document not found in our database. This document was not signed through our platform.'

            # Clean up
            os.remove(temp_path)

            return render_template('verification/result.html', result=verification_result)

        # Document found - verify signature
        if document['status'] != 'signed' or not document.get('signature'):
            verification_result['status'] = 'unsigned'
            verification_result['message'] = 'This document has not been signed yet.'
            verification_result['document'] = document

            os.remove(temp_path)
            return render_template('verification/result.html', result=verification_result)

        # Get signer's public key
        signer = user_model.get_user_by_fingerprint(
            document['signature_metadata']['signer_fingerprint']
        )

        if not signer:
            verification_result['status'] = 'error'
            verification_result['message'] = 'Signer information not found.'

            os.remove(temp_path)
            return render_template('verification/result.html', result=verification_result)

        # Load public key and verify signature
        public_key = load_public_key(signer['public_key'].encode())
        signature_valid = verify_signature(
            public_key,
            document['signature'],
            document['document_hash']
        )

        # Check if document hash matches (tampering detection)
        # Compare with signed_document_hash if available, otherwise original hash
        expected_hash = document.get('signed_document_hash', document['document_hash'])
        hash_match = (doc_hash == expected_hash)

        # Determine overall validity
        is_valid = signature_valid and hash_match

        # Create detailed verification result
        verification_result = {
            'status': 'valid' if is_valid else 'invalid',
            'signature_valid': signature_valid,
            'hash_match': hash_match,
            'tampering_detected': not hash_match,
            'document': document,
            'signer': signer,
            'verified_at': datetime.utcnow(),
            'method': 'upload',
            'document_hash': doc_hash
        }

        # Log verification
        verification_details = {
            'signature_valid': signature_valid,
            'hash_match': hash_match,
            'signer_name': signer['full_name'],
            'signed_date': document['signature_metadata']['signed_at'],
            'tampering_detected': not hash_match
        }

        verification_model.create_verification_log(
            document_hash=doc_hash,
            verifier_name=request.form.get('verifier_name', 'Anonymous'),
            is_valid=is_valid,
            verification_method='upload',
            verification_details=verification_details,
            document_id=document['_id']
        )

        # Clean up
        os.remove(temp_path)

        return render_template('verification/result.html', result=verification_result)

    except Exception as e:
        # Clean up on error
        if os.path.exists(temp_path):
            os.remove(temp_path)

        flash(f'Error during verification: {str(e)}', 'danger')
        return redirect(url_for('verification.index'))


@verification_bp.route('/qr', methods=['POST'])
def qr_verify():
    """Verify document by scanning QR code"""

    from app import user_model, verification_model, document_model

    # Get QR data from request
    qr_data_string = request.form.get('qr_data', '').strip()

    if not qr_data_string:
        flash('No QR code data provided', 'danger')
        return redirect(url_for('verification.index'))

    try:
        # Parse QR code data
        qr_data = parse_qr_data(qr_data_string)

        if not qr_data or not validate_qr_data(qr_data):
            flash('Invalid QR code data', 'danger')
            return redirect(url_for('verification.index'))

        # Extract data from QR code
        signature = qr_data['signature']
        doc_hash = qr_data['doc_hash']
        signer_fp = qr_data['signer_fp']
        signed_at = qr_data['signed_at']

        # Get signer by fingerprint
        signer = user_model.get_user_by_fingerprint(signer_fp)

        if not signer:
            verification_result = {
                'status': 'error',
                'message': 'Signer not found in database',
                'verified_at': datetime.utcnow(),
                'method': 'qr_scan'
            }
            return render_template('verification/result.html', result=verification_result)

        # Verify signature
        public_key = load_public_key(signer['public_key'].encode())
        signature_valid = verify_signature(public_key, signature, doc_hash)

        # Try to find document in database
        document = document_model.get_document_by_hash(doc_hash)

        # Create verification result
        verification_result = {
            'status': 'valid' if signature_valid else 'invalid',
            'signature_valid': signature_valid,
            'hash_match': True,  # QR verification doesn't check hash match
            'tampering_detected': False,
            'signer': signer,
            'signed_at': signed_at,
            'verified_at': datetime.utcnow(),
            'method': 'qr_scan',
            'document_hash': doc_hash,
            'qr_data': qr_data
        }

        if document:
            verification_result['document'] = document

        # Log verification
        verification_details = {
            'signature_valid': signature_valid,
            'hash_match': True,
            'signer_name': signer['full_name'],
            'signed_date': signed_at,
            'tampering_detected': False
        }

        verification_model.create_verification_log(
            document_hash=doc_hash,
            verifier_name=request.form.get('verifier_name', 'Anonymous'),
            is_valid=signature_valid,
            verification_method='qr_scan',
            verification_details=verification_details,
            document_id=document['_id'] if document else None
        )

        return render_template('verification/result.html', result=verification_result)

    except json.JSONDecodeError:
        flash('Invalid QR code format', 'danger')
        return redirect(url_for('verification.index'))
    except Exception as e:
        flash(f'Error during verification: {str(e)}', 'danger')
        return redirect(url_for('verification.index'))


@verification_bp.route('/history')
def history():
    """View verification history (public)"""

    from app import verification_model

    # Get recent verifications
    verifications = verification_model.get_recent_verifications(limit=50)
    stats = verification_model.get_verification_stats()

    return render_template('verification/history.html',
                         verifications=verifications,
                         stats=stats)
