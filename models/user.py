"""
User model and database operations
Handles user authentication, key management, and profile operations
"""

from pymongo import MongoClient, ASCENDING
from bson.objectid import ObjectId
from datetime import datetime
import bcrypt
from typing import Optional, Dict, List


class UserModel:
    """User model for authentication and key management"""

    def __init__(self, db):
        """
        Initialize User model

        Args:
            db: MongoDB database instance
        """
        self.collection = db.users

        # Create indexes for better performance
        self.collection.create_index([("username", ASCENDING)], unique=True)
        self.collection.create_index([("email", ASCENDING)], unique=True)
        self.collection.create_index([("public_key_fingerprint", ASCENDING)])

    def create_user(
        self,
        username: str,
        email: str,
        password: str,
        full_name: str,
        organization: str,
        public_key: bytes,
        public_key_fingerprint: str
    ) -> Optional[str]:
        """
        Create a new user with RSA key pair

        Args:
            username (str): Unique username
            email (str): User email
            password (str): Plain password (will be hashed)
            full_name (str): User's full name
            organization (str): User's organization
            public_key (bytes): RSA public key in PEM format
            public_key_fingerprint (str): SHA-256 fingerprint of public key

        Returns:
            str: User ID if successful, None if user exists

        Note:
            - Password is hashed with bcrypt before storage
            - Private key is NOT stored on server
        """
        # Check if user already exists
        if self.collection.find_one({"$or": [{"username": username}, {"email": email}]}):
            return None

        # Hash password
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

        # Create user document
        user = {
            "username": username,
            "email": email,
            "password_hash": password_hash,
            "full_name": full_name,
            "organization": organization,
            "public_key": public_key.decode('utf-8'),  # Store as string
            "public_key_fingerprint": public_key_fingerprint,
            "created_at": datetime.utcnow()
        }

        result = self.collection.insert_one(user)
        return str(result.inserted_id)

    def authenticate(self, username: str, password: str) -> Optional[Dict]:
        """
        Authenticate user with username and password

        Args:
            username (str): Username
            password (str): Plain password

        Returns:
            dict: User document (without password_hash) if authenticated, None otherwise
        """
        user = self.collection.find_one({"username": username})

        if not user:
            return None

        # Verify password
        if bcrypt.checkpw(password.encode('utf-8'), user['password_hash']):
            # Remove sensitive data
            user.pop('password_hash', None)
            user['_id'] = str(user['_id'])
            return user

        return None

    def get_user_by_id(self, user_id: str) -> Optional[Dict]:
        """
        Get user by ID

        Args:
            user_id (str): User ID

        Returns:
            dict: User document or None
        """
        try:
            user = self.collection.find_one({"_id": ObjectId(user_id)})
            if user:
                user.pop('password_hash', None)
                user['_id'] = str(user['_id'])
                return user
            return None
        except:
            return None

    def get_user_by_username(self, username: str) -> Optional[Dict]:
        """
        Get user by username

        Args:
            username (str): Username

        Returns:
            dict: User document or None
        """
        user = self.collection.find_one({"username": username})
        if user:
            user.pop('password_hash', None)
            user['_id'] = str(user['_id'])
            return user
        return None

    def get_user_by_fingerprint(self, fingerprint: str) -> Optional[Dict]:
        """
        Get user by public key fingerprint

        Args:
            fingerprint (str): Public key fingerprint

        Returns:
            dict: User document or None
        """
        user = self.collection.find_one({"public_key_fingerprint": fingerprint})
        if user:
            user.pop('password_hash', None)
            user['_id'] = str(user['_id'])
            return user
        return None

    def get_all_users(self, exclude_user_id: Optional[str] = None) -> List[Dict]:
        """
        Get all users (for selecting signers)

        Args:
            exclude_user_id (str): User ID to exclude from list (optional)

        Returns:
            list: List of user documents
        """
        query = {}
        if exclude_user_id:
            try:
                query = {"_id": {"$ne": ObjectId(exclude_user_id)}}
            except:
                pass

        users = self.collection.find(query).sort("full_name", ASCENDING)

        result = []
        for user in users:
            user.pop('password_hash', None)
            user['_id'] = str(user['_id'])
            result.append(user)

        return result

    def update_user(self, user_id: str, updates: Dict) -> bool:
        """
        Update user information

        Args:
            user_id (str): User ID
            updates (dict): Fields to update

        Returns:
            bool: True if successful

        Note:
            - Cannot update username, email, or keys
            - Only updates full_name and organization
        """
        try:
            # Only allow certain fields to be updated
            allowed_fields = {'full_name', 'organization'}
            filtered_updates = {k: v for k, v in updates.items() if k in allowed_fields}

            if not filtered_updates:
                return False

            result = self.collection.update_one(
                {"_id": ObjectId(user_id)},
                {"$set": filtered_updates}
            )

            return result.modified_count > 0
        except:
            return False

    def change_password(self, user_id: str, old_password: str, new_password: str) -> bool:
        """
        Change user password

        Args:
            user_id (str): User ID
            old_password (str): Current password
            new_password (str): New password

        Returns:
            bool: True if successful
        """
        try:
            user = self.collection.find_one({"_id": ObjectId(user_id)})

            if not user:
                return False

            # Verify old password
            if not bcrypt.checkpw(old_password.encode('utf-8'), user['password_hash']):
                return False

            # Hash new password
            new_password_hash = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt())

            # Update password
            result = self.collection.update_one(
                {"_id": ObjectId(user_id)},
                {"$set": {"password_hash": new_password_hash}}
            )

            return result.modified_count > 0
        except:
            return False

    def user_exists(self, username: str = None, email: str = None) -> bool:
        """
        Check if user exists

        Args:
            username (str): Username to check
            email (str): Email to check

        Returns:
            bool: True if user exists
        """
        query = []
        if username:
            query.append({"username": username})
        if email:
            query.append({"email": email})

        if not query:
            return False

        return self.collection.find_one({"$or": query}) is not None

    def get_public_key(self, user_id: str) -> Optional[str]:
        """
        Get user's public key

        Args:
            user_id (str): User ID

        Returns:
            str: Public key in PEM format or None
        """
        try:
            user = self.collection.find_one(
                {"_id": ObjectId(user_id)},
                {"public_key": 1}
            )
            return user.get('public_key') if user else None
        except:
            return None
