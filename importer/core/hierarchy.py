"""Build hierarchy summaries from successfully resolved manager links."""
from collections import Counter

from .cycle_detector import find_cycle_members
from .models import (
    Employee,
    HierarchyResult,
    ManagerLink,
    ManagerLinkStatus,
    ManagerSummary,
)


def analyze_hierarchy(
    employees: tuple[Employee, ...], links: tuple[ManagerLink, ...]
) -> HierarchyResult:
    employee_by_id = {employee.employee_id: employee for employee in employees}
    status_by_id = {link.employee_id: link.status for link in links}
    manager_by_employee_id = {
        link.employee_id: link.manager_id
        for link in links
        if link.status is ManagerLinkStatus.RESOLVED and link.manager_id is not None
    }

    direct_report_counts = Counter(manager_by_employee_id.values())
    managers = [
        ManagerSummary(
            employee_id=employee.employee_id,
            employee_name=employee.employee_name,
            email=employee.email,
            department=employee.department,
            direct_report_count=direct_report_counts[employee.employee_id],
        )
        for employee in employees
        if direct_report_counts[employee.employee_id] > 0
    ]
    managers.sort(key=lambda manager: (manager.employee_name.casefold(), manager.employee_id))

    roots = [
        employee
        for employee in employees
        if status_by_id.get(employee.employee_id) is ManagerLinkStatus.ROOT
    ]
    roots.sort(key=lambda employee: (employee.employee_name.casefold(), employee.employee_id))

    cycle_ids = find_cycle_members(tuple(employee_by_id), manager_by_employee_id)
    cycle_participants = [employee_by_id[employee_id] for employee_id in cycle_ids]
    cycle_participants.sort(key=lambda employee: employee.employee_id)

    return HierarchyResult(tuple(roots), tuple(managers), tuple(cycle_participants))
