"""Appends routing decisions to a JSON file (a single JSON array on disk)."""

import json
import threading
from pathlib import Path

from intent_router.schemas import RouteResult

DEFAULT_LOG_PATH = Path(__file__).resolve().parent / "routing_log.json"


class RoutingLogger:
    def __init__(self, log_path: Path = DEFAULT_LOG_PATH):
        self.log_path = Path(log_path)
        self._lock = threading.Lock()
        if not self.log_path.exists():
            self.log_path.write_text("[]")

    def log(self, result: RouteResult) -> None:
        with self._lock:
            try:
                records = json.loads(self.log_path.read_text())
            except (json.JSONDecodeError, FileNotFoundError):
                records = []
            records.append(json.loads(result.model_dump_json()))
            self.log_path.write_text(json.dumps(records, indent=2))
