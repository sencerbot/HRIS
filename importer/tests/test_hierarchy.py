import unittest

from importer.core.hierarchy import analyze_hierarchy
from importer.core.manager_resolution import resolve_managers
from importer.core.models import ManagerLink, ManagerLinkStatus
from importer.tests.helpers import employee


class HierarchyTests(unittest.TestCase):
    def test_roots_and_direct_reports_exclude_invalid_manager_edges(self):
        rows = (
            employee(2, "E001", "a@example.com", employee_name="A"),
            employee(3, "E002", "b@example.com", manager_id="E001", employee_name="B"),
            employee(4, "E003", "c@example.com", manager_id="E001", employee_name="C"),
            employee(5, "E004", "d@example.com", manager_id="MISSING", employee_name="D"),
        )
        resolution = resolve_managers(rows)
        hierarchy = analyze_hierarchy(rows, resolution.links)

        self.assertEqual([item.employee_id for item in hierarchy.root_employees], ["E001"])
        self.assertEqual(len(hierarchy.managers), 1)
        self.assertEqual(hierarchy.managers[0].employee_id, "E001")
        self.assertEqual(hierarchy.managers[0].direct_report_count, 2)

    def test_cycle_members_exclude_employee_downstream_of_cycle(self):
        rows = (
            employee(2, "E001", "a@example.com", manager_id="E002"),
            employee(3, "E002", "b@example.com", manager_id="E003"),
            employee(4, "E003", "c@example.com", manager_id="E001"),
            employee(5, "E004", "d@example.com", manager_id="E001"),
        )
        resolution = resolve_managers(rows)
        hierarchy = analyze_hierarchy(rows, resolution.links)
        self.assertEqual({item.employee_id for item in hierarchy.cycle_participants}, {"E001", "E002", "E003"})

    def test_long_chain_is_iterative(self):
        size = 5000
        ids = tuple(f"E{i}" for i in range(size))
        links = tuple(
            ManagerLink(employee_id=ids[i], manager_id=ids[i + 1], status=ManagerLinkStatus.RESOLVED)
            for i in range(size - 1)
        ) + (ManagerLink(employee_id=ids[-1], manager_id=None, status=ManagerLinkStatus.ROOT),)
        employees = tuple(
            employee(i + 2, employee_id, f"{employee_id}@example.com")
            for i, employee_id in enumerate(ids)
        )

        hierarchy = analyze_hierarchy(employees, links)

        self.assertEqual(len(hierarchy.cycle_participants), 0)
        self.assertEqual(len(hierarchy.managers), size - 1)


if __name__ == "__main__":
    unittest.main()
