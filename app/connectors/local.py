"""Local filesystem storage connector."""

import os
from datetime import datetime
from typing import BinaryIO, Iterator

from app.connectors.base import FileMetadata, StorageConnector


class LocalStorageConnector(StorageConnector):
    """Reads directory trees, file stats, and bytes from the local filesystem."""

    def walk(self, base_path: str) -> Iterator[tuple[str, list[str]]]:
        for root, _dirs, files in os.walk(base_path):
            yield root, files

    def join_path(self, directory: str, name: str) -> str:
        return os.path.join(directory, name)

    def stat_file(self, path: str, name: str) -> FileMetadata:
        stat = os.stat(path)
        return FileMetadata(
            path=path,
            name=name,
            size=stat.st_size,
            created=datetime.fromtimestamp(stat.st_ctime).isoformat(),
            modified=datetime.fromtimestamp(stat.st_mtime).isoformat(),
        )

    def open_file(self, path: str) -> BinaryIO:
        return open(path, 'rb')
