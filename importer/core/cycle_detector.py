"""Iterative cycle detection for a directed graph with at most one manager edge per node."""


def find_cycle_members(
    employee_ids: tuple[str, ...], manager_by_employee_id: dict[str, str]
) -> frozenset[str]:
    """Return only nodes in cycles, excluding nodes that merely lead into cycles.

    Each employee is added to a completed path once. positions is local to a
    single traversal, so revisiting a node in that map identifies a cycle in the
    current path rather than a previously completed component.
    """
    completed: set[str] = set()
    cycle_members: set[str] = set()

    for start in employee_ids:
        if start in completed:
            continue

        path: list[str] = []
        positions: dict[str, int] = {}
        current: str | None = start

        while current is not None and current not in completed and current not in positions:
            positions[current] = len(path)
            path.append(current)
            current = manager_by_employee_id.get(current)

        if current is not None and current in positions:
            cycle_members.update(path[positions[current] :])

        completed.update(path)

    return frozenset(cycle_members)
