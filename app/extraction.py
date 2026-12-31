"""Metadata extraction, hashing, and display formatting helpers."""

import hashlib
import os

from app.connectors.base import StorageConnector


def get_file_hash(connector: StorageConnector, path: str, verbose: bool = False) -> str | None:
    """Compute the SHA-256 hex digest for a file via the given connector."""
    try:
        with connector.open_file(path) as f:
            return hashlib.sha256(f.read()).hexdigest()
    except Exception as e:
        if verbose:
            print(f"Hashing failed for {path}: {e}")
        return None


def extract_extension(name: str) -> str:
    """Return the lowercased file extension (including leading dot) for a filename."""
    return os.path.splitext(name)[1].lower()


def extract_dirname(path: str) -> str:
    """Return the parent directory path for a file path."""
    return os.path.dirname(path)


def format_size(size: int | None) -> str:
    """Convert bytes to a human-readable string."""
    if size is None:
        return '—'
    if size < 1024:
        return f'{size} B'
    elif size < 1024 * 1024:
        return f'{size / 1024:.1f} KB'
    elif size < 1024 * 1024 * 1024:
        return f'{size / (1024 * 1024):.1f} MB'
    else:
        return f'{size / (1024 * 1024 * 1024):.1f} GB'


def enrich_file_row(name: str, path: str, size: int | None, modified: str) -> tuple:
    """Build the enriched tuple expected by the index template.

    Returns ``(name, path, size_raw, size_label, modified, ext, dirname)``.
    """
    return (
        name,
        path,
        size,
        format_size(size),
        modified,
        extract_extension(name),
        extract_dirname(path),
    )
