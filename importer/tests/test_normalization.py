import unittest

from importer.core.normalization import normalize_employee
from importer.tests.helpers import employee


class NormalizationTests(unittest.TestCase):
    def test_trims_values_lowercases_emails_and_preserves_employee_id_case(self):
        normalized = normalize_employee(
            employee(
                2,
                "  E001  ",
                "  ALICE@EXAMPLE.COM ",
                manager_id="  e002 ",
                manager_email="  MANAGER@EXAMPLE.COM ",
                employee_name="  Alice Smith  ",
                department="  Engineering  ",
            )
        )

        self.assertEqual(normalized.employee_id, "E001")
        self.assertEqual(normalized.email, "alice@example.com")
        self.assertEqual(normalized.manager_id, "e002")
        self.assertEqual(normalized.manager_email, "manager@example.com")
        self.assertEqual(normalized.employee_name, "Alice Smith")
        self.assertEqual(normalized.department, "Engineering")


if __name__ == "__main__":
    unittest.main()
