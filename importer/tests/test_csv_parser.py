import unittest

from importer.core.csv_parser import parse_csv
from importer.core.exceptions import CSVUploadError


class CSVParserTests(unittest.TestCase):
    def test_utf8_bom_reordered_headers_and_quoted_comma(self):
        content = (
            "\ufeffdepartment,email,employee_id,manager_email,employee_name,manager_id\n"
            'Engineering,ALICE@example.com,E001,,"Alice, Jr.",\n'
        ).encode("utf-8")

        parsed = parse_csv(content)

        self.assertEqual(parsed.total_source_rows, 1)
        self.assertEqual(parsed.employees[0].employee_id, "E001")
        self.assertEqual(parsed.employees[0].email, "alice@example.com")
        self.assertEqual(parsed.employees[0].employee_name, "Alice, Jr.")
        self.assertEqual(parsed.employees[0].source_row, 2)

    def test_column_count_mismatch_becomes_row_issue(self):
        content = (
            "employee_id,employee_name,email,manager_id,manager_email,department\n"
            "E001,Alice,alice@example.com,,,Engineering\n"
            "E002,Bob,bob@example.com,\n"
        ).encode()

        parsed = parse_csv(content)

        self.assertEqual(parsed.total_source_rows, 2)
        self.assertEqual(len(parsed.employees), 1)
        self.assertEqual(parsed.issues[0].code, "column_count_mismatch")
        self.assertEqual(parsed.issues[0].source_row, 3)

    def test_missing_headers_are_upload_error(self):
        with self.assertRaisesRegex(CSVUploadError, "missing required columns"):
            parse_csv(b"employee_id,email\nE001,a@example.com\n")

    def test_invalid_utf8_is_upload_error(self):
        with self.assertRaisesRegex(CSVUploadError, "UTF-8"):
            parse_csv(b"employee_id,\xff")

    def test_malformed_quoting_is_upload_error(self):
        content = (
            b"employee_id,employee_name,email,manager_id,manager_email,department\n"
            b'E001,"Alice,alice@example.com,,,,\n'
        )
        with self.assertRaisesRegex(CSVUploadError, "malformed"):
            parse_csv(content)


if __name__ == "__main__":
    unittest.main()
