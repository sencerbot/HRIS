"""Assemble a stable, presentation-ready summary from pipeline outputs."""
from collections import Counter

from .models import (
    HierarchyResult,
    IdentityValidationResult,
    IssueCount,
    ManagerResolutionResult,
    ParsedCSV,
    PreviewResult,
)

ISSUE_LABELS = {
    "column_count_mismatch": "Incorrect number of columns",
    "missing_employee_id": "Missing employee ID",
    "missing_email": "Missing email",
    "duplicate_employee_id": "Duplicate employee ID",
    "duplicate_email": "Duplicate email",
    "manager_not_found": "Manager reference not found",
    "manager_reference_conflict": "Conflicting manager references",
    "self_manager": "Self-manager reference",
}


def build_preview_result(
    parsed: ParsedCSV,
    identities: IdentityValidationResult,
    managers: ManagerResolutionResult,
    hierarchy: HierarchyResult,
    processing_time_ms: float,
) -> PreviewResult:
    issues = list(parsed.issues) + list(identities.issues) + list(managers.issues)
    issues.sort(key=lambda issue: (issue.source_row, issue.field, issue.code))

    # A row may have multiple identity issues; rejected rows count unique rows.
    rejected_source_rows = {issue.source_row for issue in parsed.issues}
    rejected_source_rows.update(issue.source_row for issue in identities.issues)

    issue_counts = Counter(issue.code for issue in issues)
    breakdown = tuple(
        IssueCount(code=code, label=ISSUE_LABELS.get(code, code.replace("_", " ").title()), count=count)
        for code, count in sorted(issue_counts.items())
    )

    duration_seconds = processing_time_ms / 1000
    throughput = parsed.total_source_rows / duration_seconds if duration_seconds > 0 else 0.0

    return PreviewResult(
        total_source_rows=parsed.total_source_rows,
        accepted_employees=len(identities.valid_employees),
        rejected_rows=len(rejected_source_rows),
        root_employees=hierarchy.root_employees,
        managers=hierarchy.managers,
        cycle_participants=hierarchy.cycle_participants,
        issues=tuple(issues),
        issue_breakdown=breakdown,
        processing_time_ms=round(processing_time_ms, 2),
        records_per_second=round(throughput, 2),
    )
