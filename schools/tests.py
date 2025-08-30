from django.test import TestCase
from django.urls import reverse
from django.core.management import call_command
from io import StringIO
from schools.models import Schools
import tempfile
import os


class SchoolsTestCase(TestCase):
    def setUp(self):
        # Create test schools
        self.school1 = Schools.objects.create(
            urn="123456",
            establishment_name="Test School 1",
            establishment_status="Open",
            town="Test Town 1",
            postcode="TE1 1ST",
        )
        self.school2 = Schools.objects.create(
            urn="654321",
            establishment_name="Test School 2",
            establishment_status="Closed",
            town="Test Town 2",
            postcode="TE2 2ND",
        )

    def test_school_model_str(self):
        """Test the string representation of School model"""
        expected = "Test School 1 - Open - 123456"
        self.assertEqual(str(self.school1), expected)

    def test_school_model_fields(self):
        """Test School model field values"""
        self.assertEqual(self.school1.urn, "123456")
        self.assertEqual(self.school1.establishment_name, "Test School 1")
        self.assertEqual(self.school1.establishment_status, "Open")
        self.assertEqual(self.school1.town, "Test Town 1")
        self.assertEqual(self.school1.postcode, "TE1 1ST")

    def test_list_view(self):
        """Test the schools list view"""
        response = self.client.get(reverse("schools:list"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content.decode(), "List of schools")

    def test_import_schools_csv(self):
        """Test importing schools from CSV file"""
        # Create a temporary CSV file
        csv_content = """URN,EstablishmentName,EstablishmentStatus (name),OpenDate,CloseDate,Town,Postcode,SchoolWebsite,TelephoneNum
789012,New School,Open,01/09/2020,,New Town,NT1 1NT,http://newschool.com,1234567890
123456,Existing School,Open,01/09/2019,,Old Town,OT1 1OT,,1234567891
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            f.write(csv_content)
            temp_file_path = f.name

        try:
            # Count schools before import
            initial_count = Schools.objects.count()

            # Run the import command
            out = StringIO()
            call_command("import_schools", temp_file_path, stdout=out)

            # Check output
            output = out.getvalue()
            self.assertIn("Successfully imported", output)

            # Check that new school was created (existing one should be skipped)
            final_count = Schools.objects.count()
            self.assertEqual(final_count, initial_count + 1)

            # Check the new school exists
            new_school = Schools.objects.get(urn="789012")
            self.assertEqual(new_school.establishment_name, "New School")
            self.assertEqual(new_school.establishment_status, "Open")
            self.assertEqual(new_school.town, "New Town")
            self.assertEqual(new_school.postcode, "NT1 1NT")
            self.assertEqual(new_school.school_website, "http://newschool.com")
            self.assertEqual(new_school.telephone_num, "1234567890")

        finally:
            # Clean up temporary file
            os.unlink(temp_file_path)

    def test_import_schools_file_not_found(self):
        """Test import command with non-existent file"""
        out = StringIO()
        call_command("import_schools", "/non/existent/file.csv", stdout=out)
        output = out.getvalue()
        self.assertIn("File not found", output)

    def test_import_schools_invalid_csv_encoding(self):
        """Test import command with invalid CSV encoding"""
        # Create a file with truly invalid content
        with tempfile.NamedTemporaryFile(mode="wb", suffix=".csv", delete=False) as f:
            f.write(b"\x00\x01\x02\x03\x04\x05")  # Binary data that won't decode
            temp_file_path = f.name

        try:
            out = StringIO()
            call_command("import_schools", temp_file_path, stdout=out)
            output = out.getvalue()
            # Should either fail to read or import 0 schools
            self.assertTrue(
                "Could not read CSV file" in output
                or "Successfully imported 0 new schools" in output
            )
        finally:
            os.unlink(temp_file_path)

    def test_import_schools_duplicate_urn_handling(self):
        """Test that duplicate URNs are handled correctly"""
        # Create CSV with existing URN
        csv_content = f"""URN,EstablishmentName,EstablishmentStatus (name),OpenDate,CloseDate,Town,Postcode,SchoolWebsite,TelephoneNum
{self.school1.urn},Updated School Name,Open,01/09/2020,,Updated Town,UP1 1PD,http://updated.com,1234567890
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            f.write(csv_content)
            temp_file_path = f.name

        try:
            # Count schools before import
            initial_count = Schools.objects.count()

            # Run the import command
            out = StringIO()
            call_command("import_schools", temp_file_path, stdout=out)

            # Check output
            output = out.getvalue()
            print(f"Command output: {output}")  # Debug output

            # Check that no new schools were created
            final_count = Schools.objects.count()
            self.assertEqual(final_count, initial_count)

            # Check that existing school was not modified
            existing_school = Schools.objects.get(urn=self.school1.urn)
            self.assertEqual(
                existing_school.establishment_name, "Test School 1"
            )  # Should remain unchanged

        finally:
            os.unlink(temp_file_path)
