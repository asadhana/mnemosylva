"""SQLite database access layer for the Mnemosylva file index."""

import sqlite3

from app.config import VALID_SORT_COLS
from app.connectors.base import FileMetadata
from app.search import build_where_clause, normalize_sort


def get_connection(db_path: str) -> sqlite3.Connection:
    """Open a connection to the SQLite index database."""
    return sqlite3.connect(db_path)


def create_db(db_path: str) -> None:
    """Ensure the ``files`` table exists in the index database."""
    conn = get_connection(db_path)
    try:
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS files (
                        id INTEGER PRIMARY KEY,
                        path TEXT UNIQUE,
                        name TEXT,
                        size INTEGER,
                        created TEXT,
                        modified TEXT,
                        hash TEXT
                    )''')
        conn.commit()
    finally:
        conn.close()


def clear_index(db_path: str) -> None:
    """Remove all indexed entries from the ``files`` table."""
    conn = get_connection(db_path)
    try:
        c = conn.cursor()
        c.execute("DELETE FROM files")
        conn.commit()
    finally:
        conn.close()


def upsert_file(
    cursor: sqlite3.Cursor,
    file_meta: FileMetadata,
    file_hash: str | None,
) -> None:
    """Insert or replace a single file entry using an active cursor."""
    cursor.execute(
        "INSERT OR REPLACE INTO files (path, name, size, created, modified, hash) VALUES (?, ?, ?, ?, ?, ?)",
        (
            file_meta.path,
            file_meta.name,
            file_meta.size,
            file_meta.created,
            file_meta.modified,
            file_hash,
        ),
    )


def query_files(
    db_path: str,
    show_junk: bool,
    search_query: str | None,
    sort: str,
    direction: str,
    page: int,
    per_page: int,
) -> tuple[list[tuple], int, int, int]:
    """Query paginated file rows matching the given filter and sort criteria.

    Returns ``(rows, total, total_pages, page)`` where ``page`` is clamped to
    ``[1, total_pages]``.
    """
    sort, direction = normalize_sort(sort, direction)
    where, params = build_where_clause(show_junk, search_query or None)
    order_by = f"ORDER BY {VALID_SORT_COLS[sort]} {direction.upper()}"

    conn = get_connection(db_path)
    try:
        c = conn.cursor()
        c.execute(f"SELECT COUNT(*) FROM files {where}", params)
        total = c.fetchone()[0]
        total_pages = max(1, (total + per_page - 1) // per_page)
        page = min(max(1, page), total_pages)
        offset = (page - 1) * per_page

        c.execute(
            f"SELECT name, path, size, modified FROM files {where} {order_by} LIMIT ? OFFSET ?",
            params + [per_page, offset],
        )
        raw_files = c.fetchall()
    finally:
        conn.close()

    return raw_files, total, total_pages, page
