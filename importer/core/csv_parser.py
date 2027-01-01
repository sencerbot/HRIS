"""Strict CSV parsing with source-line tracking and schema validation."""
import csv
import io
from collections import Counter

from .exceptions import CSVUploadError
from .models import Employee, ParsedCSV, ValidationIssue
from .normalization import normalize_employee

REQUIRED_COLUMNS = (
    "employee_id",
    "employee_name",
    "email",
    "manager_id",
    "manager_email",
    "department",
)


def parse_csv(file_bytes: bytes) -> ParsedCSV:
    """Parse UTF-8 CSV bytes, preserving the starting physical line for each record.

    Extra columns are tolerated and ignored. All six required columns must be
    present, but their order is unrestricted.
    """
    try:
        content = file_bytes.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise CSVUploadError("The file must be encoded as UTF-8 (with or without a BOM).") from exc

    if not content.strip():
        raise CSVUploadError("The uploaded file is empty.")

    stream = io.StringIO(content, newline="")
    reader = csv.reader(stream, strict=True)

    try:
        headers = next(reader)
    except StopIteration as exc:
        raise CSVUploadError("The CSV file does not contain a header row.") from exc
    except csv.Error as exc:
        raise CSVUploadError(f"The CSV header is malformed near line {reader.line_num}.") from exc

    normalized_headers = [header.strip().lower() for header in headers]
    if not normalized_headers or any(not header for header in normalized_headers):
        raise CSVUploadError("The CSV header contains an empty column name.")

    duplicate_headers = sorted(
        header for header, count in Counter(normalized_headers).items() if count > 1
    )
    if duplicate_headers:
        joined = ", ".join(duplicate_headers)
        raise CSVUploadError(f"The CSV contains duplicate column names: {joined}.")

    missing_headers = [column for column in REQUIRED_COLUMNS if column not in normalized_headers]
    if missing_headers:
        joined = ", ".join(missing_headers)
        raise CSVUploadError(f"The CSV is missing required columns: {joined}.")

    column_indexes = {name: index for index, name in enumerate(normalized_headers)}
    employees: list[Employee] = []
    issues: list[ValidationIssue] = []
    total_source_rows = 0
    previous_record_end_line = reader.line_num

    try:
        for row in reader:
            source_row = previous_record_end_line + 1
            previous_record_end_line = reader.line_num

            # csv.reader returns [] for a physically blank line. Ignore it.
            if not row:
                continue

            total_source_rows += 1
            if len(row) != len(normalized_headers):
                issues.append(
                    ValidationIssue(
                        source_row=source_row,
                        field="row",
                        code="column_count_mismatch",
                        message=(
                            f"Expected {len(normalized_headers)} columns but found {len(row)}. "
                            "This row was excluded from processing."
                        ),
                    )
                )
                continue

            values = {name: row[index].strip() for name, index in column_indexes.items()}
            employee = Employee(
                source_row=source_row,
                employee_id=values["employee_id"],
                employee_name=values["employee_name"],
                email=values["email"],
                manager_id=values["manager_id"],
                manager_email=values["manager_email"],
                department=values["department"],
            )
            employees.append(normalize_employee(employee))
    except csv.Error as exc:
        raise CSVUploadError(f"The CSV is malformed near line {reader.line_num}: {exc}.") from exc

    return ParsedCSV(
        employees=tuple(employees),
        issues=tuple(issues),
        total_source_rows=total_source_rows,
    )
