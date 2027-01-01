"""Single orchestration entry point for the HRIS import preview."""
from time import perf_counter

from .csv_parser import parse_csv
from .hierarchy import analyze_hierarchy
from .identity_validation import validate_identities
from .manager_resolution import resolve_managers
from .models import PreviewResult
from .reporting import build_preview_result


def process_import(file_bytes: bytes) -> PreviewResult:
    """Process a CSV upload and return a complete preview without Django dependencies."""
    started_at = perf_counter()

    parsed = parse_csv(file_bytes)
    identities = validate_identities(parsed.employees)
    manager_resolution = resolve_managers(identities.valid_employees)
    hierarchy = analyze_hierarchy(identities.valid_employees, manager_resolution.links)

    processing_time_ms = (perf_counter() - started_at) * 1000
    return build_preview_result(
        parsed=parsed,
        identities=identities,
        managers=manager_resolution,
        hierarchy=hierarchy,
        processing_time_ms=processing_time_ms,
    )
