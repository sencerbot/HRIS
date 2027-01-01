import unittest

from importer.core.exceptions import CSVUploadError
from importer.core.processor import process_import


class ProcessorTests(unittest.TestCase):
    def test_end_to_end_counts_manager_errors_as_accepted(self):
        content = (
            "employee_id,employee_name,email,manager_id,manager_email,department\n"
            "E001,Avery,avery@example.com,,,People\n"
            "E002,Jordan,jordan@example.com,E001,,Engineering\n"
            "E003,Casey,casey@example.com,E999,,Finance\n"
            "E004,Riley,riley@example.com,E004,,Operations\n"
        ).encode()

        result = process_import(content)

        self.assertEqual(result.total_source_rows, 4)
        self.assertEqual(result.accepted_employees, 4)
        self.assertEqual(result.rejected_rows, 0)
        self.assertEqual(len(result.root_employees), 1)
        self.assertEqual(result.manager_count, 1)
        self.assertEqual({issue.code for issue in result.issues}, {"manager_not_found", "self_manager"})
        self.assertGreaterEqual(result.processing_time_ms, 0)

    def test_identity_invalid_rows_are_rejected_and_not_used_for_managers(self):
        content = (
            "employee_id,employee_name,email,manager_id,manager_email,department\n"
            "E001,Avery,avery@example.com,,,People\n"
            "E001,Jordan,jordan@example.com,,,Engineering\n"
            "E003,Casey,casey@example.com,E001,,Finance\n"
        ).encode()

        result = process_import(content)

        self.assertEqual(result.accepted_employees, 1)
        self.assertEqual(result.rejected_rows, 2)
        self.assertEqual(result.manager_count, 0)
        self.assertEqual(len(result.root_employees), 0)

    def test_malformed_csv_raises_clear_upload_error(self):
        with self.assertRaises(CSVUploadError):
            process_import(b"employee_id,\xff")


if __name__ == "__main__":
    unittest.main()
