import logging
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import make_password, check_password, identify_hasher
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.cache import cache
from django.http import HttpResponseForbidden
from .models import Note, UserProfile

# Configure security logger for FLAW 5 fix
security_logger = logging.getLogger('security')
if not security_logger.handlers:
    handler = logging.FileHandler('security.log')
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    security_logger.addHandler(handler)
    security_logger.setLevel(logging.WARNING)


def _is_hashed(value):
    try:
        identify_hasher(value)
        return True
    except ValueError:
        return False


def _migrate_all_plaintext_pins():
    """Converts any remaining plaintext recovery PINs in the database to Django password hashes."""
    for profile in UserProfile.objects.all():
        if not _is_hashed(profile.recovery_pin):
            profile.recovery_pin = make_password(profile.recovery_pin)
            profile.save(update_fields=['recovery_pin'])


def register_view(request):
    error = None
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        recovery_pin = request.POST.get('recovery_pin', '').strip()

        if not username or not password or not recovery_pin:
            error = "All fields are required."
        elif User.objects.filter(username=username).exists():
            error = "Username already exists."
        else:
            # =========================================================
            # FLAW 4 (A07:2021 - Identification and Authentication Failures):
            # Weak passwords (e.g., "1", "123") are accepted without any
            # password complexity or length validation.
            # =========================================================
            user = User.objects.create_user(username=username, password=password)

            # --- FIX 4 (Part A - Password Strength Validation): Uncomment below and comment out line above ---
            # try:
            #     validate_password(password)
            #     user = User.objects.create_user(username=username, password=password)
            # except ValidationError as e:
            #     error = " ".join(e.messages)
            #     return render(request, 'notes/register.html', {'error': error})
            # ------------------------------------------------------------------------------------------------

            # =========================================================
            # FLAW 2 (A02:2021 - Cryptographic Failures):
            # Sensitive recovery PIN is stored in plaintext in the database.
            # =========================================================
            UserProfile.objects.create(user=user, recovery_pin=recovery_pin)

            # --- FIX 2 (Part A - Hash Sensitive PIN): Uncomment below and comment out line above ---
            # hashed_pin = make_password(recovery_pin)
            # UserProfile.objects.create(user=user, recovery_pin=hashed_pin)
            # ---------------------------------------------------------------------------------------

            login(request, user)
            return redirect('index')

    return render(request, 'notes/register.html', {'error': error})


def login_view(request):
    error = None
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        # --- FIX 4 (Part B1 - Block Brute-Force Attempts): Uncomment below ---
        # cache_key = f"failed_login_{username}"
        # attempts = cache.get(cache_key, 0)
        # if attempts >= 5:
        #     security_logger.warning(f"Blocked brute-force login attempt for user '{username}' from IP {request.META.get('REMOTE_ADDR')}")
        #     return render(request, 'notes/login.html', {'error': 'Too many failed login attempts. Try again in 5 minutes.'})
        # ---------------------------------------------------------------------

        user = authenticate(request, username=username, password=password)
        if user is not None:
            # --- FIX 4 (Part B2 - Reset Counter on Success): Uncomment below ---
            # cache.delete(f"failed_login_{username}")
            # -------------------------------------------------------------------
            login(request, user)
            return redirect('index')
        else:
            # =========================================================
            # FLAW 4 (A07:2021 - Identification and Authentication Failures):
            # Unlimited login attempts allowed (no rate limiting / lockout).
            #
            # FLAW 5 (A09:2021 - Security Logging and Monitoring Failures):
            # Failed authentication attempts are not logged at all.
            # =========================================================
            error = "Invalid username or password."

            # --- FIX 4 (Part B3 - Increment Failed Attempts): Uncomment below ---
            # cache.set(cache_key, attempts + 1, timeout=300)
            # --------------------------------------------------------------------

            # --- FIX 5 (Part A - Log Failed Login Attempts): Uncomment below ---
            # security_logger.warning(
            #     f"Failed login attempt for username='{username}' from IP={request.META.get('REMOTE_ADDR')}"
            # )
            # -------------------------------------------------------------------

    return render(request, 'notes/login.html', {'error': error})


def logout_view(request):
    logout(request)
    return redirect('login')


def reset_password_with_pin(request):
    """Allows resetting password using the recovery PIN."""
    message = None
    error = None
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        pin = request.POST.get('recovery_pin', '').strip()
        new_password = request.POST.get('new_password', '')

        try:
            user = User.objects.get(username=username)
            profile = user.profile

            # =========================================================
            # FLAW 2 (A02:2021 - Cryptographic Failures):
            # Plaintext comparison of unencrypted secret PIN.
            # =========================================================
            pin_valid = (profile.recovery_pin == pin)

            # --- FIX 2 (Part B - Migrate Legacy Plaintext PINs & Verify Hashed PIN): Uncomment below and comment out line above ---
            # _migrate_all_plaintext_pins()
            # profile.refresh_from_db()
            # pin_valid = check_password(pin, profile.recovery_pin)
            # ----------------------------------------------------------------------------------------------------------------------

            if pin_valid:
                # --- FIX 4 (Part C - Validate New Password Before Setting It): Uncomment below (keep user.set_password active!) ---
                # validate_password(new_password, user=user)
                # ------------------------------------------------------------------------------------------------------------------

                # =========================================================
                # FLAW 4 (A07:2021 - Identification and Authentication Failures):
                # New password set during PIN reset is not validated for strength.
                # =========================================================
                user.set_password(new_password)
                user.save()
                message = "Password updated successfully."
            else:
                error = "Invalid recovery PIN."

        except ValidationError as e:
            error = " ".join(e.messages)
        except (User.DoesNotExist, UserProfile.DoesNotExist):
            error = "Invalid username or recovery PIN."

    return render(request, 'notes/reset_pin.html', {'message': message, 'error': error})


@login_required
def index(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        content = request.POST.get('content', '').strip()
        is_public = request.POST.get('is_public') == 'on'
        if title and content:
            Note.objects.create(
                owner=request.user,
                title=title,
                content=content,
                is_public=is_public
            )
            return redirect('index')

    my_notes = Note.objects.filter(owner=request.user).order_by('-created_at')
    public_notes = Note.objects.filter(is_public=True).exclude(owner=request.user).order_by('-created_at')
    return render(request, 'notes/index.html', {
        'my_notes': my_notes,
        'public_notes': public_notes,
    })


@login_required
def note_detail(request, note_id):
    # =========================================================
    # FLAW 1 (A01:2021 - Broken Access Control):
    # Any logged-in user can view ANY private note by changing
    # note_id in the URL (/note/2/), because ownership and
    # is_public status are never checked.
    # =========================================================
    note = get_object_or_404(Note, id=note_id)

    # --- FIX 1 (Enforce Authorization & Log Unauthorized Access): Uncomment below and comment out line above ---
    # note = get_object_or_404(Note, id=note_id)
    # if note.owner != request.user and not note.is_public:
    #     security_logger.warning(
    #         f"Unauthorized access attempt by user='{request.user.username}' to private note_id={note_id}"
    #     )
    #     return HttpResponseForbidden("403 Forbidden: You do not have permission to view this private note.")
    # -----------------------------------------------------------------------------------------------------------

    return render(request, 'notes/detail.html', {'note': note})


@login_required
def search_notes(request):
    query = request.GET.get('q', '')
    results = []
    if query:
        # =========================================================
        # FLAW 3 (A03:2021 - Injection):
        # Raw SQL query built via f-string concatenation allows
        # SQL Injection (e.g., searching: ' OR 1=1 -- exposes all
        # private notes of all users).
        # =========================================================
        sql = f"SELECT * FROM notes_note WHERE owner_id = {request.user.id} AND title LIKE '%{query}%'"
        results = list(Note.objects.raw(sql))

        # --- FIX 3 (Use Django ORM Parameterized Query): Uncomment below and comment out 2 lines above ---
        # results = Note.objects.filter(owner=request.user, title__icontains=query)
        # -------------------------------------------------------------------------------------------------

    return render(request, 'notes/search.html', {'query': query, 'results': results})