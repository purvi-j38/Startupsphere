from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.forms import AuthenticationForm
from .forms import UserRegistrationForm, UserForm, UserProfileForm, PasswordForgotForm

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
            user.set_password(form.cleaned_data['password'])
            user.save()
            
            # Auth log in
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
    Logs in existing users.
    """
    if request.user.is_authenticated:
        return redirect('dashboard:index')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                auth_login(request, user)
                messages.success(request, f"Welcome back, {username}!")
                return redirect('dashboard:index')
            else:
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()

    return render(request, 'accounts/login.html', {'form': form})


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
    user_profile = request.user.profile
    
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


def forgot_password_view(request):
    """
    Simulates recovery password links and notifies of reset credentials.
    """
    if request.method == 'POST':
        form = PasswordForgotForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            # Find the user
            user = User.objects.get(email=email)
            
            # Simulate password reset bypass for sandbox college demonstration
            temp_pass = "SphereAI@2026"
            user.set_password(temp_pass)
            user.save()
            
            # Display simulated delivery block
            messages.info(
                request, 
                f"[SIMULATION] An email simulation was sent to {email}. "
                f"Your password has been temporarily reset to: '{temp_pass}'. "
                f"Please login with this code and change it in your profile."
            )
            return redirect('accounts:login')
    else:
        form = PasswordForgotForm()
        
    return render(request, 'accounts/forgot_password.html', {'form': form})
