from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login as auth_login, logout as auth_logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.shortcuts import redirect, render
from django.utils.encoding import force_bytes
from django.utils.http import url_has_allowed_host_and_scheme, urlsafe_base64_encode

from .forms import PasswordForgotForm, UserForm, UserProfileForm, UserRegistrationForm
from .models import UserProfile


def register_view(request):
    """
    Handles registration of new users and auto-logs them in.
    """
    if request.user.is_authenticated:
        return redirect('dashboard:index')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.email = form.cleaned_data['email']
            user.set_password(form.cleaned_data['password'])
            user.save()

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


def forgot_password_view(request):
    """
    Sends a standard tokenized password reset link via EMAIL_BACKEND without
    enumerating accounts or resetting passwords inline.
    """
    if request.method == 'POST':
        form = PasswordForgotForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            matching_users = User.objects.filter(email__iexact=email, is_active=True)
            for user in matching_users:
                uid = urlsafe_base64_encode(force_bytes(user.pk))
                token = default_token_generator.make_token(user)
                reset_path = f"/auth/reset/{uid}/{token}/"
                reset_url = request.build_absolute_uri(reset_path)
                send_mail(
                    subject="StartupSphere AI — Password Reset Request",
                    message=(
                        f"Hello {user.username},\n\n"
                        f"A password reset was requested for your StartupSphere AI account.\n"
                        f"Use the link below to set a new password:\n{reset_url}\n\n"
                        f"If you did not request this, you can safely ignore this email."
                    ),
                    from_email=getattr(settings, "DEFAULT_FROM_EMAIL", "noreply@startupsphere.local"),
                    recipient_list=[user.email],
                    fail_silently=True,
                )

            messages.info(
                request,
                "If an account exists for that email address, a password reset link has been sent."
            )
            return redirect('accounts:login')
    else:
        form = PasswordForgotForm()

    return render(request, 'accounts/forgot_password.html', {'form': form})
