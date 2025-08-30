import pandas as pd
from django.core.management.base import BaseCommand
from django.db import transaction
from schools.models import Schools


class Command(BaseCommand):
    help = "Import schools from a CSV file"

    def add_arguments(self, parser):
        parser.add_argument("file_path", type=str, help="The path to the CSV file")

    def handle(self, *args, **kwargs):
        file_path = kwargs["file_path"]

        # Only accept CSV files
        if not file_path.endswith(".csv"):
            self.stdout.write(
                self.style.ERROR(
                    "Only CSV files are supported. Please provide a .csv file."
                )
            )
            return

        try:
            # Try different encodings for CSV files
            encodings = ["utf-8", "latin1", "cp1252", "iso-8859-1"]
            df = None
            for encoding in encodings:
                try:
                    df = pd.read_csv(file_path, encoding=encoding, low_memory=False)
                    self.stdout.write(
                        self.style.SUCCESS(
                            f"Successfully read CSV with encoding: {encoding}"
                        )
                    )
                    break
                except UnicodeDecodeError:
                    continue
            if df is None:
                self.stdout.write(
                    self.style.ERROR(
                        "Could not read CSV file with any supported encoding"
                    )
                )
                return
        except FileNotFoundError:
            self.stdout.write(self.style.ERROR(f"File not found at: {file_path}"))
            return
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error reading file: {e}"))
            return

        # Prepare data
        schools_to_create = []
        for _, row in df.iterrows():
            urn = row["URN"]
            if pd.isna(urn):
                continue  # Skip rows without URN

            # Parse dates
            open_date = None
            if not pd.isna(row["OpenDate"]):
                try:
                    parsed_date = pd.to_datetime(
                        row["OpenDate"], format="%d/%m/%Y", errors="coerce"
                    )
                    if not pd.isna(parsed_date):
                        open_date = parsed_date.date()
                except Exception:
                    pass

            close_date = None
            if not pd.isna(row["CloseDate"]):
                try:
                    parsed_date = pd.to_datetime(
                        row["CloseDate"], format="%d/%m/%Y", errors="coerce"
                    )
                    if not pd.isna(parsed_date):
                        close_date = parsed_date.date()
                except Exception:
                    pass

            school = Schools(
                urn=urn,
                establishment_name=row["EstablishmentName"],
                establishment_status=row["EstablishmentStatus (name)"],
                open_date=open_date,
                close_date=close_date,
                town=row["Town"],
                postcode=row["Postcode"],
                school_website=row["SchoolWebsite"]
                if not pd.isna(row["SchoolWebsite"])
                else None,
                telephone_num=row["TelephoneNum"]
                if not pd.isna(row["TelephoneNum"])
                else None,
            )
            schools_to_create.append(school)

        # Get existing URNs
        existing_urns = set(Schools.objects.values_list("urn", flat=True))
        new_schools = [
            school for school in schools_to_create if school.urn not in existing_urns
        ]

        # Bulk create in transaction
        with transaction.atomic():
            created_schools = Schools.objects.bulk_create(
                new_schools, ignore_conflicts=True
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully imported {len(created_schools)} new schools."
            )
        )
        if len(schools_to_create) - len(new_schools) > 0:
            self.stdout.write(
                self.style.WARNING(
                    f"Skipped {len(schools_to_create) - len(new_schools)} existing schools."
                )
            )
