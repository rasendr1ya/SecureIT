# SecureIT - Digital Signature Platform

![SecureIT](https://img.shields.io/badge/Status-Production%20Ready-success)
![Python](https://img.shields.io/badge/Python-3.9+-blue)
![Flask](https://img.shields.io/badge/Flask-3.0-green)
![RSA](https://img.shields.io/badge/RSA-2048--bit-red)

> Secure document signing platform using RSA-2048 cryptography and QR code verification technology

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Cryptography Concepts](#cryptography-concepts)
- [Technology Stack](#technology-stack)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [Usage Guide](#usage-guide)
- [Project Structure](#project-structure)
- [Security Considerations](#security-considerations)
- [Future Improvements](#future-improvements)
- [Credits](#credits)

## 🎯 Overview

**SecureIT** is a web-based digital signature platform built for the Cryptography course final project at Institut Teknologi Sepuluh Nopember (ITS). It replaces traditional physical signatures with cryptographically secure digital signatures using RSA-2048 encryption.

The platform allows users to:
- **Sign documents** using their RSA private keys
- **Embed QR codes** in PDFs for easy verification (like E-Materai)
- **Verify signatures** to ensure document authenticity and integrity
- **Detect tampering** through cryptographic hash comparison

## ✨ Features

### Core Features

1. **RSA Key Pair Generation**
   - 2048-bit RSA key generation during registration
   - Private key encrypted with user password
   - Public key stored in database for verification
   - Public key fingerprint for identification

2. **Document Management**
   - Upload PDF documents (max 10MB)
   - Request signatures from registered users
   - Track document status (pending/signed/rejected)
   - Search and filter documents
   - Download original and signed PDFs

3. **Digital Signing Process**
   - Sign document hash with private key
   - PSS (Probabilistic Signature Scheme) padding for security
   - QR code generation with signature metadata
   - Automatic QR code embedding in PDF
   - Signature page added to document

4. **Signature Verification**
   - **Upload Method**: Upload signed PDF for verification
   - **QR Code Method**: Scan QR code for instant verification
   - Cryptographic signature validation
   - Document integrity check (tampering detection)
   - Verification history logging

5. **Security Features**
   - Password hashing with bcrypt (cost factor 12)
   - Private keys NOT stored on server
   - SHA-256 document hashing
   - Session management with Flask-Login
   - CSRF protection with Flask-WTF

## 🔐 Cryptography Concepts

### How Digital Signatures Work

Digital signatures use **asymmetric cryptography** (RSA) to ensure:
- **Authenticity**: Proves the signer's identity
- **Integrity**: Detects any document modifications
- **Non-repudiation**: Signer cannot deny signing

### Process Flow

```
1. KEY GENERATION (Registration)
   User registers → Generate RSA-2048 key pair
   → Private key: encrypted & given to user
   → Public key: stored in database

2. SIGNING (Owner requests, Signer signs)
   Upload PDF → Calculate SHA-256 hash
   → Sign hash with private key (RSA + PSS)
   → Generate QR code with metadata
   → Embed QR in PDF → Signed document

3. VERIFICATION (Anyone can verify)
   Upload signed PDF → Extract signature
   → Verify with public key → Calculate hash
   → Compare hashes → Valid/Invalid result
```

### Cryptographic Operations

#### Key Generation
```python
# Generate 2048-bit RSA key pair
from cryptography.hazmat.primitives.asymmetric import rsa

private_key = rsa.generate_private_key(
    public_exponent=65537,  # Standard RSA exponent
    key_size=2048            # 2048-bit key
)
```

#### Document Hashing
```python
import hashlib

# SHA-256 hash ensures document integrity
sha256 = hashlib.sha256()
with open(pdf_path, 'rb') as f:
    for chunk in iter(lambda: f.read(4096), b""):
        sha256.update(chunk)
document_hash = sha256.hexdigest()
```

#### Signing
```python
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding

# Sign using PSS padding (more secure than PKCS#1 v1.5)
signature = private_key.sign(
    document_hash.encode(),
    padding.PSS(
        mgf=padding.MGF1(hashes.SHA256()),
        salt_length=padding.PSS.MAX_LENGTH
    ),
    hashes.SHA256()
)
```

#### Verification
```python
# Verify signature with public key
try:
    public_key.verify(
        signature,
        document_hash.encode(),
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )
    print("✓ Signature valid!")
except:
    print("✗ Signature invalid!")
```

### QR Code Data Structure

```json
{
  "signature": "base64_encoded_rsa_signature",
  "doc_hash": "sha256_document_hash",
  "signer_fp": "public_key_fingerprint",
  "signer_name": "Full Name",
  "organization": "Organization",
  "signed_at": "2024-12-09T14:30:00Z",
  "verify_url": "https://app/verify"
}
```

## 🛠 Technology Stack

### Backend
- **Flask 3.0** - Python web framework
- **MongoDB Atlas** - Cloud NoSQL database
- **PyMongo 4.6** - MongoDB driver
- **cryptography 41.0** - RSA encryption
- **Flask-Login 0.6** - Session management
- **bcrypt 4.1** - Password hashing
- **PyPDF2 3.0** - PDF manipulation
- **ReportLab 4.0** - PDF generation
- **qrcode 7.4** - QR code generation

### Frontend
- **HTML5, CSS3, JavaScript (ES6+)**
- **Custom CSS Design System** (no framework)
- **Lucide Icons** - Modern SVG icons
- **Inter Font** - Clean typography

## 📦 Installation

### Prerequisites
- Python 3.9+
- MongoDB Atlas account (free)
- Git

### Step 1: Clone Repository
```bash
git clone <your-repo-url>
cd SecureIT
```

### Step 2: Create Virtual Environment
```bash
python -m venv venv

# Activate:
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Setup MongoDB Atlas
1. Go to [MongoDB Atlas](https://www.mongodb.com/cloud/atlas)
2. Create free cluster (M0)
3. Create database user
4. Whitelist IP: `0.0.0.0/0` (development)
5. Get connection string

## ⚙️ Configuration

### Create `.env` File
```bash
cp .env.example .env
```

Edit `.env`:
```env
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your-secret-key-here

MONGODB_URI=mongodb+srv://user:pass@cluster.mongodb.net/secureit
MONGODB_DB_NAME=secureit

APP_URL=http://localhost:8000
```

**⚠️ Important**: Never commit `.env` to git!

## 🚀 Running the Application

```bash
# Activate virtual environment first
python app.py
```

Visit: `http://localhost:8000`

## 📖 Usage Guide

### 1️⃣ Register Account
1. Click "Register"
2. Fill form → **Download private key!**
3. Keep `.pem` file safe

### 2️⃣ Upload Document
1. Login → "Upload"
2. Select PDF (max 10MB)
3. Choose signer
4. Submit

### 3️⃣ Sign Document
1. Login as signer
2. "Sign" → "Pending Requests"
3. Upload private key + password
4. Click "Sign"
5. Download signed PDF

### 4️⃣ Verify Document
1. "Verify" page (no login needed)
2. Upload signed PDF OR scan QR
3. View result: ✓ Valid or ✗ Invalid

## 📁 Project Structure

```
SecureIT/
├── app.py                  # Main application
├── config.py               # Configuration
├── requirements.txt        # Dependencies
│
├── models/                 # Database models
│   ├── user.py
│   ├── document.py
│   └── verification.py
│
├── routes/                 # Flask blueprints
│   ├── auth.py
│   ├── dashboard.py
│   ├── documents.py
│   ├── signing.py
│   └── verification.py
│
├── utils/                  # Utilities
│   ├── crypto.py           # RSA operations
│   ├── pdf_handler.py      # PDF manipulation
│   ├── qr_generator.py     # QR generation
│   └── validators.py       # Input validation
│
├── templates/              # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── auth/
│   ├── dashboard/
│   ├── documents/
│   ├── signing/
│   ├── verification/
│   └── errors/
│
├── static/                 # Static files
│   ├── css/                # Stylesheets
│   └── js/                 # JavaScript
│
└── storage/                # Storage folders
    ├── uploads/            # Uploaded PDFs
    ├── signed_documents/   # Signed PDFs
    └── qr_codes/           # Generated QR codes
```

## 🔒 Security Considerations

### ✅ Implemented
- Bcrypt password hashing (cost 12)
- Private keys NOT on server
- SHA-256 document hashing
- CSRF protection
- Session security
- File validation
- Input sanitization

### 🔐 Best Practices
- **Never share private key**
- **Use strong passwords** (8+ chars, mixed case, numbers)
- **Store private key securely**
- **Use HTTPS in production**
- **Regular security audits**

## 🚀 Future Improvements

- [ ] Multi-signature support
- [ ] Email notifications
- [ ] Document templates
- [ ] Mobile app
- [ ] Blockchain integration
- [ ] Two-factor authentication
- [ ] API endpoints
- [ ] Batch signing

## 👥 Credits

**Final Project - Cryptography Course**
Institut Teknologi Sepuluh Nopember (ITS)

**Technologies**:
- RSA-2048 Cryptography
- Python Cryptography Library
- Flask Framework
- MongoDB Atlas

**References**:
- RFC 8017 - RSA Cryptography
- NIST FIPS 186-4 - Digital Signatures
- Python Cryptography Docs

---

**⚠️ Disclaimer**: Educational project. Production use requires security audit.

**🔐 Remember**: Keep your private key safe!
