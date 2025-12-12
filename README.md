# SecureIT - Digital Signature Platform

![SecureIT](https://img.shields.io/badge/Status-Production%20Ready-success)
![Python](https://img.shields.io/badge/Python-3.9+-blue)
![Flask](https://img.shields.io/badge/Flask-3.0-green)
![RSA](https://img.shields.io/badge/RSA-2048--bit-red)
![MongoDB](https://img.shields.io/badge/MongoDB-Atlas-green)

> A comprehensive web-based digital signature platform using RSA-2048 cryptography and QR code verification technology, inspired by Indonesia's E-Materai system.

**Final Project - Cryptography Course**
Institut Teknologi Sepuluh Nopember (ITS)

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Key Features](#-key-features)
- [How Digital Signatures Work](#-how-digital-signatures-work)
- [Technology Stack](#-technology-stack)
- [Installation Guide](#-installation-guide)
- [Configuration](#-configuration)
- [User Manual](#-user-manual)
  - [Registration](#1-user-registration)
  - [Document Upload](#2-document-upload)
  - [Document Signing](#3-document-signing)
  - [Signature Verification](#4-signature-verification)
  - [Dashboard Management](#5-dashboard-management)
- [Cryptography Implementation](#-cryptography-implementation)
- [Project Architecture](#-project-architecture)
- [Testing Guide](#-testing-guide)
- [Security Features](#-security-features)
- [Troubleshooting](#-troubleshooting)
- [Future Enhancements](#-future-enhancements)
- [Credits & References](#-credits--references)

---

## 🎯 Overview

**SecureIT** is a production-ready digital signature platform that provides cryptographically secure document signing using RSA-2048 encryption. The system replaces traditional physical signatures with digital signatures that are:

- **Legally Binding**: Based on RSA public-key cryptography
- **Tamper-Proof**: Any modification invalidates the signature
- **Verifiable**: Anyone can verify authenticity using public keys
- **Traceable**: Complete audit trail of all signatures
- **User-Friendly**: Simple web interface with QR code verification

### Why SecureIT?

Traditional paper-based signatures have limitations:
- Easy to forge
- Difficult to verify authenticity
- No tamper detection
- Hard to manage remotely

SecureIT solves these problems using modern cryptography, making document signing:
- ✅ More secure than handwritten signatures
- ✅ Instantly verifiable worldwide
- ✅ Automatically detects tampering
- ✅ Provides complete audit trail

---

## ✨ Key Features

### 1. RSA-2048 Key Pair Generation
- **Automatic key generation** during user registration
- **2048-bit RSA keys** for maximum security
- **Password-encrypted private keys** using industry-standard encryption
- **Public key fingerprints** (SHA-256) for user identification
- **Downloadable private keys** (.pem format)

### 2. Comprehensive Document Management
- **PDF Upload** (up to 10MB per document)
- **Signature Request Workflow**
  - Document owner requests signature from specific user
  - Requested signer receives notification
  - Signer can approve or reject
- **Status Tracking**
  - Pending: Awaiting signature
  - Signed: Successfully signed
  - Rejected: Signer declined
- **Document Search & Filter**
- **Download Options**
  - Original unsigned PDF
  - Signed PDF with signature page

### 3. Digital Signing Process
- **Cryptographic Signing**
  - RSA-PSS (Probabilistic Signature Scheme) padding
  - SHA-256 document hashing
  - Base64-encoded signature storage
- **QR Code Generation**
  - Contains signature metadata
  - Signer information
  - Timestamp
  - Verification URL
- **Automatic PDF Enhancement**
  - Signature page appended to document
  - QR code embedded
  - Signer details displayed
  - Verification instructions included

### 4. Dual Verification Methods

#### Method 1: PDF Upload Verification
- Upload signed PDF file
- System extracts signature and metadata
- Cryptographic verification performed
- Tampering detection via hash comparison
- Detailed verification report generated

#### Method 2: QR Code Verification
- Scan QR code with mobile device
- Instant signature validation
- No PDF upload required
- Perfect for quick verification

### 5. Advanced Tampering Detection
- **PDF Metadata Tracking**
  - Original document hash stored in PDF metadata
  - Enables precise tampering detection
- **Three-Level Detection**
  1. Hash comparison (detects any modification)
  2. Signature validation (ensures authenticity)
  3. Metadata extraction (identifies tampered documents)
- **Clear Status Messages**
  - ✓ Valid: Document untampered
  - ✗ Invalid: Document modified after signing
  - ⚠ Unknown: Not signed through platform

### 6. Security Features
- **Password Security**
  - Bcrypt hashing (cost factor 12)
  - Salted password storage
- **Private Key Protection**
  - Never stored on server
  - Encrypted with user password
  - Only user has access
- **Session Management**
  - Flask-Login integration
  - Secure cookie handling
  - CSRF protection (Flask-WTF)
- **Input Validation**
  - File type verification (PDF only)
  - File size limits (10MB)
  - SQL injection prevention
  - XSS protection

### 7. User Dashboard
- **My Documents**: Documents you own
- **Pending Signatures**: Documents awaiting your signature
- **Verification History**: All verification attempts
- **Document Statistics**
- **Quick Actions**: Upload, Sign, Verify

---

## 🔐 How Digital Signatures Work

### The Cryptographic Foundation

Digital signatures use **asymmetric cryptography** with two keys:

1. **Private Key** (Secret)
   - Used to sign documents
   - Only the owner knows this key
   - Must be kept secure

2. **Public Key** (Shared)
   - Used to verify signatures
   - Published and accessible to everyone
   - Proves the signer's identity

### The Signing Process

```
┌─────────────────────────────────────────────────────────┐
│                    SIGNING WORKFLOW                     │
└─────────────────────────────────────────────────────────┘

1. HASH CALCULATION
   Document (PDF) → SHA-256 → Document Hash

2. SIGNATURE GENERATION
   Document Hash + Private Key → RSA-PSS → Digital Signature

3. QR CODE CREATION
   Signature + Metadata → JSON → QR Code Image

4. PDF ENHANCEMENT
   Original PDF + Signature Page + QR Code → Signed PDF

5. STORAGE
   Signature + Metadata → Database
   Signed PDF + Original Hash → PDF Metadata
```

### The Verification Process

```
┌─────────────────────────────────────────────────────────┐
│                 VERIFICATION WORKFLOW                   │
└─────────────────────────────────────────────────────────┘

1. UPLOAD SIGNED PDF
   User uploads → System calculates hash

2. METADATA EXTRACTION
   Extract original hash from PDF metadata
   Find document in database

3. SIGNATURE VERIFICATION
   Digital Signature + Public Key → RSA Verify → Valid/Invalid

4. TAMPERING DETECTION
   Current Hash vs Original Hash → Match/Mismatch

5. RESULT DISPLAY
   ✓ Valid: Signature valid + Hash matches
   ✗ Invalid: Signature invalid OR Hash mismatch
   ⚠ Unknown: Not found in system
```

### Security Properties

**Authenticity**: Proves the signer's identity
- Only the private key holder can create a valid signature
- Public key verification confirms the signer

**Integrity**: Detects any modification
- Hash changes if document is modified
- Verification fails if tampering detected

**Non-repudiation**: Signer cannot deny signing
- Cryptographic proof links signer to document
- Timestamp provides evidence

---

## 🛠 Technology Stack

### Backend Technologies

| Technology | Version | Purpose |
|------------|---------|---------|
| **Python** | 3.9+ | Programming language |
| **Flask** | 3.0 | Web framework |
| **MongoDB Atlas** | Cloud | NoSQL database |
| **PyMongo** | 4.6 | MongoDB driver |
| **cryptography** | 41.0+ | RSA encryption library |
| **Flask-Login** | 0.6 | Session management |
| **bcrypt** | 4.1 | Password hashing |
| **PyPDF2** | 3.0 | PDF manipulation |
| **ReportLab** | 4.0 | PDF generation |
| **qrcode** | 7.4 | QR code generation |
| **python-dotenv** | 1.0 | Environment variables |

### Frontend Technologies

| Technology | Purpose |
|------------|---------|
| **HTML5** | Semantic markup |
| **CSS3** | Custom design system (no framework) |
| **JavaScript (ES6+)** | Client-side interactions |
| **Lucide Icons** | Modern SVG icon set |
| **Inter Font** | Professional typography |

### Infrastructure

- **MongoDB Atlas**: Cloud-hosted MongoDB (M0 Free Tier)
- **Git**: Version control
- **GitHub**: Code repository

---

## 📦 Installation Guide

### Prerequisites

Before installation, ensure you have:

- ✅ Python 3.9 or higher
- ✅ pip (Python package manager)
- ✅ Git
- ✅ MongoDB Atlas account (free tier available)
- ✅ Modern web browser (Chrome, Firefox, Safari, Edge)

### Step 1: Clone Repository

```bash
git clone https://github.com/your-username/SecureIT.git
cd SecureIT
```

### Step 2: Create Virtual Environment

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows:**
```cmd
python -m venv venv
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs all required packages:
- Flask and extensions
- MongoDB driver
- Cryptography libraries
- PDF manipulation tools
- QR code generator

### Step 4: Setup MongoDB Atlas

1. **Create Account**
   - Visit [MongoDB Atlas](https://www.mongodb.com/cloud/atlas)
   - Sign up for free account
   - Verify email

2. **Create Cluster**
   - Choose "Build a Database"
   - Select **M0 Free Tier**
   - Choose closest region (e.g., Singapore, AWS)
   - Cluster name: `secureit`

3. **Configure Database Access**
   - Go to "Database Access"
   - Click "Add New Database User"
   - Username: `your-username`
   - Password: Generate secure password
   - Role: **Atlas admin** or **Read and write to any database**
   - Add user

4. **Configure Network Access**
   - Go to "Network Access"
   - Click "Add IP Address"
   - For development: Select **"Allow Access from Anywhere"** (0.0.0.0/0)
   - For production: Add specific IP addresses
   - Confirm

5. **Get Connection String**
   - Go to "Database" → "Connect"
   - Choose "Connect your application"
   - Driver: **Python**, Version: **3.12 or later**
   - Copy connection string
   - Replace `<password>` with your database password

---

## ⚙️ Configuration

### Step 1: Create .env File

```bash
cp .env.example .env
```

### Step 2: Edit .env File

Open `.env` in text editor and configure:

```env
# Flask Configuration
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your-very-secure-random-secret-key-here

# MongoDB Configuration
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/secureit?retryWrites=true&w=majority&tls=true
MONGODB_DB_NAME=secureit

# Storage Configuration
UPLOAD_FOLDER=storage/uploads
SIGNED_FOLDER=storage/signed_documents
QR_FOLDER=storage/qr_codes
MAX_CONTENT_LENGTH=10485760  # 10MB

# Application Configuration
APP_NAME=SecureIT
APP_URL=http://localhost:8000

# Security Settings
SESSION_COOKIE_SECURE=False  # Set to True in production with HTTPS
SESSION_COOKIE_HTTPONLY=True
SESSION_COOKIE_SAMESITE=Lax
```

### Important Configuration Notes

**SECRET_KEY**:
- Generate a strong random key
- Never share or commit to Git
- Use: `python -c "import secrets; print(secrets.token_hex(32))"`

**MONGODB_URI**:
- Replace `username` and `password`
- Ensure connection string includes database name
- Include TLS parameters for security

**APP_URL**:
- Development: `http://localhost:8000`
- Production: Your domain (e.g., `https://secureit.example.com`)

---

## 🚀 Running the Application

### Development Mode

```bash
# Ensure virtual environment is activated
source venv/bin/activate  # macOS/Linux
# OR
venv\Scripts\activate  # Windows

# Run application
python app.py
```

**Expected Output:**
```
✓ MongoDB connection successful
✓ Created directory: storage/uploads
✓ Created directory: storage/signed_documents
✓ Created directory: storage/qr_codes

🚀 Starting SecureIT...
📍 Running on: http://localhost:8000

 * Running on all addresses (0.0.0.0)
 * Running on http://127.0.0.1:8000
```

### Access Application

Open browser and navigate to:
```
http://localhost:8000
```

---

## 📖 User Manual

This comprehensive manual guides you through all features of SecureIT.

### 1. User Registration

**Purpose**: Create an account and generate RSA key pair.

**Steps:**

1. **Navigate to Registration**
   - Click "Register" in navigation bar
   - Or visit: `http://localhost:8000/auth/register`

2. **Fill Registration Form**
   ```
   Username:      [your-username]
   Email:         [your-email@example.com]
   Full Name:     [Your Full Name]
   Organization:  [Your Organization/University]
   Password:      [Strong password, 8+ characters]
   Confirm Pass:  [Same password]
   ```

3. **Submit Form**
   - Click "Register" button
   - System generates 2048-bit RSA key pair
   - This takes a few seconds

4. **Download Private Key**
   - **CRITICAL**: Private key file automatically downloads
   - Filename: `private_key_[username].pem`
   - **SAVE THIS FILE SECURELY**
   - You cannot download it again!

5. **Login**
   - Redirected to login page
   - Use your username and password

**⚠️ Important Notes:**

- **Private Key Security**:
  - Never share your private key
  - Store in secure location
  - Make backups
  - Required for signing documents

- **Password Requirements**:
  - Minimum 8 characters
  - Mix of uppercase and lowercase
  - Include numbers
  - Special characters recommended

**Screenshot Reference**: Registration form with key download notice

---

### 2. Document Upload

**Purpose**: Upload a PDF document and request signature from another user.

**Prerequisites**:
- You must be logged in
- Target signer must be registered in system
- Document must be PDF format (max 10MB)

**Steps:**

1. **Navigate to Upload**
   - Click "Upload" in navigation bar
   - Or visit dashboard → "Upload New Document"

2. **Prepare Your Document**
   - Ensure document is PDF format
   - File size under 10MB
   - Document is finalized (no further edits needed)

3. **Fill Upload Form**
   ```
   Select PDF File:     [Choose File] → Browse and select PDF
   Document Name:       [Meaningful title, e.g., "Employment Contract"]
   Description:         [Brief description of document]
   Request Signature:   [Select user from dropdown]
   ```

4. **Submit Upload**
   - Click "Upload Document"
   - System processes:
     - Validates PDF
     - Calculates SHA-256 hash
     - Stores in database
     - Sends notification to signer

5. **Confirmation**
   - Success message displayed
   - Redirected to dashboard
   - Document appears in "My Documents"
   - Status: **Pending Signature**

**Document Status Meanings:**

| Status | Description |
|--------|-------------|
| **Pending** | Awaiting signer's action |
| **Signed** | Successfully signed |
| **Rejected** | Signer declined to sign |

**Screenshot Reference**: Upload form and document list

---

### 3. Document Signing

**Purpose**: Digitally sign a document requested by another user.

**Prerequisites**:
- You must be the requested signer
- You must have your private key file (.pem)
- You must remember your password

**Steps:**

1. **Navigate to Pending Requests**
   - Click "Sign" in navigation bar
   - Or dashboard → "Pending Signatures"
   - View list of documents awaiting your signature

2. **Review Document**
   - Click "View Details" on document
   - Review document information:
     - Document name
     - Owner
     - Upload date
     - Description

3. **Download Original PDF**
   - Click "Download Original"
   - Review document content carefully
   - Ensure you agree to sign

4. **Start Signing Process**
   - Click "Sign Document" button
   - Signing page opens

5. **Provide Signing Credentials**
   ```
   Upload Private Key:  [Choose File] → Select your .pem file
   Private Key Password: [Your registration password]
   ```

6. **Sign Document**
   - Click "Sign Document" button
   - System performs:
     - Private key validation
     - Password verification
     - Document hash signing
     - QR code generation
     - PDF signature page creation

7. **Download Signed PDF**
   - Signed PDF automatically downloads
   - Filename: `signed_[original-name].pdf`
   - Document now has:
     - All original pages
     - New signature page at end
     - QR code with verification info

8. **Verify Signing Success**
   - Check dashboard
   - Document status: **Signed**
   - Signed date displayed

**What's in the Signed PDF:**

```
┌─────────────────────────────────────────┐
│        ORIGINAL DOCUMENT PAGES          │
│              (Unchanged)                │
├─────────────────────────────────────────┤
│      DIGITAL SIGNATURE PAGE             │
│                                         │
│  Document Status: DIGITALLY SIGNED      │
│  Signed by: [Your Name]                 │
│  Organization: [Your Org]               │
│  Signed on: [Timestamp]                 │
│  Signer Fingerprint: [SHA-256 Hash]     │
│                                         │
│  [QR CODE]                              │
│                                         │
│  Scan QR code to verify authenticity    │
│                                         │
│  WARNING: Any modification invalidates  │
│           the signature                 │
└─────────────────────────────────────────┘
```

**⚠️ Security Warnings:**

- **Never share private key file**
- **Use strong password**
- **Only sign documents you trust**
- **Keep signed PDF secure**

**Screenshot Reference**: Signing page and signed PDF preview

---

### 4. Signature Verification

**Purpose**: Verify authenticity and integrity of a signed document.

**Note**: Verification is **PUBLIC** - no login required.

#### Method A: Upload PDF Verification

**Steps:**

1. **Navigate to Verification Page**
   - Visit: `http://localhost:8000/verify`
   - Or click "Verify" in navigation bar

2. **Select Upload Tab**
   - Click "Upload Document" tab
   - This is default tab

3. **Upload Signed PDF**
   - Click "Choose File"
   - Select signed PDF
   - Must be PDF signed through SecureIT

4. **Submit Verification**
   - Click "Verify Document" button
   - System performs:
     - Hash calculation
     - Signature extraction
     - Cryptographic verification
     - Tampering detection

5. **Review Results**

**Case 1: Valid Document (Untampered)**
```
┌─────────────────────────────────────────┐
│  ✓ Signature Valid                      │
│  Document has not been modified and     │
│  signature is authentic                 │
├─────────────────────────────────────────┤
│  Signed by: [Signer Name]               │
│  Organization: [Org Name]               │
│  Document: [Document Title]             │
│  Signed on: [Date and Time]             │
│  Document Hash: [SHA-256 Hash]          │
│  Verification Method: PDF Upload        │
├─────────────────────────────────────────┤
│  Signature Valid: ✓ Yes                 │
│  Hash Match: ✓ Yes                      │
└─────────────────────────────────────────┘
```

**Case 2: Tampered Document**
```
┌─────────────────────────────────────────┐
│  ✗ Signature Invalid                    │
│  Document has been modified after       │
│  signing                                │
├─────────────────────────────────────────┤
│  Signature Valid: ✗ No                  │
│  Hash Match: ✗ No - Document Modified   │
│  Tampering Detected: Yes                │
└─────────────────────────────────────────┘
```

**Case 3: Not Found**
```
┌─────────────────────────────────────────┐
│  ⚠ Document Not Found                   │
│  This document was not signed through   │
│  our platform                           │
└─────────────────────────────────────────┘
```

#### Method B: QR Code Verification

**Steps:**

1. **Open Signed PDF**
   - View last page
   - Locate QR code

2. **Scan QR Code**
   - Use mobile device camera
   - Or QR code scanner app

3. **Automatic Verification**
   - QR data contains:
     - Signature
     - Document hash
     - Signer fingerprint
     - Timestamp
   - Instant verification

4. **View Results**
   - Similar to upload method
   - Faster verification
   - No file upload needed

**Screenshot Reference**: Verification page with both methods

---

### 5. Dashboard Management

**Purpose**: Central hub for all document management.

**Dashboard Sections:**

#### My Documents
- Documents you own
- Shows:
  - Document title
  - Requested signer
  - Status
  - Created date
- Actions:
  - View details
  - Download original
  - Download signed (if signed)

#### Documents to Sign
- Documents awaiting your signature
- Shows:
  - Document title
  - Owner
  - Upload date
- Actions:
  - View details
  - Sign document
  - Reject request

#### Statistics
- Total documents uploaded
- Total signatures completed
- Pending requests
- Recent activity

**Screenshot Reference**: Dashboard overview

---

## 💻 Cryptography Implementation

### RSA Key Generation

**Algorithm**: RSA (Rivest-Shamir-Adleman)
**Key Size**: 2048 bits
**Library**: Python `cryptography` package

```python
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.backends import default_backend

# Generate private key
private_key = rsa.generate_private_key(
    public_exponent=65537,  # Standard F4 exponent
    key_size=2048,          # 2048-bit key
    backend=default_backend()
)

# Derive public key
public_key = private_key.public_key()
```

**Why 2048 bits?**
- Recommended by NIST (National Institute of Standards and Technology)
- Secure until at least 2030
- Balance between security and performance

### Document Hashing

**Algorithm**: SHA-256 (Secure Hash Algorithm 256-bit)
**Purpose**: Create unique fingerprint of document

```python
import hashlib

def hash_document(file_path):
    sha256 = hashlib.sha256()
    with open(file_path, 'rb') as f:
        # Read file in chunks to handle large files
        for chunk in iter(lambda: f.read(4096), b""):
            sha256.update(chunk)
    return sha256.hexdigest()
```

**Properties**:
- **Deterministic**: Same document = same hash
- **One-way**: Cannot reverse hash to get document
- **Collision-resistant**: Virtually impossible to find two documents with same hash
- **Avalanche effect**: Small change = completely different hash

### Digital Signing

**Algorithm**: RSA-PSS (Probabilistic Signature Scheme)
**Padding**: PSS with MGF1-SHA256
**Hash Algorithm**: SHA-256

```python
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding

signature = private_key.sign(
    document_hash.encode(),
    padding.PSS(
        mgf=padding.MGF1(hashes.SHA256()),
        salt_length=padding.PSS.MAX_LENGTH
    ),
    hashes.SHA256()
)
```

**Why PSS?**
- More secure than PKCS#1 v1.5
- Probabilistic (uses random salt)
- Provably secure
- Recommended by modern standards

### Signature Verification

```python
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes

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
    return True
except InvalidSignature:
    print("✗ Signature invalid!")
    return False
```

### Password Security

**Algorithm**: bcrypt
**Cost Factor**: 12
**Salt**: Automatic (per password)

```python
import bcrypt

# Hash password
password_hash = bcrypt.hashpw(
    password.encode('utf-8'),
    bcrypt.gensalt(rounds=12)
)

# Verify password
is_valid = bcrypt.checkpw(
    password.encode('utf-8'),
    stored_hash
)
```

**Why bcrypt?**
- Adaptive (can increase cost over time)
- Salt included automatically
- Resistant to brute-force attacks
- Industry standard

---

## 🏗 Project Architecture

### Directory Structure

```
SecureIT/
├── app.py                      # Main Flask application
├── config.py                   # Configuration management
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables (not in Git)
├── .env.example                # Environment template
├── .gitignore                  # Git ignore rules
├── README.md                   # This file
│
├── models/                     # Database models
│   ├── __init__.py
│   ├── user.py                 # User model (authentication, keys)
│   ├── document.py             # Document model (upload, signing)
│   └── verification.py         # Verification log model
│
├── routes/                     # Flask blueprints
│   ├── __init__.py
│   ├── auth.py                 # Authentication routes
│   ├── dashboard.py            # Dashboard routes
│   ├── documents.py            # Document management routes
│   ├── signing.py              # Signing routes
│   └── verification.py         # Verification routes
│
├── utils/                      # Utility modules
│   ├── __init__.py
│   ├── crypto.py               # RSA operations
│   ├── pdf_handler.py          # PDF manipulation
│   ├── qr_generator.py         # QR code generation
│   └── validators.py           # Input validation
│
├── templates/                  # HTML templates
│   ├── base.html               # Base template with navbar
│   ├── index.html              # Landing page
│   ├── auth/                   # Authentication templates
│   │   ├── login.html
│   │   └── register.html
│   ├── dashboard/              # Dashboard templates
│   │   └── index.html
│   ├── documents/              # Document templates
│   │   ├── upload.html
│   │   ├── list.html
│   │   └── detail.html
│   ├── signing/                # Signing templates
│   │   ├── pending.html
│   │   └── sign.html
│   ├── verification/           # Verification templates
│   │   ├── verify.html
│   │   ├── result.html
│   │   └── history.html
│   └── errors/                 # Error pages
│       ├── 404.html
│       └── 500.html
│
├── static/                     # Static files
│   ├── css/                    # Stylesheets
│   │   ├── style.css           # Main stylesheet
│   │   ├── variables.css       # CSS variables
│   │   ├── reset.css           # CSS reset
│   │   ├── typography.css      # Typography styles
│   │   ├── utilities.css       # Utility classes
│   │   ├── buttons.css         # Button styles
│   │   ├── forms.css           # Form styles
│   │   ├── cards.css           # Card components
│   │   ├── badges.css          # Badge components
│   │   ├── alerts.css          # Alert messages
│   │   └── navigation.css      # Navigation styles
│   └── js/                     # JavaScript files
│       └── main.js             # Main JavaScript
│
└── storage/                    # Storage directories
    ├── uploads/                # Uploaded PDFs
    │   └── .gitkeep
    ├── signed_documents/       # Signed PDFs
    │   └── .gitkeep
    └── qr_codes/               # Generated QR codes
        └── .gitkeep
```

### Database Schema

**Collection: users**
```javascript
{
  _id: ObjectId,
  username: String (unique),
  email: String (unique),
  password_hash: String (bcrypt),
  full_name: String,
  organization: String,
  public_key: String (PEM format),
  public_key_fingerprint: String (SHA-256),
  created_at: DateTime,
  updated_at: DateTime
}
```

**Collection: documents**
```javascript
{
  _id: ObjectId,
  title: String,
  description: String,
  owner_id: ObjectId (ref: users),
  owner_name: String,
  original_file_path: String,
  signed_file_path: String,
  document_hash: String (SHA-256 of original),
  signed_document_hash: String (SHA-256 of signed),
  status: String (pending/signed/rejected),
  requested_signer_id: ObjectId (ref: users),
  requested_signer_name: String,
  signature: String (Base64),
  signature_metadata: {
    qr_code_data: String (JSON),
    qr_code_path: String,
    signed_at: DateTime,
    signer_fingerprint: String
  },
  created_at: DateTime,
  updated_at: DateTime
}
```

**Collection: verifications**
```javascript
{
  _id: ObjectId,
  document_hash: String,
  document_id: ObjectId (ref: documents),
  verifier_name: String,
  is_valid: Boolean,
  verification_method: String (upload/qr_scan),
  verification_details: {
    signature_valid: Boolean,
    hash_match: Boolean,
    signer_name: String,
    signed_date: DateTime,
    tampering_detected: Boolean
  },
  verified_at: DateTime
}
```

### Request Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    REQUEST FLOW                             │
└─────────────────────────────────────────────────────────────┘

User Request
     │
     ↓
┌─────────────┐
│   Flask     │  Route handling
│   Routes    │  (/auth, /documents, /signing, /verify)
└─────────────┘
     │
     ↓
┌─────────────┐
│  Business   │  Validation, Processing
│   Logic     │  (Routes + Utils)
└─────────────┘
     │
     ↓
┌─────────────┐
│   Models    │  Database operations
│  (MongoDB)  │  (User, Document, Verification)
└─────────────┘
     │
     ↓
┌─────────────┐
│  Database   │  Data persistence
│  (MongoDB   │  (Cloud Atlas)
│   Atlas)    │
└─────────────┘
     │
     ↓
Response to User
```

---

## 🧪 Testing Guide

### Manual Testing Checklist

#### Registration & Authentication
- [ ] Register new user with valid data
- [ ] Private key downloads automatically
- [ ] Login with correct credentials
- [ ] Login fails with wrong password
- [ ] Logout works properly

#### Document Upload
- [ ] Upload valid PDF (< 10MB)
- [ ] Upload fails with non-PDF file
- [ ] Upload fails with file > 10MB
- [ ] Document appears in dashboard
- [ ] Status shows "Pending"

#### Document Signing
- [ ] Pending request shows for signer
- [ ] Original PDF can be downloaded
- [ ] Sign with correct private key succeeds
- [ ] Sign fails with wrong private key
- [ ] Sign fails with wrong password
- [ ] Signed PDF downloads automatically
- [ ] Signed PDF has signature page
- [ ] QR code visible in signed PDF
- [ ] Status changes to "Signed"

#### Signature Verification
- [ ] Upload valid signed PDF → Shows "Valid"
- [ ] Signature Valid: ✓ Yes
- [ ] Hash Match: ✓ Yes
- [ ] Signer information displayed

#### Tampering Detection
- [ ] Modify signed PDF (add text/annotation)
- [ ] Upload modified PDF
- [ ] Shows "Invalid - Document Modified"
- [ ] Signature Valid: ✗ No
- [ ] Hash Match: ✗ No
- [ ] Tampering Detected: Yes

#### QR Code Verification
- [ ] Scan QR code from signed PDF
- [ ] Verification result displays
- [ ] Signature validated correctly

### Test Scenarios

**Scenario 1: Complete Signing Workflow**
1. User A registers → Downloads private key
2. User B registers → Downloads private key
3. User A uploads document → Requests signature from User B
4. User B signs document → Downloads signed PDF
5. Anyone verifies signed PDF → Shows valid
6. Anyone modifies signed PDF → Shows tampered

**Scenario 2: Multiple Signers**
1. Upload 3 documents
2. Request signatures from 3 different users
3. All 3 sign their respective documents
4. Verify all 3 signed documents
5. All show valid

**Scenario 3: Rejection Workflow**
1. User A uploads document → Requests signature from User B
2. User B rejects signature request
3. Status shows "Rejected"
4. User A can see rejection in dashboard

---

## 🔒 Security Features

### Implemented Security Measures

#### 1. Cryptographic Security
- ✅ RSA-2048 encryption (NIST recommended)
- ✅ SHA-256 hashing (collision-resistant)
- ✅ RSA-PSS padding (provably secure)
- ✅ bcrypt password hashing (adaptive cost)

#### 2. Private Key Protection
- ✅ Private keys NEVER stored on server
- ✅ Password-encrypted private keys
- ✅ User-only access to private keys
- ✅ Downloadable once during registration

#### 3. Session Security
- ✅ Flask-Login session management
- ✅ Secure cookie handling
- ✅ HttpOnly cookies (XSS protection)
- ✅ SameSite cookies (CSRF protection)
- ✅ Automatic session timeout

#### 4. Input Validation
- ✅ File type validation (PDF only)
- ✅ File size limits (10MB max)
- ✅ Email format validation
- ✅ Username validation (alphanumeric + underscore)
- ✅ Password strength requirements
- ✅ SQL injection prevention (MongoDB parameterized queries)
- ✅ XSS prevention (template escaping)

#### 5. Data Protection
- ✅ Password hashing (bcrypt, cost 12)
- ✅ Salted passwords (automatic with bcrypt)
- ✅ Secure file storage
- ✅ MongoDB authentication
- ✅ TLS/SSL for database connections

#### 6. Tampering Detection
- ✅ Document hash verification
- ✅ Signature validation
- ✅ PDF metadata tracking
- ✅ Three-level detection system

### Security Best Practices

**For Users:**
1. **Private Key Management**
   - Store private key in secure location
   - Never share private key with anyone
   - Make encrypted backups
   - Use strong password

2. **Password Security**
   - Use strong, unique password
   - Minimum 8 characters
   - Mix of letters, numbers, symbols
   - Don't reuse passwords

3. **Document Security**
   - Only sign documents you trust
   - Review documents carefully before signing
   - Keep signed PDFs secure
   - Don't modify signed documents

**For Administrators:**
1. **Production Deployment**
   - Use HTTPS (TLS/SSL certificate)
   - Set `SESSION_COOKIE_SECURE=True`
   - Use strong `SECRET_KEY`
   - Restrict MongoDB network access
   - Regular security updates

2. **Database Security**
   - Use strong database passwords
   - Enable MongoDB authentication
   - Whitelist specific IPs (not 0.0.0.0/0)
   - Enable audit logs

3. **Monitoring**
   - Log all verification attempts
   - Monitor failed login attempts
   - Track suspicious activity
   - Regular security audits

---

## 🛠 Troubleshooting

### Common Issues and Solutions

#### Issue 1: MongoDB Connection Failed

**Error:**
```
✗ MongoDB connection failed: [SSL: TLSV1_ALERT_INTERNAL_ERROR]
```

**Solutions:**
1. **Check Network Access**
   - MongoDB Atlas → Network Access
   - Add IP address: 0.0.0.0/0 (development)
   - Wait 2-3 minutes for propagation

2. **Verify Connection String**
   - Ensure password doesn't have special characters
   - URL-encode password if needed
   - Include `?retryWrites=true&w=majority&tls=true`

3. **Update .env**
   ```env
   MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/secureit?retryWrites=true&w=majority&tls=true
   ```

#### Issue 2: Private Key Download Not Working

**Symptoms:**
- Registration successful but no file downloads
- Browser blocks download

**Solutions:**
1. **Check Browser Settings**
   - Allow downloads from localhost
   - Disable download blocking

2. **Try Different Browser**
   - Chrome, Firefox, Safari support auto-download

3. **Manual Download**
   - Check browser's downloads folder
   - File may be named differently

#### Issue 3: "Document Not Found" During Verification

**Symptoms:**
- Signed PDF shows "Document not found"
- Database has the document

**Causes & Solutions:**

**Cause 1: Old Signed Document (No Metadata)**
- Solution: Sign new document after latest update
- Old documents don't have PDF metadata

**Cause 2: Document Tampered**
- Solution: Expected behavior
- Modified PDFs can't be verified

**Cause 3: Wrong Database**
- Solution: Check `MONGODB_DB_NAME` in .env
- Ensure using correct database

#### Issue 4: Signing Fails with "Invalid Private Key"

**Error:**
```
Invalid private key or password
```

**Solutions:**
1. **Verify Private Key File**
   - Use the .pem file from registration
   - File should start with `-----BEGIN ENCRYPTED PRIVATE KEY-----`

2. **Check Password**
   - Use registration password (not login password if different)
   - Password is case-sensitive

3. **Re-download Private Key**
   - Not possible - key only downloadable once
   - Register new account if key lost

#### Issue 5: Port 8000 Already in Use

**Error:**
```
OSError: [Errno 48] Address already in use
```

**Solutions:**

**macOS/Linux:**
```bash
# Find process using port 8000
lsof -ti:8000

# Kill process
kill -9 <PID>

# Or kill directly
lsof -ti:8000 | xargs kill -9
```

**Windows:**
```cmd
# Find process
netstat -ano | findstr :8000

# Kill process
taskkill /PID <PID> /F
```

**Alternative:**
```python
# Change port in app.py
app.run(
    debug=True,
    host='0.0.0.0',
    port=8080  # Use different port
)
```

#### Issue 6: CSS Not Loading

**Symptoms:**
- Website looks unstyled
- Plain HTML only

**Solutions:**
1. **Check Static Files**
   ```bash
   ls -la static/css/
   # Should show style.css and other CSS files
   ```

2. **Clear Browser Cache**
   - Ctrl+F5 (Windows/Linux)
   - Cmd+Shift+R (macOS)

3. **Check Flask Static Folder**
   - Ensure `static/` directory exists
   - CSS files in `static/css/`

#### Issue 7: QR Code Not Showing in PDF

**Symptoms:**
- Signed PDF has signature page
- But QR code is missing

**Solutions:**
1. **Check QR Code Generation**
   ```bash
   ls -la storage/qr_codes/
   # Should have .png files
   ```

2. **Verify qrcode Library**
   ```bash
   pip install --upgrade qrcode[pil]
   ```

3. **Check Permissions**
   ```bash
   chmod 755 storage/qr_codes
   ```

---

## 🚀 Future Enhancements

### Planned Features

#### Phase 1: Multi-Signature Support
- Multiple signers per document
- Signature workflow (sequential/parallel)
- Approval chains

#### Phase 2: Email Notifications
- Signature request notifications
- Document signed notifications
- Verification alerts
- Reminder emails

#### Phase 3: Document Templates
- Reusable document templates
- Auto-fill fields
- Template library

#### Phase 4: Mobile Application
- iOS app
- Android app
- Mobile signature
- Camera QR scanning

#### Phase 5: Advanced Features
- Blockchain integration for audit trail
- Two-factor authentication (2FA)
- API endpoints (REST/GraphQL)
- Batch document signing
- Document expiration dates
- Signature revocation

#### Phase 6: Enterprise Features
- Organization management
- Role-based access control (RBAC)
- Document workflows
- Audit logs
- Compliance reports
- SSO integration

---

## 📚 Credits & References

### Development Team
**Final Project - Cryptography Course**
Institut Teknologi Sepuluh Nopember (ITS)

### Technologies Used
- **Python Cryptography Library**: RSA implementation
- **Flask Framework**: Web application framework
- **MongoDB Atlas**: Cloud database service
- **PyPDF2 & ReportLab**: PDF manipulation
- **qrcode**: QR code generation

### Cryptographic Standards & References

**RSA Cryptography:**
- RFC 8017: PKCS #1: RSA Cryptography Specifications Version 2.2
- NIST SP 800-56B: Recommendation for Pair-Wise Key Establishment

**Digital Signatures:**
- NIST FIPS 186-4: Digital Signature Standard (DSS)
- RFC 3447: Public-Key Cryptography Standards (PKCS) #1

**Hashing:**
- NIST FIPS 180-4: Secure Hash Standard (SHS)
- RFC 6234: US Secure Hash Algorithms

**Password Security:**
- NIST SP 800-63B: Digital Identity Guidelines
- bcrypt algorithm documentation

### Educational Resources
- Python Cryptography Documentation
- MongoDB Documentation
- Flask Documentation
- OWASP Security Guidelines

### Inspiration
- **E-Materai**: Indonesia's official electronic stamp duty
- **DocuSign**: Digital signature solutions
- **Adobe Sign**: PDF digital signatures

---

## ⚠️ Disclaimer

**Educational Purpose:**
This project was developed as a final project for an academic Cryptography course. While it implements industry-standard cryptographic algorithms and security best practices, it is intended for educational purposes.

**Production Use:**
Before deploying to production:
- Conduct thorough security audit
- Implement additional security measures
- Consult with security professionals
- Ensure compliance with local regulations
- Obtain legal review for digital signature validity

**Security Notice:**
- Use HTTPS in production
- Regular security updates
- Professional security audit recommended
- Follow security best practices

---

## 📄 License

This project is developed for educational purposes as part of a Cryptography course at Institut Teknologi Sepuluh Nopember (ITS).

---

## 🔐 Remember

**Private Key Security:**
- Your private key is your digital identity
- Never share it with anyone
- Store it securely
- Make encrypted backups
- If lost, you cannot sign new documents

**Questions or Issues?**
- Review this documentation thoroughly
- Check Troubleshooting section
- Verify configuration settings
- Test with sample documents first

---

**Built with ❤️ using RSA-2048 Cryptography**

**🔒 SecureIT - Where Security Meets Simplicity**
