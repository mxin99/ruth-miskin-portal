from django.test import TestCase
from django.urls import reverse
from accounts.models import Accounts
from schools.models import Schools


class HomeTestCase(TestCase):
    def setUp(self):
        # Create a test school
        self.school = Schools.objects.create(
            urn="123456",
            establishment_name="Test School",
            establishment_status="Open",
            town="Test Town",
            postcode="TE1 1ST",
        )
        # Create a test user
        self.user = Accounts.objects.create_user(
            email="test@example.com",
            username="test@example.com",  # Since USERNAME_FIELD is email
            password="testpassword123",
            name="Test",
            surname="User",
            school=self.school,
        )

    def test_welcome_view_requires_login(self):
        # Test that welcome view redirects to login if not authenticated
        response = self.client.get(reverse("home:welcome"))
        self.assertEqual(response.status_code, 302)  # Redirect to login
        self.assertIn("/accounts/login/", response["Location"])

    def test_welcome_view_authenticated(self):
        # Test that authenticated user can access welcome page
        self.client.login(email="test@example.com", password="testpassword123")
        response = self.client.get(reverse("home:welcome"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "home/welcome_page.html")
        # Check that user is passed to template context
        self.assertEqual(response.context["account"], self.user)
