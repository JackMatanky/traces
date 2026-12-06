"""Public API facade for the rust-design support package.

Re-exports core primitives, data models, source scanners, process runners,
and tool capability analyzers with clean, predictable interfaces.
"""

from __future__ import annotations

from . import (
    catalog,
    environment,
    io,
    models,
    prober,
    process,
    report_io,
    runner,
    size,
)

__all__: list[str] = [
    "catalog",
    "environment",
    "io",
    "models",
    "process",
    "prober",
    "report_io",
    "runner",
    "size",
]
