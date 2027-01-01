"""Validate employee identity independently of reporting relationships."""
from collections import Counter

from .models import Employee, IdentityValidationResult, ValidationIssue


def validate_identities(employees: tuple[Employee, ...]) -> IdentityValidationResult:
    """Return identity-valid rows and issues; invalidate every duplicate occurrence."""
    id_counts = Counter(employee.employee_id for employee in employees if employee.employee_id)
    email_counts = Counter(employee.email for employee in employees if employee.email)

    valid: list[Employee] = []
    issues: list[ValidationIssue] = []

    for employee in employees:
        employee_issues: list[ValidationIssue] = []

        if not employee.employee_id:
            employee_issues.append(
                ValidationIssue(employee.source_row, "employee_id", "missing_employee_id", "Employee ID is required.")
            )
        elif id_counts[employee.employee_id] > 1:
            employee_issues.append(
                ValidationIssue(
                    employee.source_row,
                    "employee_id",
                    "duplicate_employee_id",
                    "Employee ID appears more than once after normalization.",
                )
            )

        if not employee.email:
            employee_issues.append(
                ValidationIssue(employee.source_row, "email", "missing_email", "Email is required.")
            )
        elif email_counts[employee.email] > 1:
            employee_issues.append(
                ValidationIssue(
                    employee.source_row,
                    "email",
                    "duplicate_email",
                    "Email address appears more than once after normalization.",
                )
            )

        if employee_issues:
            issues.extend(employee_issues)
        else:
            valid.append(employee)

    return IdentityValidationResult(tuple(valid), tuple(issues))
