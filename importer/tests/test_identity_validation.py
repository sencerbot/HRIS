import unittest

from importer.core.identity_validation import validate_identities
from importer.core.normalization import normalize_employee
from importer.tests.helpers import employee


class IdentityValidationTests(unittest.TestCase):
    def test_every_occurrence_of_duplicate_id_and_email_is_invalid(self):
        rows = tuple(
            normalize_employee(row)
            for row in (
                employee(2, "E001", "alice@example.com"),
                employee(3, "E001", "bob@example.com"),
                employee(4, "E002", "ALICE@example.com"),
                employee(5, "E003", "carol@example.com"),
            )
        )

        result = validate_identities(rows)

        self.assertEqual([item.employee_id for item in result.valid_employees], ["E003"])
        self.assertEqual(
            {(issue.source_row, issue.code) for issue in result.issues},
            {
                (2, "duplicate_employee_id"),
                (3, "duplicate_employee_id"),
                (2, "duplicate_email"),
                (4, "duplicate_email"),
            },
        )

    def test_missing_identity_fields_are_reported(self):
        result = validate_identities((employee(2, "", ""),))
        self.assertEqual(len(result.valid_employees), 0)
        self.assertEqual({issue.code for issue in result.issues}, {"missing_employee_id", "missing_email"})


if __name__ == "__main__":
    unittest.main()
