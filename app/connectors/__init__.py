"""Storage connector interfaces and built-in implementations."""

from app.connectors.base import FileMetadata, StorageConnector
from app.connectors.local import LocalStorageConnector

__all__ = ['FileMetadata', 'StorageConnector', 'LocalStorageConnector']
