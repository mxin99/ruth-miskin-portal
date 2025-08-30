from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import get_user_model

from accounts.models import Accounts


class RegistrationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = Accounts
        fields = ("name", "surname", "email", "school", "date_of_birth")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Remove username field
        if "username" in self.fields:
            del self.fields["username"]
        # Ensure email is required
        self.fields["email"].required = True
        # Add CSS classes to fields
        for field_name in ["name", "surname", "email"]:
            self.fields[field_name].widget.attrs.update({"class": "form-control"})
        # Customize school field to show establishment_name
        # Set empty choices to prevent loading all schools in HTML
        self.fields["school"].widget.choices = []
        self.fields["school"].widget.attrs = {"class": "form-control"}
        # Add date input widget for date_of_birth
        self.fields["date_of_birth"].widget = forms.DateInput(
            attrs={"type": "date", "class": "form-control"}
        )
        # Add password input widgets
        self.fields["password1"].widget = forms.PasswordInput(
            attrs={"class": "form-control", "placeholder": "Enter password"}
        )
        self.fields["password2"].widget = forms.PasswordInput(
            attrs={"class": "form-control", "placeholder": "Confirm password"}
        )

    def clean_school(self):
        """
        Validate the selected school.
        """
        school = self.cleaned_data.get("school")
        if school and school.establishment_status != "Open":
            raise forms.ValidationError("Selected school must be open.")
        return school

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data.get("email")
        if commit:
            user.save()
        return user


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Respect the actual USERNAME_FIELD of the user model (could be 'email')
        User = get_user_model()
        username_field_name = getattr(User, "USERNAME_FIELD", "username")

        # If the default 'username' field is present but the model uses a different
        # USERNAME_FIELD, remove the legacy 'username' form field to avoid confusion.
        if "username" in self.fields and username_field_name != "username":
            del self.fields["username"]

        # Ensure the actual username field exists and is required, and set useful widgets
        if username_field_name in self.fields:
            f = self.fields[username_field_name]
            f.required = True
            # sensible defaults for browser autofill and focus
            f.widget.attrs.setdefault("autofocus", True)
            if username_field_name == "email":
                f.widget.attrs.setdefault("autocomplete", "email")
            else:
                f.widget.attrs.setdefault("autocomplete", "username")

        # Ensure password field has correct autocomplete
        if "password" in self.fields:
            self.fields["password"].widget.attrs.setdefault(
                "autocomplete", "current-password"
            )
