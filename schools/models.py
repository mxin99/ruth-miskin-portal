from django.db import models


# Create your models here.
class Schools(models.Model):
    # table name
    class Meta:
        db_table = "schools"

    # URN	EstablishmentName	EstablishmentStatus (name)	OpenDate	CloseDate	Town	Postcode	SchoolWebsite	TelephoneNum
    urn = models.CharField(max_length=255, unique=True)
    establishment_name = models.CharField(max_length=255, db_index=True)
    establishment_status = models.CharField(max_length=255, db_index=True)
    open_date = models.DateField(null=True, blank=True)
    close_date = models.DateField(null=True, blank=True)
    town = models.CharField(max_length=255)
    postcode = models.CharField(max_length=255)
    school_website = models.URLField(max_length=255, null=True, blank=True)
    telephone_num = models.CharField(max_length=255, null=True, blank=True)

    def __str__(self):
        return (
            self.establishment_name
            + " - "
            + self.establishment_status
            + " - "
            + self.urn
        )
