"""Resolve manager references against identity-valid employee indexes."""
from .models import (
    Employee,
    ManagerLink,
    ManagerLinkStatus,
    ManagerResolutionResult,
    ValidationIssue,
)


def resolve_managers(employees: tuple[Employee, ...]) -> ManagerResolutionResult:
    """Resolve each manager by ID and/or email using O(1)-average dictionary lookups."""
    employees_by_id = {employee.employee_id: employee for employee in employees}
    employees_by_email = {employee.email: employee for employee in employees}

    links: list[ManagerLink] = []
    issues: list[ValidationIssue] = []

    for employee in employees:
        has_manager_id = bool(employee.manager_id)
        has_manager_email = bool(employee.manager_email)

        if not has_manager_id and not has_manager_email:
            links.append(ManagerLink(employee.employee_id, None, ManagerLinkStatus.ROOT))
            continue

        manager_by_id = employees_by_id.get(employee.manager_id) if has_manager_id else None
        manager_by_email = employees_by_email.get(employee.manager_email) if has_manager_email else None

        if has_manager_id and manager_by_id is None:
            issues.append(
                ValidationIssue(
                    employee.source_row,
                    "manager_id",
                    "manager_not_found",
                    f"No identity-valid employee matches manager ID '{employee.manager_id}'.",
                )
            )

        if has_manager_email and manager_by_email is None:
            issues.append(
                ValidationIssue(
                    employee.source_row,
                    "manager_email",
                    "manager_not_found",
                    f"No identity-valid employee matches manager email '{employee.manager_email}'.",
                )
            )

        # If both fields were provided, both must resolve and identify the same employee.
        if has_manager_id and has_manager_email:
            if manager_by_id is None or manager_by_email is None:
                links.append(ManagerLink(employee.employee_id, None, ManagerLinkStatus.INVALID))
                continue
            if manager_by_id.employee_id != manager_by_email.employee_id:
                issues.append(
                    ValidationIssue(
                        employee.source_row,
                        "manager_id,manager_email",
                        "manager_reference_conflict",
                        "Manager ID and manager email refer to different employees.",
                    )
                )
                links.append(ManagerLink(employee.employee_id, None, ManagerLinkStatus.INVALID))
                continue
            resolved_manager = manager_by_id
        else:
            resolved_manager = manager_by_id if has_manager_id else manager_by_email

        if resolved_manager is None:
            links.append(ManagerLink(employee.employee_id, None, ManagerLinkStatus.INVALID))
            continue

        if resolved_manager.employee_id == employee.employee_id:
            issues.append(
                ValidationIssue(
                    employee.source_row,
                    "manager_id,manager_email" if has_manager_id and has_manager_email else (
                        "manager_id" if has_manager_id else "manager_email"
                    ),
                    "self_manager",
                    "An employee cannot be their own manager.",
                )
            )
            links.append(ManagerLink(employee.employee_id, None, ManagerLinkStatus.INVALID))
            continue

        links.append(
            ManagerLink(employee.employee_id, resolved_manager.employee_id, ManagerLinkStatus.RESOLVED)
        )

    return ManagerResolutionResult(tuple(links), tuple(issues))
