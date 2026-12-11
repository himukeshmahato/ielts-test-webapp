"""Forms for registration and profile settings.

Django's built-in UserCreationForm already runs the password
validators from settings.py, so we only add an email field on top.
"""

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

User = get_user_model()


class RegisterForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        help_text="Used only for your account. No spam, promise.",
    )

    class Meta:
        model = User
        fields = ("username", "email")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "An account with this email already exists. Try logging in."
            )
        return email


class ProfileForm(forms.Form):
    """Everything editable on the settings page, in one form."""

    first_name = forms.CharField(
        label="Display name", max_length=150, required=False,
        help_text="Shown on your dashboard. Leave blank to use your username.",
    )
    target_band = forms.FloatField(
        label="Target band", min_value=0, max_value=9,
        widget=forms.NumberInput(attrs={"step": "0.5"}),
    )
    exam_date = forms.DateField(
        label="Exam date", required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
        help_text="Optional. The dashboard will count down the days.",
    )
    weekly_goal = forms.IntegerField(
        label="Weekly goal (attempts)", min_value=1, max_value=50,
    )

    def clean_target_band(self):
        # Bands only exist in half steps, so round 6.7 to 6.5.
        return round(self.cleaned_data["target_band"] * 2) / 2
