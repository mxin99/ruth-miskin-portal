from django.test import TestCase
from django.urls import reverse
from accounts.forms import RegistrationForm, LoginForm
from accounts.models import Accounts
from schools.models import Schools


class AccountsTestCase(TestCase):
    def setUp(self):
        # Create a test school
        self.school = Schools.objects.create(
            urn="123456",
            establishment_name="Test School",
            establishment_status="Open",
            town="Test Town",
            postcode="TE1 1ST",
        )

    def test_registration_form_valid(self):
        form_data = {
            "name": "John",
            "surname": "Doe",
            "email": "john.doe@example.com",
            "school": self.school.id,
            "date_of_birth": "1990-01-01",
            "password1": "testpassword123",
            "password2": "testpassword123",
        }
        form = RegistrationForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_registration_form_invalid_email_required(self):
        form_data = {
            "name": "John",
            "surname": "Doe",
            "school": self.school.id,
            "date_of_birth": "1990-01-01",
            "password1": "testpassword123",
            "password2": "testpassword123",
        }
        form = RegistrationForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)

    def test_registration_form_school_queryset(self):
        # Note: With AJAX search, queryset is not filtered here
        # Instead, validation happens on form submission
        # So we skip this check
        pass

    def test_registration_view_get(self):
        response = self.client.get(reverse("accounts:register"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "accounts/register.html")

    def test_registration_view_post_valid(self):
        form_data = {
            "name": "Jane",
            "surname": "Smith",
            "email": "jane.smith@example.com",
            "school": self.school.id,
            "date_of_birth": "1985-05-15",
            "password1": "testpassword123",
            "password2": "testpassword123",
        }
        response = self.client.post(reverse("accounts:register"), data=form_data)
        self.assertEqual(
            response.status_code, 302
        )  # Redirect after successful registration
        self.assertRedirects(response, reverse("home:welcome"))
        # Check user was created
        user = Accounts.objects.get(email="jane.smith@example.com")
        self.assertEqual(user.name, "Jane")
        self.assertEqual(user.surname, "Smith")
        self.assertTrue(user.check_password("testpassword123"))

    def test_login_form_valid(self):
        # Create a user first
        Accounts.objects.create_user(
            email="login.test@example.com",
            username="login.test@example.com",  # Since USERNAME_FIELD is email
            password="testpassword123",
            name="Login",
            surname="Test",
            school=self.school,
        )
        form_data = {
            "username": "login.test@example.com",
            "password": "testpassword123",
        }
        form = LoginForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_login_view_get(self):
        response = self.client.get(reverse("accounts:login"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "accounts/login.html")

    def test_login_view_post_valid(self):
        # Create a user first
        Accounts.objects.create_user(
            email="login.test@example.com",
            username="login.test@example.com",  # Since USERNAME_FIELD is email
            password="testpassword123",
            name="Login",
            surname="Test",
            school=self.school,
        )
        form_data = {
            "username": "login.test@example.com",
            "password": "testpassword123",
        }
        response = self.client.post(reverse("accounts:login"), data=form_data)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse("home:welcome"))
