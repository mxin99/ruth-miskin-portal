from django.urls import path
from django.contrib.auth.views import LoginView, LogoutView

from . import views

app_name = "accounts"

urlpatterns = [
    path("register/", views.RegistrationView.as_view(), name="register"),
    path(
        "login/",
        LoginView.as_view(
            template_name="accounts/login.html", next_page="home:welcome"
        ),
        name="login",
    ),
    path("logout/", LogoutView.as_view(next_page="home:index"), name="logout"),
    path("school-search/", views.school_search, name="school_search"),
]
