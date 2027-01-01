"""Canonicalize input values before validation or lookup."""
from dataclasses import replace

from .models import Employee


def normalize_employee(employee: Employee) -> Employee:
    """Trim all fields and lowercase email identifiers only."""
    return replace(
        employee,
        employee_id=employee.employee_id.strip(),
        employee_name=employee.employee_name.strip(),
        email=employee.email.strip().lower(),
        manager_id=employee.manager_id.strip(),
        manager_email=employee.manager_email.strip().lower(),
        department=employee.department.strip(),
    )
