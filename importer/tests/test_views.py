from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse


class ImportViewsTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_upload_page_loads(self):
        response = self.client.get(reverse("importer:upload"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "HRIS Import Preview")

    def test_successful_upload_redirects_to_preview_and_error_export(self):
        content = (
            b"employee_id,employee_name,email,manager_id,manager_email,department\n"
            b"E001,Avery,avery@example.com,,,People\n"
        )
        upload = SimpleUploadedFile("employees.csv", content, content_type="text/csv")
        response = self.client.post(reverse("importer:upload"), {"file": upload})

        self.assertEqual(response.status_code, 302)
        preview_response = self.client.get(response["Location"])
        self.assertEqual(preview_response.status_code, 200)
        self.assertContains(preview_response, "Accepted employees")

        preview_id = response["Location"].split("/")[-2]
        export = self.client.get(reverse("importer:download_errors", args=[preview_id]))
        self.assertEqual(export.status_code, 200)
        self.assertIn("text/csv", export["Content-Type"])

    def test_malformed_upload_shows_form_error(self):
        upload = SimpleUploadedFile("employees.csv", b"employee_id,\xff", content_type="text/csv")
        response = self.client.post(reverse("importer:upload"), {"file": upload})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "UTF-8")
