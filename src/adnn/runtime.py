"""Determinism and an append-only attempt registry for subsequent experiments."""

from __future__ import annotations

import hashlib
import json
import os
import platform
import random
import sys
import tempfile
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path
from typing import Any


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":"))


def content_hash(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def atomic_json(path: Path, value: Any) -> None:
    """Write a complete JSON file, never a half-written final artifact."""
    payload = json.dumps(value, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def versions() -> dict[str, Any]:
    packages = ("torch", "transformers", "accelerate", "bitsandbytes", "huggingface-hub",
                "numpy", "scipy", "scikit-learn", "scienceworld", "psutil", "statsmodels")
    result: dict[str, Any] = {"python": sys.version, "platform": platform.platform()}
    for package in packages:
        try:
            result[package] = metadata.version(package)
        except metadata.PackageNotFoundError:
            result[package] = None
    return result


def seed_everything(seed: int, cpu_threads: int = 4) -> None:
    # Set before CUDA context creation. PYTHONHASHSEED must also be set at launch.
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
    import numpy as np
    import torch

    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.set_num_threads(cpu_threads)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.use_deterministic_algorithms(True)
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False


class RunAttempt:
    """A config+input identity may have multiple immutable, separately named attempts.

    Resume means reusing only an already completed matching result. Incomplete or
    failed attempts remain evidence and require a new attempt name. Never store
    tokens, credentials, or a full process environment in config or events.
    """

    def __init__(self, root: Path, config: dict, inputs: Any, attempt: str = "001"):
        if not attempt or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-" for c in attempt):
            raise ValueError("attempt must be a nonempty alphanumeric identifier")
        self.identity = content_hash({"config": config, "inputs": inputs})
        self.path = root / self.identity / attempt
        self.path.mkdir(parents=True, exist_ok=False)
        self.closed = False
        atomic_json(self.path / "manifest.json", {
            "identity": self.identity, "attempt": attempt, "created_utc": utc_now(),
            "config": config, "inputs": inputs, "versions": versions(), "status": "running",
        })

    def event(self, kind: str, **fields: Any) -> None:
        if self.closed:
            raise RuntimeError("attempt is closed")
        line = canonical_json({"timestamp_utc": utc_now(), "kind": kind, **fields})
        with (self.path / "events.jsonl").open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(line + "\n")
            stream.flush()
            os.fsync(stream.fileno())

    def finish(self, status: str, result: dict) -> None:
        if self.closed:
            raise RuntimeError("attempt is closed")
        if status not in {"completed", "failed", "blocked"}:
            raise ValueError("invalid terminal status")
        atomic_json(self.path / "result.json", {
            "identity": self.identity, "status": status, "finished_utc": utc_now(), "result": result,
        })
        manifest = json.loads((self.path / "manifest.json").read_text(encoding="utf-8"))
        manifest["status"] = status
        atomic_json(self.path / "manifest.json", manifest)
        self.closed = True

    @staticmethod
    def completed(path: Path, config: dict, inputs: Any) -> dict | None:
        expected = content_hash({"config": config, "inputs": inputs})
        try:
            manifest = json.loads((path / "manifest.json").read_text(encoding="utf-8"))
            result = json.loads((path / "result.json").read_text(encoding="utf-8"))
        except (FileNotFoundError, json.JSONDecodeError):
            return None
        if (manifest.get("status") == result.get("status") == "completed"
                and manifest.get("identity") == result.get("identity") == expected):
            return result
        return None
