"""Search, filtering, and sorting helpers for the file index."""

from app.config import (
    DEFAULT_SORT_COL,
    DEFAULT_SORT_DIR,
    JUNK_EXTENSIONS,
    JUNK_NAMES,
    VALID_SORT_COLS,
    VALID_SORT_DIRS,
)


def build_where_clause(show_junk: bool, search_query: str | None = None) -> tuple[str, list[str]]:
    """Build a parameterized SQL WHERE clause with optional junk filter and filename search."""
    conditions: list[str] = []
    params: list[str] = []

    if not show_junk:
        sorted_names = sorted(JUNK_NAMES)
        name_placeholders = ','.join('?' for _ in sorted_names)
        conditions.append(f"UPPER(name) NOT IN ({name_placeholders})")
        params.extend(sorted_names)
        for ext in sorted(JUNK_EXTENSIONS):
            conditions.append("LOWER(name) NOT LIKE ?")
            params.append(f'%{ext}')

    if search_query:
        conditions.append("LOWER(name) LIKE ?")
        params.append(f'%{search_query.lower()}%')

    where = ('WHERE ' + ' AND '.join(conditions)) if conditions else ''
    return where, params


def normalize_sort(sort: str, direction: str) -> tuple[str, str]:
    """Validate and normalize sort column and direction parameters."""
    if sort not in VALID_SORT_COLS:
        sort = DEFAULT_SORT_COL
    if direction not in VALID_SORT_DIRS:
        direction = DEFAULT_SORT_DIR
    return sort, direction


def list_file_types(scan_metadata: dict) -> list[str]:
    """Return sorted non-empty file extensions recorded in scan metadata."""
    if scan_metadata.get('file_types'):
        return sorted(ext for ext in scan_metadata['file_types'] if ext)
    return []
