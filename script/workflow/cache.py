"""Tiny JSON key -> text cache, so repeated runs on the same label cost no Typhoon calls.
A missing or broken cache file is treated as empty; a failed write only logs a warning."""
import hashlib
import json
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


def text_sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def file_sha256(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class JsonCache:
    def __init__(self, path: Optional[str]):
        self.path = Path(path) if path else None      # None disables the cache

    def _read(self) -> dict:
        try:
            return json.loads(self.path.read_text(encoding="utf-8")) if self.path else {}
        except (OSError, ValueError):
            return {}

    def get(self, key: str) -> Optional[str]:
        return self._read().get(key) or None

    def set(self, key: str, value: str) -> None:
        if not self.path:
            return
        try:
            data = self._read()
            data[key] = value
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            tmp.replace(self.path)
        except OSError:
            logger.warning("Could not write cache %s", self.path, exc_info=True)
