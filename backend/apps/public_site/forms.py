import re

from django import forms
from django.contrib.auth import authenticate, get_user_model
from django.core.exceptions import ValidationError
from django.utils import timezone

from .models import ContactMessage, Feedback, UserProfile

NAME_REGEX = re.compile(r"^[A-Za-z]+(?: [A-Za-z]+)*$")
GMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@gmail\.com$", re.IGNORECASE)
PHONE_REGEX = re.compile(r"^\d{10}$")


def validate_alpha_name(value: str) -> str:
    """Allow letters and single spaces only; reject digits and special characters."""
    cleaned = " ".join((value or "").strip().split())
    if not cleaned:
        raise ValidationError("Name is required.")
    if not NAME_REGEX.match(cleaned):
        raise ValidationError(
            "Name may contain letters and spaces only (no digits or special characters)."
        )
    return cleaned


def validate_gmail_address(value: str) -> str:
    """Require a valid @gmail.com email address."""
    cleaned = (value or "").strip().lower()
    if not cleaned:
        raise ValidationError("Email address is required.")
    if not GMAIL_REGEX.match(cleaned):
        raise ValidationError("Email address must end with @gmail.com.")
    return cleaned


def validate_ten_digit_phone(value: str) -> str:
    """Require an exact 10-digit numeric phone number."""
    cleaned = (value or "").strip()
    if not cleaned:
        raise ValidationError("Phone number is required.")
    if not PHONE_REGEX.match(cleaned):
        raise ValidationError("Phone number must be exactly 10 digits.")
    return cleaned


def validate_non_past_date(value):
    """Reject any date earlier than today's local date."""
    if value is None:
        raise ValidationError("Preferred date is required.")
    if value < timezone.localdate():
        raise ValidationError("Preferred date cannot be in the past.")
    return value


class LoginForm(forms.Form):
    """Email (@gmail.com) and password login form."""

    email = forms.EmailField(
        label="Email Address",
        widget=forms.EmailInput(
            attrs={
                "placeholder": "name@gmail.com",
                "autocomplete": "email",
                "data-validate": "gmail",
            }
        ),
    )
    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(
            attrs={
                "placeholder": "Password",
                "autocomplete": "current-password",
                "data-password-toggle": "true",
            }
        ),
    )

    def __init__(self, *args, request=None, **kwargs):
        self.request = request
        self.user_cache = None
        super().__init__(*args, **kwargs)

    def clean_email(self) -> str:
        return validate_gmail_address(self.cleaned_data.get("email", ""))

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get("email")
        password = cleaned_data.get("password")

        if email and password:
            User = get_user_model()
            matched_user = User.objects.filter(email__iexact=email).first()
            if matched_user:
                self.user_cache = authenticate(
                    self.request,
                    username=matched_user.username,
                    password=password,
                )
            if self.user_cache is None:
                raise ValidationError("Invalid Gmail address or password.")
        return cleaned_data

    def get_user(self):
        return self.user_cache


class RegisterForm(forms.Form):
    """New user registration form with strict field validators."""

    name = forms.CharField(
        label="Full Name",
        max_length=120,
        widget=forms.TextInput(
            attrs={
                "placeholder": "Full Name",
                "autocomplete": "name",
                "data-validate": "name",
            }
        ),
    )
    email = forms.EmailField(
        label="Email Address",
        widget=forms.EmailInput(
            attrs={
                "placeholder": "name@gmail.com",
                "autocomplete": "email",
                "data-validate": "gmail",
            }
        ),
    )
    phone_number = forms.CharField(
        label="Phone Number",
        max_length=10,
        error_messages={"max_length": "Phone number must be exactly 10 digits."},
        widget=forms.TextInput(
            attrs={
                "placeholder": "10-digit phone number",
                "inputmode": "numeric",
                "maxlength": "10",
                "data-validate": "phone",
            }
        ),
    )
    password = forms.CharField(
        label="Password",
        min_length=8,
        widget=forms.PasswordInput(
            attrs={
                "placeholder": "Password (min 8 characters)",
                "autocomplete": "new-password",
                "data-password-toggle": "true",
            }
        ),
    )
    confirm_password = forms.CharField(
        label="Confirm Password",
        widget=forms.PasswordInput(
            attrs={
                "placeholder": "Confirm password",
                "autocomplete": "new-password",
                "data-password-toggle": "true",
            }
        ),
    )

    def clean_name(self) -> str:
        return validate_alpha_name(self.cleaned_data.get("name", ""))

    def clean_email(self) -> str:
        email = validate_gmail_address(self.cleaned_data.get("email", ""))
        User = get_user_model()
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError("An account with this Gmail address already exists.")
        return email

    def clean_phone_number(self) -> str:
        return validate_ten_digit_phone(self.cleaned_data.get("phone_number", ""))

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")
        if password and confirm_password and password != confirm_password:
            self.add_error("confirm_password", "Passwords do not match.")
        return cleaned_data

    def save(self):
        User = get_user_model()
        email = self.cleaned_data["email"]
        full_name = self.cleaned_data["name"]
        name_parts = full_name.split(" ", 1)
        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ""

        base_username = re.sub(r"[^a-z0-9]", "", email.split("@")[0].lower()) or "student"
        username = base_username
        suffix = 1
        while User.objects.filter(username=username).exists():
            username = f"{base_username}{suffix}"
            suffix += 1

        user = User.objects.create_user(
            username=username,
            email=email,
            password=self.cleaned_data["password"],
            first_name=first_name,
            last_name=last_name,
        )
        UserProfile.objects.create(
            user=user,
            phone_number=self.cleaned_data["phone_number"],
        )
        return user


class ContactForm(forms.ModelForm):
    """Contact Us form enforcing name, @gmail.com, 10-digit phone, and non-past date."""

    class Meta:
        model = ContactMessage
        fields = ["name", "email", "phone_number", "preferred_date", "message"]
        error_messages = {
            "phone_number": {
                "max_length": "Phone number must be exactly 10 digits.",
            }
        }
        widgets = {
            "name": forms.TextInput(
                attrs={"placeholder": "Full Name", "data-validate": "name"}
            ),
            "email": forms.EmailInput(
                attrs={"placeholder": "name@gmail.com", "data-validate": "gmail"}
            ),
            "phone_number": forms.TextInput(
                attrs={
                    "placeholder": "10-digit phone number",
                    "inputmode": "numeric",
                    "maxlength": "10",
                    "data-validate": "phone",
                }
            ),
            "preferred_date": forms.DateInput(
                attrs={"type": "date", "data-validate": "future-date"}
            ),
            "message": forms.Textarea(
                attrs={"placeholder": "How can we help you?", "rows": 3}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["preferred_date"].widget.attrs["min"] = (
            timezone.localdate().isoformat()
        )

    def clean_name(self) -> str:
        return validate_alpha_name(self.cleaned_data.get("name", ""))

    def clean_email(self) -> str:
        return validate_gmail_address(self.cleaned_data.get("email", ""))

    def clean_phone_number(self) -> str:
        return validate_ten_digit_phone(self.cleaned_data.get("phone_number", ""))

    def clean_preferred_date(self):
        return validate_non_past_date(self.cleaned_data.get("preferred_date"))


class FeedbackForm(forms.ModelForm):
    """Homepage feedback form with strict field validators."""

    class Meta:
        model = Feedback
        fields = ["name", "email", "phone_number", "rating", "message"]
        error_messages = {
            "phone_number": {
                "max_length": "Phone number must be exactly 10 digits.",
            }
        }
        widgets = {
            "name": forms.TextInput(
                attrs={"placeholder": "Full Name", "data-validate": "name"}
            ),
            "email": forms.EmailInput(
                attrs={"placeholder": "name@gmail.com", "data-validate": "gmail"}
            ),
            "phone_number": forms.TextInput(
                attrs={
                    "placeholder": "10-digit phone number",
                    "inputmode": "numeric",
                    "maxlength": "10",
                    "data-validate": "phone",
                }
            ),
            "rating": forms.Select(),
            "message": forms.Textarea(
                attrs={"placeholder": "Share your feedback on CompSciTrail", "rows": 3}
            ),
        }

    def clean_name(self) -> str:
        return validate_alpha_name(self.cleaned_data.get("name", ""))

    def clean_email(self) -> str:
        return validate_gmail_address(self.cleaned_data.get("email", ""))

    def clean_phone_number(self) -> str:
        return validate_ten_digit_phone(self.cleaned_data.get("phone_number", ""))
