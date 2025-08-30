from django.db import models
from django.contrib.auth.models import AbstractUser
from schools.models import Schools
from django.utils.translation import gettext_lazy as _


# Create your models here.
class Accounts(AbstractUser):
    # table name
    class Meta:
        db_table = "accounts"

    # Name*
    # Surname*
    # Email*
    # School*
    # Date of Birth
    name = models.CharField(_("name"), max_length=100, blank=False, null=False)
    surname = models.CharField(_("surname"), max_length=100, blank=False, null=False)
    email = models.EmailField(_("email address"), unique=True, blank=False, null=False)

    school = models.ForeignKey(
        Schools, on_delete=models.CASCADE, blank=False, null=False
    )
    date_of_birth = models.DateField(null=True, blank=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name", "surname", "school"]
