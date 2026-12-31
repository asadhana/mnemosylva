"""Abstract interface and metadata types for storage connectors."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import BinaryIO, Iterator


@dataclass(frozen=True)
class FileMetadata:
    """Metadata describing a file discovered by a storage connector."""

    path: str
    name: str
    size: int
    created: str
    modified: str


class StorageConnector(ABC):
    """Base interface for storage backends that Mnemosylva can scan."""

    @abstractmethod
    def walk(self, base_path: str) -> Iterator[tuple[str, list[str]]]:
        """Yield ``(directory, filenames)`` tuples under ``base_path``."""

    @abstractmethod
    def join_path(self, directory: str, name: str) -> str:
        """Combine a directory path and filename into a full file path."""

    @abstractmethod
    def stat_file(self, path: str, name: str) -> FileMetadata:
        """Return metadata for the file at ``path``."""

    @abstractmethod
    def open_file(self, path: str) -> BinaryIO:
        """Open the file at ``path`` for binary reading."""
