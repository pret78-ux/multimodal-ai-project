"""Content-addressed JSON cache."""
import hashlib
import json
import os
from pathlib import Path

class CacheManager:
    """Store only validated results."""
    def __init__(self, root: Path):
        self.root = root

    def path(self, kind: str, model: str, prompt: str, payload: bytes) -> Path:
        key = hashlib.sha256(json.dumps([kind, model, prompt, 0]).encode() + payload)
        return self.root / kind / (key.hexdigest() + ".json")

    @staticmethod
    def write(path: Path, data: dict | list) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(f".{os.getpid()}.tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf8")
        tmp.replace(path)
