from django.urls import path

from . import views

app_name = "schools"

urlpatterns = [
    path("list/", views.list_view, name="list"),
]
