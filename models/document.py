"""
Document model and database operations
Handles document uploads, signing requests, and signature tracking
"""

from pymongo import MongoClient, DESCENDING
from bson.objectid import ObjectId
from datetime import datetime
from typing import Optional, Dict, List


class DocumentModel:
    """Document model for managing signature requests and signed documents"""

    def __init__(self, db):
        """
        Initialize Document model

        Args:
            db: MongoDB database instance
        """
        self.collection = db.documents

        # Create indexes
        self.collection.create_index([("owner_id", DESCENDING)])
        self.collection.create_index([("requested_signer_id", DESCENDING)])
        self.collection.create_index([("status", DESCENDING)])
        self.collection.create_index([("created_at", DESCENDING)])
        self.collection.create_index([("document_hash", DESCENDING)])

    def create_document(
        self,
        title: str,
        description: str,
        owner_id: str,
        owner_name: str,
        original_file_path: str,
        document_hash: str,
        requested_signer_id: str,
        requested_signer_name: str
    ) -> Optional[str]:
        """
        Create a new document with signature request

        Args:
            title (str): Document title
            description (str): Document description
            owner_id (str): Document owner's user ID
            owner_name (str): Document owner's name
            original_file_path (str): Path to uploaded PDF
            document_hash (str): SHA-256 hash of document
            requested_signer_id (str): User ID of requested signer
            requested_signer_name (str): Name of requested signer

        Returns:
            str: Document ID if successful
        """
        document = {
            "title": title,
            "description": description,
            "owner_id": ObjectId(owner_id),
            "owner_name": owner_name,
            "original_file_path": original_file_path,
            "signed_file_path": None,
            "document_hash": document_hash,
            "status": "pending",
            "requested_signer_id": ObjectId(requested_signer_id),
            "requested_signer_name": requested_signer_name,
            "signature": None,
            "signature_metadata": None,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }

        result = self.collection.insert_one(document)
        return str(result.inserted_id)

    def get_document_by_id(self, document_id: str) -> Optional[Dict]:
        """
        Get document by ID

        Args:
            document_id (str): Document ID

        Returns:
            dict: Document or None
        """
        try:
            doc = self.collection.find_one({"_id": ObjectId(document_id)})
            if doc:
                doc['_id'] = str(doc['_id'])
                doc['owner_id'] = str(doc['owner_id'])
                doc['requested_signer_id'] = str(doc['requested_signer_id'])
                return doc
            return None
        except:
            return None

    def get_document_by_hash(self, document_hash: str) -> Optional[Dict]:
        """
        Get document by hash (for verification)

        Args:
            document_hash (str): SHA-256 hash

        Returns:
            dict: Document or None
        """
        doc = self.collection.find_one({"document_hash": document_hash})
        if doc:
            doc['_id'] = str(doc['_id'])
            doc['owner_id'] = str(doc['owner_id'])
            doc['requested_signer_id'] = str(doc['requested_signer_id'])
            return doc
        return None

    def get_documents_by_owner(self, owner_id: str, status: Optional[str] = None) -> List[Dict]:
        """
        Get all documents owned by a user

        Args:
            owner_id (str): Owner's user ID
            status (str): Filter by status (optional)

        Returns:
            list: List of documents
        """
        try:
            query = {"owner_id": ObjectId(owner_id)}
            if status:
                query["status"] = status

            docs = self.collection.find(query).sort("created_at", DESCENDING)

            result = []
            for doc in docs:
                doc['_id'] = str(doc['_id'])
                doc['owner_id'] = str(doc['owner_id'])
                doc['requested_signer_id'] = str(doc['requested_signer_id'])
                result.append(doc)

            return result
        except:
            return []

    def get_pending_signatures(self, signer_id: str) -> List[Dict]:
        """
        Get documents pending signature from a specific user

        Args:
            signer_id (str): Signer's user ID

        Returns:
            list: List of documents awaiting signature
        """
        try:
            query = {
                "requested_signer_id": ObjectId(signer_id),
                "status": "pending"
            }

            docs = self.collection.find(query).sort("created_at", DESCENDING)

            result = []
            for doc in docs:
                doc['_id'] = str(doc['_id'])
                doc['owner_id'] = str(doc['owner_id'])
                doc['requested_signer_id'] = str(doc['requested_signer_id'])
                result.append(doc)

            return result
        except:
            return []

    def sign_document(
        self,
        document_id: str,
        signature: str,
        signed_file_path: str,
        signed_document_hash: str,
        qr_code_data: str,
        qr_code_path: str,
        signer_fingerprint: str
    ) -> bool:
        """
        Mark document as signed and store signature metadata

        Args:
            document_id (str): Document ID
            signature (str): Base64 encoded signature
            signed_file_path (str): Path to signed PDF
            signed_document_hash (str): SHA-256 hash of signed PDF
            qr_code_data (str): JSON string of QR code data
            qr_code_path (str): Path to QR code image
            signer_fingerprint (str): Signer's public key fingerprint

        Returns:
            bool: True if successful
        """
        try:
            signature_metadata = {
                "qr_code_data": qr_code_data,
                "qr_code_path": qr_code_path,
                "signed_at": datetime.utcnow(),
                "signer_fingerprint": signer_fingerprint
            }

            result = self.collection.update_one(
                {"_id": ObjectId(document_id)},
                {
                    "$set": {
                        "signature": signature,
                        "signed_file_path": signed_file_path,
                        "signed_document_hash": signed_document_hash,
                        "signature_metadata": signature_metadata,
                        "status": "signed",
                        "updated_at": datetime.utcnow()
                    }
                }
            )

            return result.modified_count > 0
        except Exception as e:
            print(f"Error signing document: {e}")
            return False

    def reject_signature_request(self, document_id: str) -> bool:
        """
        Reject a signature request

        Args:
            document_id (str): Document ID

        Returns:
            bool: True if successful
        """
        try:
            result = self.collection.update_one(
                {"_id": ObjectId(document_id)},
                {
                    "$set": {
                        "status": "rejected",
                        "updated_at": datetime.utcnow()
                    }
                }
            )

            return result.modified_count > 0
        except:
            return False

    def delete_document(self, document_id: str, owner_id: str) -> bool:
        """
        Delete a document (only by owner)

        Args:
            document_id (str): Document ID
            owner_id (str): Owner's user ID (for verification)

        Returns:
            bool: True if successful
        """
        try:
            result = self.collection.delete_one({
                "_id": ObjectId(document_id),
                "owner_id": ObjectId(owner_id)
            })

            return result.deleted_count > 0
        except:
            return False

    def search_documents(self, owner_id: str, search_query: str) -> List[Dict]:
        """
        Search documents by title or description

        Args:
            owner_id (str): Owner's user ID
            search_query (str): Search text

        Returns:
            list: Matching documents
        """
        try:
            query = {
                "owner_id": ObjectId(owner_id),
                "$or": [
                    {"title": {"$regex": search_query, "$options": "i"}},
                    {"description": {"$regex": search_query, "$options": "i"}}
                ]
            }

            docs = self.collection.find(query).sort("created_at", DESCENDING)

            result = []
            for doc in docs:
                doc['_id'] = str(doc['_id'])
                doc['owner_id'] = str(doc['owner_id'])
                doc['requested_signer_id'] = str(doc['requested_signer_id'])
                result.append(doc)

            return result
        except:
            return []

    def get_document_stats(self, user_id: str) -> Dict:
        """
        Get statistics for user's documents

        Args:
            user_id (str): User ID

        Returns:
            dict: Statistics (total, pending, signed, rejected)
        """
        try:
            user_obj_id = ObjectId(user_id)

            # Documents owned by user
            total_owned = self.collection.count_documents({"owner_id": user_obj_id})
            pending_owned = self.collection.count_documents({
                "owner_id": user_obj_id,
                "status": "pending"
            })
            signed_owned = self.collection.count_documents({
                "owner_id": user_obj_id,
                "status": "signed"
            })

            # Documents waiting for user's signature
            pending_to_sign = self.collection.count_documents({
                "requested_signer_id": user_obj_id,
                "status": "pending"
            })

            return {
                "total_owned": total_owned,
                "pending_owned": pending_owned,
                "signed_owned": signed_owned,
                "pending_to_sign": pending_to_sign
            }
        except:
            return {
                "total_owned": 0,
                "pending_owned": 0,
                "signed_owned": 0,
                "pending_to_sign": 0
            }

    def update_document_info(self, document_id: str, owner_id: str, updates: Dict) -> bool:
        """
        Update document information (only title and description)

        Args:
            document_id (str): Document ID
            owner_id (str): Owner's user ID
            updates (dict): Fields to update

        Returns:
            bool: True if successful
        """
        try:
            # Only allow title and description updates
            allowed_fields = {'title', 'description'}
            filtered_updates = {k: v for k, v in updates.items() if k in allowed_fields}

            if not filtered_updates:
                return False

            filtered_updates['updated_at'] = datetime.utcnow()

            result = self.collection.update_one(
                {
                    "_id": ObjectId(document_id),
                    "owner_id": ObjectId(owner_id)
                },
                {"$set": filtered_updates}
            )

            return result.modified_count > 0
        except:
            return False
