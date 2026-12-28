import logging
import threading

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login as auth_login, logout as auth_logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.views import PasswordResetConfirmView
from django.contrib.messages.views import SuccessMessageMixin
from django.core.cache import caches
from django.core.mail import send_mail
from django.db import IntegrityError
from django.shortcuts import redirect, render
from django.urls import reverse, reverse_lazy
from django.utils.encoding import force_bytes
from django.utils.http import url_has_allowed_host_and_scheme, urlsafe_base64_encode

from .forms import PasswordForgotForm, UserForm, UserProfileForm, UserRegistrationForm
from .models import UserProfile

logger = logging.getLogger(__name__)


def _rl_cache():
    try:
        return caches["ratelimit"]
    except Exception:
        return caches["default"]


def _client_ip(request):
    xff = request.META.get("HTTP_X_FORWARDED_FOR") or ""
    if xff:
        parts = [p.strip() for p in xff.split(",") if p.strip()]
        if parts:
            # Take the entry appended by the outermost trusted reverse proxy
            hop_count = max(1, int(getattr(settings, "TRUSTED_PROXY_COUNT", 1)))
            idx = max(0, len(parts) - hop_count)
            return parts[idx]
    return request.META.get("REMOTE_ADDR") or "unknown"


def _is_rate_limited(bucket: str, request, limit: int, window_seconds: int, *, identifier: str = "") -> bool:
    """Atomic fixed-window rate limiter on the isolated `ratelimit` cache alias."""
    c = _rl_cache()
    subject = identifier.strip().lower()[:128] if identifier else _client_ip(request)
    key = f"rl:{bucket}:{subject}"
    if c.add(key, 1, timeout=window_seconds):
        return False
    try:
        count = c.incr(key)
    except ValueError:
        c.set(key, 1, timeout=window_seconds)
        return False
    return count > limit


class BrandedPasswordResetConfirmView(SuccessMessageMixin, PasswordResetConfirmView):
    template_name = 'accounts/reset_confirm.html'
    success_url = reverse_lazy('accounts:login')
    success_message = "Your password has been reset successfully. You can now sign in."


def register_view(request):
    """
    Handles registration of new users and auto-logs them in.
    """
    if request.user.is_authenticated:
        return redirect('dashboard:index')

    if request.method == 'POST':
        if _is_rate_limited("register", request, limit=getattr(settings, "RATE_LIMIT_REGISTER", 10), window_seconds=3600):
            messages.error(request, "Too many registration attempts. Please try again later.")
            return render(request, 'accounts/register.html', {'form': UserRegistrationForm()}, status=429)
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.email = form.cleaned_data['email']
            user.set_password(form.cleaned_data['password'])
            try:
                user.save()
            except IntegrityError:
                form.add_error(None, "An account with this username or email already exists.")
                messages.error(request, "Please correct the registration errors below.")
                return render(request, 'accounts/register.html', {'form': form})

            auth_login(request, user)
            messages.success(request, f"Welcome to StartupSphere AI, {user.username}! Your profile has been initialized.")
            return redirect('dashboard:index')
        else:
            messages.error(request, "Please correct the registration errors below.")
    else:
        form = UserRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """
    Logs in existing users, honoring safe ?next= redirects and remember-me preference.
    """
    if request.user.is_authenticated:
        return redirect('dashboard:index')

    next_url = request.POST.get('next') or request.GET.get('next') or ''

    if request.method == 'POST':
        attempted_username = (request.POST.get('username') or '').strip().lower()
        ip_limited = _is_rate_limited(
            "login", request, limit=getattr(settings, "RATE_LIMIT_LOGIN", 15), window_seconds=900
        )
        user_limited = bool(attempted_username) and _is_rate_limited(
            "login_user",
            request,
            limit=getattr(settings, "RATE_LIMIT_LOGIN_USER", 10),
            window_seconds=900,
            identifier=attempted_username,
        )
        if ip_limited or user_limited:
            messages.error(request, "Too many sign-in attempts. Please wait a few minutes and try again.")
            return render(request, 'accounts/login.html', {'form': AuthenticationForm(), 'next': next_url}, status=429)
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            auth_login(request, user)
            if not request.POST.get('remember_me'):
                request.session.set_expiry(0)
            messages.success(request, f"Welcome back, {user.username}!")
            if next_url and url_has_allowed_host_and_scheme(
                url=next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            return redirect('dashboard:index')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()

    return render(request, 'accounts/login.html', {'form': form, 'next': next_url})


def logout_view(request):
    """
    Logs out authenticated sessions.
    """
    if request.method == 'POST':
        auth_logout(request)
        messages.success(request, "You have been successfully signed out.")
    return redirect('core:landing')


@login_required
def profile_view(request):
    """
    Edits standard user parameters and profile experience attributes in a single form block.
    """
    user_profile, _ = UserProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        u_form = UserForm(request.POST, instance=request.user)
        p_form = UserProfileForm(request.POST, instance=user_profile)

        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, "Your profile details have been successfully updated.")
            return redirect('accounts:profile')
        else:
            messages.error(request, "Please correct the profile errors below.")
    else:
        u_form = UserForm(instance=request.user)
        p_form = UserProfileForm(instance=user_profile)

    context = {
        'u_form': u_form,
        'p_form': p_form,
    }
    return render(request, 'accounts/profile.html', context)


@login_required
def change_password_view(request):
    """
    Allows authenticated users to securely update their password.
    """
    if request.method == 'POST':
        if _is_rate_limited(
            "change_pw",
            request,
            limit=getattr(settings, "RATE_LIMIT_CHANGE_PW", 10),
            window_seconds=900,
            identifier=f"uid:{request.user.pk}",
        ):
            messages.error(request, "Too many password change attempts. Please wait a few minutes and try again.")
            return render(request, 'accounts/change_password.html', {'form': PasswordChangeForm(request.user)}, status=429)
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, "Your password has been updated successfully.")
            return redirect('accounts:profile')
        else:
            messages.error(request, "Please correct the password errors below.")
    else:
        form = PasswordChangeForm(request.user)

    return render(request, 'accounts/change_password.html', {'form': form})


def _send_reset_email_async(user_id: int, username: str, email: str, reset_url: str, from_email: str) -> None:
    try:
        send_mail(
            subject="StartupSphere AI — Password Reset Request",
            message=(
                f"Hello {username},\n\n"
                f"A password reset was requested for your StartupSphere AI account.\n"
                f"Use the link below to set a new password:\n{reset_url}\n\n"
                f"If you did not request this, you can safely ignore this email."
            ),
            from_email=from_email,
            recipient_list=[email],
            fail_silently=False,
        )
    except Exception:
        logger.exception("Failed to send password reset email for user_id=%s", user_id)


def forgot_password_view(request):
    """
    Sends a standard tokenized password reset link via EMAIL_BACKEND without
    enumerating accounts (including via SMTP timing) or resetting passwords inline.
    """
    if request.method == 'POST':
        if _is_rate_limited("forgot_pw", request, limit=getattr(settings, "RATE_LIMIT_FORGOT_PW", 5), window_seconds=3600):
            messages.error(request, "Too many password reset requests. Please try again later.")
            return render(request, 'accounts/forgot_password.html', {'form': PasswordForgotForm()}, status=429)
        form = PasswordForgotForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            # Per-target-email limit prevents email bombing from rotating IPs
            if not _is_rate_limited(
                "forgot_pw_email",
                request,
                limit=getattr(settings, "RATE_LIMIT_FORGOT_PW_EMAIL", 3),
                window_seconds=3600,
                identifier=email,
            ):
                matching_users = User.objects.filter(email__iexact=email, is_active=True)
                from_email = getattr(settings, "DEFAULT_FROM_EMAIL", "noreply@startupsphere.local")
                site_url = getattr(settings, "SITE_URL", "")
                for user in matching_users:
                    uid = urlsafe_base64_encode(force_bytes(user.pk))
                    token = default_token_generator.make_token(user)
                    reset_path = reverse('accounts:password_reset_confirm', kwargs={'uidb64': uid, 'token': token})
                    reset_url = f"{site_url}{reset_path}" if site_url else request.build_absolute_uri(reset_path)
                    # Dispatch asynchronously so response timing does not reveal whether an email exists
                    threading.Thread(
                        target=_send_reset_email_async,
                        args=(user.pk, user.username, user.email, reset_url, from_email),
                        name=f"pwreset-{user.pk}",
                        daemon=True,
                    ).start()

            messages.info(
                request,
                "If an account exists for that email address, a password reset link has been sent."
            )
            return redirect('accounts:login')
    else:
        form = PasswordForgotForm()

    return render(request, 'accounts/forgot_password.html', {'form': form})
