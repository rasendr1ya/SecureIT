"""
Verification log model and database operations
Tracks all document verification attempts
"""

from pymongo import MongoClient, DESCENDING
from bson.objectid import ObjectId
from datetime import datetime
from typing import Optional, Dict, List


class VerificationModel:
    """Verification log model for tracking verification attempts"""

    def __init__(self, db):
        """
        Initialize Verification model

        Args:
            db: MongoDB database instance
        """
        self.collection = db.verification_logs

        # Create indexes
        self.collection.create_index([("document_id", DESCENDING)])
        self.collection.create_index([("verified_at", DESCENDING)])
        self.collection.create_index([("document_hash", DESCENDING)])

    def create_verification_log(
        self,
        document_hash: str,
        verifier_name: str,
        is_valid: bool,
        verification_method: str,
        verification_details: Dict,
        document_id: Optional[str] = None
    ) -> Optional[str]:
        """
        Create a new verification log entry

        Args:
            document_hash (str): SHA-256 hash of verified document
            verifier_name (str): Name of person verifying (or "Anonymous")
            is_valid (bool): Whether signature is valid
            verification_method (str): "upload" or "qr_scan"
            verification_details (dict): Detailed verification results containing:
                - signature_valid (bool): Signature cryptographically valid
                - hash_match (bool): Document hash matches signed hash
                - signer_name (str): Name of signer
                - signed_date (datetime): When document was signed
                - tampering_detected (bool): Whether tampering detected
            document_id (str): Document ID if found in database (optional)

        Returns:
            str: Verification log ID
        """
        log = {
            "document_hash": document_hash,
            "verifier_name": verifier_name,
            "verified_at": datetime.utcnow(),
            "is_valid": is_valid,
            "verification_method": verification_method,
            "verification_details": verification_details
        }

        # Add document_id if provided
        if document_id:
            try:
                log["document_id"] = ObjectId(document_id)
            except:
                log["document_id"] = None
        else:
            log["document_id"] = None

        result = self.collection.insert_one(log)
        return str(result.inserted_id)

    def get_verification_by_id(self, log_id: str) -> Optional[Dict]:
        """
        Get verification log by ID

        Args:
            log_id (str): Verification log ID

        Returns:
            dict: Verification log or None
        """
        try:
            log = self.collection.find_one({"_id": ObjectId(log_id)})
            if log:
                log['_id'] = str(log['_id'])
                if log.get('document_id'):
                    log['document_id'] = str(log['document_id'])
                return log
            return None
        except:
            return None

    def get_verifications_by_document(self, document_id: str) -> List[Dict]:
        """
        Get all verification logs for a specific document

        Args:
            document_id (str): Document ID

        Returns:
            list: List of verification logs
        """
        try:
            logs = self.collection.find(
                {"document_id": ObjectId(document_id)}
            ).sort("verified_at", DESCENDING)

            result = []
            for log in logs:
                log['_id'] = str(log['_id'])
                if log.get('document_id'):
                    log['document_id'] = str(log['document_id'])
                result.append(log)

            return result
        except:
            return []

    def get_verifications_by_hash(self, document_hash: str) -> List[Dict]:
        """
        Get all verification logs for a document hash

        Args:
            document_hash (str): Document SHA-256 hash

        Returns:
            list: List of verification logs
        """
        logs = self.collection.find(
            {"document_hash": document_hash}
        ).sort("verified_at", DESCENDING)

        result = []
        for log in logs:
            log['_id'] = str(log['_id'])
            if log.get('document_id'):
                log['document_id'] = str(log['document_id'])
            result.append(log)

        return result

    def get_recent_verifications(self, limit: int = 50) -> List[Dict]:
        """
        Get recent verification logs

        Args:
            limit (int): Number of logs to retrieve

        Returns:
            list: List of verification logs
        """
        logs = self.collection.find().sort("verified_at", DESCENDING).limit(limit)

        result = []
        for log in logs:
            log['_id'] = str(log['_id'])
            if log.get('document_id'):
                log['document_id'] = str(log['document_id'])
            result.append(log)

        return result

    def get_verification_stats(self) -> Dict:
        """
        Get overall verification statistics

        Returns:
            dict: Statistics (total, valid, invalid, by_method)
        """
        try:
            total = self.collection.count_documents({})
            valid = self.collection.count_documents({"is_valid": True})
            invalid = self.collection.count_documents({"is_valid": False})

            upload_count = self.collection.count_documents({"verification_method": "upload"})
            qr_count = self.collection.count_documents({"verification_method": "qr_scan"})

            return {
                "total": total,
                "valid": valid,
                "invalid": invalid,
                "by_upload": upload_count,
                "by_qr_scan": qr_count
            }
        except:
            return {
                "total": 0,
                "valid": 0,
                "invalid": 0,
                "by_upload": 0,
                "by_qr_scan": 0
            }

    def delete_verification_log(self, log_id: str) -> bool:
        """
        Delete a verification log

        Args:
            log_id (str): Verification log ID

        Returns:
            bool: True if successful
        """
        try:
            result = self.collection.delete_one({"_id": ObjectId(log_id)})
            return result.deleted_count > 0
        except:
            return False

    def get_verification_history_for_document_owner(self, owner_documents: List[str]) -> List[Dict]:
        """
        Get verification history for documents owned by a user

        Args:
            owner_documents (list): List of document IDs owned by user

        Returns:
            list: Verification logs for user's documents
        """
        try:
            # Convert string IDs to ObjectIds
            doc_ids = [ObjectId(doc_id) for doc_id in owner_documents]

            logs = self.collection.find(
                {"document_id": {"$in": doc_ids}}
            ).sort("verified_at", DESCENDING)

            result = []
            for log in logs:
                log['_id'] = str(log['_id'])
                if log.get('document_id'):
                    log['document_id'] = str(log['document_id'])
                result.append(log)

            return result
        except:
            return []
