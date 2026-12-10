# Cyber Security Base 2026 - Project I (SecureNotes)

## Overview

SecureNotes is a deliberately vulnerable Django web application created for the
Introduction to Cyber Security MOOC (Project I). It demonstrates 5 distinct
security vulnerabilities from the **OWASP Top 10:2021** list along with their
commented-out fixes in the backend code.

**Tested Environment:**

- Python 3.12+
- Django 6.1.4

## OWASP Top 10:2021 Categories Included

| Flaw | OWASP Category | Vulnerability |
|------|----------------|---------------|
| **FLAW 1** | A01:2021 – Broken Access Control | IDOR on private notes |
| **FLAW 2** | A02:2021 – Cryptographic Failures | Plaintext storage & comparison of recovery PIN |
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

### Windows

1. Clone the repository and enter the project directory:

   ```powershell
   git clone https://github.com/anhelinaPriadko/csb-project.git
   cd csb-project
   ```

2. Create a virtual environment:

   ```powershell
   python -m venv venv
   ```

3. Activate the virtual environment:

   - **PowerShell:**

     ```powershell
     .\venv\Scripts\Activate.ps1
     ```

     > **Note:** If script execution is disabled, run the following command first:
     >
     > ```powershell
     > Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
     > ```

   - **Command Prompt (CMD):**

     ```cmd
     venv\Scripts\activate.bat
     ```

4. Install Django:

   ```powershell
   pip install django
   ```

5. Apply database migrations:

   ```powershell
   python manage.py migrate
   ```

6. Start the development server:

   ```powershell
   python manage.py runserver
   ```

7. Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your browser.

## Testing the Fixes

All fixes are included directly in [`notes/views.py`](notes/views.py) as
commented-out blocks labeled **FIX 1** through **FIX 5**.

### General Steps

1. Uncomment all parts of the target `FIX` in `notes/views.py`.
2. Comment out the corresponding vulnerable `FLAW` lines directly above the fix
   (unless noted otherwise below).
3. Save the file and let the Django development server reload.

### Specific Notes for Multi-Part Fixes

#### FIX 1 – Broken Access Control

Comment out the following line under `FLAW 1`:

```python
note = get_object_or_404(Note, id=note_id)
```

Uncomment the entire `FIX 1` block below it.

#### FIX 2 – Cryptographic Failures

> **Important:** Activate both parts in `notes/views.py`.

- **Part A** in `register_view` — hashes new recovery PINs via `make_password`.

- **Part B** in `reset_password_with_pin` — migrates all existing plaintext PINs
  in the database to hashed format via `_migrate_all_plaintext_pins()` and
  verifies the submitted PIN using `check_password`.

To immediately migrate all legacy plaintext PINs in the database without
waiting for a password reset request, you can also run:

```bash
python manage.py shell -c "from notes.views import _migrate_all_plaintext_pins; _migrate_all_plaintext_pins()"
```

#### FIX 3 – Injection

Comment out the raw SQL lines under `FLAW 3` and uncomment the ORM query
in `FIX 3`.

#### FIX 4 – Identification and Authentication Failures

> **Important:** Activate all three parts (Part A, Part B, and Part C)
> in `notes/views.py` to enforce strong passwords everywhere and block
> brute-force attacks.

- **Part A** in `register_view` — enforces `validate_password` during
  user registration.

- **Part B** in `login_view` — enforces cache-based rate limiting after
  5 failed attempts. Uncomment all three sub-blocks (B1, B2, and B3):

  1. Checking `attempts >= 5` (**Part B1**).
  2. Deleting the cache key on successful authentication (**Part B2**).
  3. Incrementing the counter on failed authentication (**Part B3**).

- **Part C** in `reset_password_with_pin` — validates the new password via
  `validate_password(new_password, user=user)` before updating it.

> **Note:** Keep `user.set_password(new_password)` active when enabling
> Part C (do not comment it out).

#### FIX 5 – Security Logging and Monitoring Failures

> **Important:** Do not remove the following line in `login_view`:
>
> ```python
> error = "Invalid username or password."
> ```

Simply uncomment the `security_logger.warning(...)` block under **FIX 5 (Part A)**
so failed login attempts are recorded in `security.log`.

Optionally, activate **FIX 1** to also log unauthorized note access.

## Screenshots

Before-and-after screenshots demonstrating each vulnerability and its fix
are located in the [`screenshots/`](screenshots/) directory:

- `flaw-1-before-1.png` / `flaw-1-after-1.png` — User `Bob` accessing `alice`'s private note (`/note/1/`) before the fix and receiving `403 Forbidden` after enabling `FIX 1`.
- `flaw-2-before-1.png` / `flaw-2-after-1.png` / `flaw-2-after-2.png` / `flaw-2-after-3.png` — Plaintext recovery PINs in the database before `FIX 2`, PBKDF2-hashed PINs after migration, the submitted password reset form, and the confirmation message after successful password recovery via `/reset-pin/`.
- `flaw-3-before-1.png` / `flaw-3-after-1.png` — SQL injection payload `' OR 1=1 --` leaking `alice`'s private note in search results before `FIX 3` and returning no results after enabling ORM filtering.
- `flaw-4-before-1.png` / `flaw-4-after-1.png` — Authenticated session (`Logged in as: testweak1`) immediately following registration with a single-character password before `FIX 4 (Part A)`, and the validation error shown upon submitting a weak password after the fix.
- `flaw-4-before-2.png` / `flaw-4-after-2.png` — Authenticated session (`Logged in as: alice`) achieved after more than five consecutive failed login attempts before `FIX 4 (Part B)`, and the 5-minute rate-limit lockout message displayed after enabling the fix.
- `flaw-4-after-3.png` — Password validation error shown on `/reset-pin/` when attempting to set a weak new password after enabling `FIX 4 (Part C)`.
- `flaw-5-before-1.png` / `flaw-5-after-1.png` — Empty `security.log` after failed login attempts before `FIX 5`, and recorded warning entries with timestamps, usernames, and client IP addresses after enabling logging.