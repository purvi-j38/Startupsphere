from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from .models import UserProfile

class UserRegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control form-glass-input', 'placeholder': 'Password'}))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control form-glass-input', 'placeholder': 'Confirm Password'}))
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control form-glass-input', 'placeholder': 'Email Address'}))

    class Meta:
        model = User
        fields = ['username', 'email', 'password']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control form-glass-input', 'placeholder': 'Username'}),
        }

    def clean_username(self):
        username = (self.cleaned_data.get('username') or '').strip()
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("This username is already taken.")
        return username

    def clean_email(self):
        email = (self.cleaned_data.get('email') or '').strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("This email is already registered.")
        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Passwords do not match.")

        if password:
            temp_user = User(
                username=cleaned_data.get("username") or "",
                email=cleaned_data.get("email") or "",
            )
            try:
                validate_password(password, user=temp_user)
            except DjangoValidationError as exc:
                self.add_error('password', exc)
        return cleaned_data


class UserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control form-glass-input'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control form-glass-input'}),
            'email': forms.EmailInput(attrs={'class': 'form-control form-glass-input', 'readonly': 'readonly'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Server-side enforcement so DevTools cannot alter the email field
        self.fields['email'].disabled = True


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['bio', 'industry_experience']
        widgets = {
            'bio': forms.Textarea(attrs={'class': 'form-control form-glass-input', 'rows': 3, 'placeholder': 'Tell us about your background...'}),
            'industry_experience': forms.TextInput(attrs={'class': 'form-control form-glass-input', 'placeholder': 'e.g., e-Commerce, FinTech, 5 years'}),
        }


class PasswordForgotForm(forms.Form):
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control form-glass-input', 'placeholder': 'Email address'}))

    def clean_email(self):
        return (self.cleaned_data.get('email') or '').strip().lower()
