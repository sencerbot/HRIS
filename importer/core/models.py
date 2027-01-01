"""Framework-independent data contracts for one HRIS import preview."""
from dataclasses import dataclass
from enum import Enum


class ManagerLinkStatus(str, Enum):
    ROOT = "root"
    RESOLVED = "resolved"
    INVALID = "invalid"


@dataclass(frozen=True, slots=True)
class Employee:
    source_row: int
    employee_id: str
    employee_name: str
    email: str
    manager_id: str
    manager_email: str
    department: str


@dataclass(frozen=True, slots=True)
class ValidationIssue:
    source_row: int
    field: str
    code: str
    message: str


@dataclass(frozen=True, slots=True)
class ParsedCSV:
    employees: tuple[Employee, ...]
    issues: tuple[ValidationIssue, ...]
    total_source_rows: int


@dataclass(frozen=True, slots=True)
class IdentityValidationResult:
    valid_employees: tuple[Employee, ...]
    issues: tuple[ValidationIssue, ...]


@dataclass(frozen=True, slots=True)
class ManagerLink:
    employee_id: str
    manager_id: str | None
    status: ManagerLinkStatus


@dataclass(frozen=True, slots=True)
class ManagerResolutionResult:
    links: tuple[ManagerLink, ...]
    issues: tuple[ValidationIssue, ...]


@dataclass(frozen=True, slots=True)
class ManagerSummary:
    employee_id: str
    employee_name: str
    email: str
    department: str
    direct_report_count: int


@dataclass(frozen=True, slots=True)
class IssueCount:
    code: str
    label: str
    count: int


@dataclass(frozen=True, slots=True)
class HierarchyResult:
    root_employees: tuple[Employee, ...]
    managers: tuple[ManagerSummary, ...]
    cycle_participants: tuple[Employee, ...]


@dataclass(frozen=True, slots=True)
class PreviewResult:
    total_source_rows: int
    accepted_employees: int
    rejected_rows: int
    root_employees: tuple[Employee, ...]
    managers: tuple[ManagerSummary, ...]
    cycle_participants: tuple[Employee, ...]
    issues: tuple[ValidationIssue, ...]
    issue_breakdown: tuple[IssueCount, ...]
    processing_time_ms: float
    records_per_second: float

    @property
    def manager_count(self) -> int:
        return len(self.managers)

    @property
    def cycle_participant_count(self) -> int:
        return len(self.cycle_participants)

    @property
    def validation_issue_count(self) -> int:
        return len(self.issues)
