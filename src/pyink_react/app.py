"""App-level handle returned by ``use_app`` (M2)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable


@dataclass
class AppHandle:
    exit: Callable[[BaseException | None], None]
    # Populated by the reconciler with references to stdin/stdout wrappers.
    extras: dict[str, Any]
