"""Background directory scanning and in-process scan state management."""

import threading
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime

from app.config import DEFAULT_DEMO_MODE, DEFAULT_VERBOSE, MAX_DEMO_FILES
from app.connectors.base import StorageConnector
from app.db import get_connection, upsert_file
from app.extraction import extract_extension, get_file_hash


@dataclass
class ScanState:
    """In-process state for the active or most recent scan."""

    demo_mode: bool = DEFAULT_DEMO_MODE
    verbose: bool = DEFAULT_VERBOSE
    scanning: bool = False
    scanner_thread: threading.Thread | None = None
    metadata: dict = field(default_factory=dict)
    progress: dict = field(default_factory=lambda: {'file_count': 0, 'current_dir': ''})
    lock: threading.Lock = field(default_factory=threading.Lock, repr=False)


class Scanner:
    """Coordinates storage traversal, metadata extraction, and index persistence."""

    def __init__(
        self,
        db_path: str,
        connector: StorageConnector,
        state: ScanState | None = None,
        max_demo_files: int = MAX_DEMO_FILES,
    ) -> None:
        self.db_path = db_path
        self.connector = connector
        self.state = state if state is not None else ScanState()
        self.max_demo_files = max_demo_files

    def scan_directory(
        self,
        base_path: str,
        demo_mode: bool = False,
        verbose: bool = False,
    ) -> dict:
        """Scan ``base_path`` using the configured connector and store results in SQLite."""
        with self.state.lock:
            self.state.scanning = True
            self.state.progress = {'file_count': 0, 'current_dir': base_path}

        start_time = datetime.now()
        conn = get_connection(self.db_path)
        file_count = 0
        extensions: list[str] = []

        try:
            c = conn.cursor()
            for root, files in self.connector.walk(base_path):
                if not self.is_scanning():
                    break
                with self.state.lock:
                    self.state.progress['current_dir'] = root
                if verbose:
                    print(f"Scanning directory: {root}")
                for name in files:
                    if not self.is_scanning():
                        break
                    full_path = self.connector.join_path(root, name)
                    try:
                        file_meta = self.connector.stat_file(full_path, name)
                        file_hash = get_file_hash(self.connector, full_path, verbose=verbose)
                        upsert_file(c, file_meta, file_hash)
                        ext = extract_extension(name)
                        extensions.append(ext)
                        if verbose:
                            print(f"Indexed: {full_path}")
                        file_count += 1
                        with self.state.lock:
                            self.state.progress['file_count'] = file_count
                        if demo_mode and file_count >= self.max_demo_files:
                            if verbose:
                                print("Demo mode limit reached. Stopping scan.")
                            with self.state.lock:
                                self.state.scanning = False
                            break
                    except Exception as e:
                        if verbose:
                            print(f"Failed to index {full_path}: {e}")
                        continue

            conn.commit()
        finally:
            conn.close()
            with self.state.lock:
                self.state.scanning = False

        end_time = datetime.now()
        metadata = {
            'start_time': start_time,
            'end_time': end_time,
            'file_count': file_count,
            'scan_dir': base_path,
            'file_types': dict(Counter(extensions)),
        }
        with self.state.lock:
            self.state.metadata = metadata
        return metadata

    def start_scan(
        self,
        base_path: str,
        demo_mode: bool,
        verbose: bool | None = None,
    ) -> bool:
        """Start a background scan thread if one is not already running."""
        with self.state.lock:
            self.state.demo_mode = demo_mode
            if self.state.scanning:
                return False
            use_verbose = self.state.verbose if verbose is None else verbose
            self.state.scanning = True
            thread = threading.Thread(
                target=self.scan_directory,
                args=(base_path, demo_mode, use_verbose),
            )
            self.state.scanner_thread = thread
        thread.start()
        return True

    def stop_scan(self) -> None:
        """Signal any active scan to stop."""
        with self.state.lock:
            self.state.scanning = False

    def is_scanning(self) -> bool:
        """Return whether a scan is currently active."""
        with self.state.lock:
            return self.state.scanning

    def get_status(self) -> dict:
        """Return a JSON-serializable snapshot of current scan progress."""
        with self.state.lock:
            return {
                'scanning': self.state.scanning,
                'file_count': self.state.progress.get('file_count', 0),
                'current_dir': self.state.progress.get('current_dir', ''),
            }

    def get_metadata(self) -> dict:
        """Return a copy of the most recent scan metadata."""
        with self.state.lock:
            return dict(self.state.metadata)
