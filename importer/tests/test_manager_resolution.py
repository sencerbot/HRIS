import unittest

from importer.core.manager_resolution import resolve_managers
from importer.core.models import ManagerLinkStatus
from importer.tests.helpers import employee


class ManagerResolutionTests(unittest.TestCase):
    def setUp(self):
        self.employees = (
            employee(2, "E001", "avery@example.com"),
            employee(3, "E002", "jordan@example.com", manager_id="E001"),
            employee(4, "E003", "casey@example.com", manager_email="avery@example.com"),
            employee(5, "E004", "riley@example.com", manager_id="E001", manager_email="avery@example.com"),
            employee(6, "E005", "sam@example.com", manager_id="E999"),
            employee(7, "E006", "taylor@example.com", manager_id="E001", manager_email="casey@example.com"),
            employee(8, "E007", "morgan@example.com", manager_id="E007"),
        )

    def test_manager_resolution_modes_and_error_states(self):
        result = resolve_managers(self.employees)
        links = {link.employee_id: link for link in result.links}

        self.assertEqual(links["E001"].status, ManagerLinkStatus.ROOT)
        self.assertEqual(links["E002"].manager_id, "E001")
        self.assertEqual(links["E003"].manager_id, "E001")
        self.assertEqual(links["E004"].manager_id, "E001")
        self.assertEqual(links["E005"].status, ManagerLinkStatus.INVALID)
        self.assertEqual(links["E006"].status, ManagerLinkStatus.INVALID)
        self.assertEqual(links["E007"].status, ManagerLinkStatus.INVALID)
        self.assertEqual(
            {issue.code for issue in result.issues},
            {"manager_not_found", "manager_reference_conflict", "self_manager"},
        )

    def test_both_manager_fields_must_resolve(self):
        rows = (
            employee(2, "E001", "avery@example.com"),
            employee(3, "E002", "jordan@example.com", manager_id="E001", manager_email="missing@example.com"),
        )
        result = resolve_managers(rows)
        link = {link.employee_id: link for link in result.links}["E002"]
        self.assertEqual(link.status, ManagerLinkStatus.INVALID)
        self.assertEqual({issue.code for issue in result.issues}, {"manager_not_found"})


if __name__ == "__main__":
    unittest.main()
