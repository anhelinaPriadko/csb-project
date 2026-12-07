# Cyber Security Base 2026 - Project I (SecureNotes)

## Overview

SecureNotes is a deliberately vulnerable Django web application created for the
Introduction to Cyber Security MOOC (Project I). It demonstrates 5 distinct
security vulnerabilities from the **OWASP Top 10:2021** list along with their
commented-out fixes in the backend code.

## OWASP Top 10:2021 Categories Included

| Flaw | OWASP Category | Vulnerability |
|------|----------------|---------------|
| **FLAW 1** | A01:2021 – Broken Access Control | IDOR on private notes |
| **FLAW 2** | A02:2021 – Cryptographic Failures | Plaintext storage of recovery PIN |
| **FLAW 3** | A03:2021 – Injection | SQL Injection in note search |
| **FLAW 4** | A07:2021 – Identification and Authentication Failures | Weak passwords & no brute-force protection |
| **FLAW 5** | A09:2021 – Security Logging and Monitoring Failures | Missing security event logs |

## Installation & Running Instructions

### Linux / macOS

1. Clone the repository and enter the project directory:

   ```bash
   git clone https://github.com/anhelinaPriadko/csb-project.git
   cd csb-project
   ```

2. Create and activate a virtual environment:

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Install Django:

   ```bash
   pip install django
   ```

4. Apply database migrations:

   ```bash
   python manage.py migrate
   ```

5. Start the development server:

   ```bash
   python manage.py runserver
   ```

6. Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your browser.

### Windows (Command Prompt / PowerShell)

1. Clone the repository and enter the project directory:

   ```powershell
   git clone https://github.com/anhelinaPriadko/csb-project.git
   cd csb-project-1
   ```

2. Create and activate a virtual environment:

   ```powershell
   python -m venv venv
   venv\Scripts\activate
   ```

3. Install Django:

   ```powershell
   pip install django
   ```

4. Apply database migrations:

   ```powershell
   python manage.py migrate
   ```

5. Start the development server:

   ```powershell
   python manage.py runserver
   ```

6. Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your browser.

## Testing the Fixes

All fixes are included directly in `notes/views.py` as commented-out blocks
labeled **FIX 1** through **FIX 5**.

To verify a fix:

1. Uncomment the corresponding `FIX` block.
2. Comment out the vulnerable `FLAW` lines above it.
3. Restart or reload the application.

## Screenshots

Before-and-after screenshots demonstrating each vulnerability and its fix
are located in the [`screenshots/`](screenshots/) directory.