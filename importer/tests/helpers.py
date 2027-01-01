from importer.core.models import Employee


def employee(
    source_row: int,
    employee_id: str,
    email: str,
    manager_id: str = "",
    manager_email: str = "",
    employee_name: str = "",
    department: str = "",
) -> Employee:
    return Employee(
        source_row=source_row,
        employee_id=employee_id,
        employee_name=employee_name,
        email=email,
        manager_id=manager_id,
        manager_email=manager_email,
        department=department,
    )
