"""Collect size and lexical indicators from a shared Rust file inventory."""

from __future__ import annotations

import base64
import json
import os
import pathlib

from support import prober
from support.models import FileMetrics, ToolProbeStatus

TOKEI_GAP = "tokei source metrics:"
RG_GAP = "rg source metrics:"

DOC = r"^\s*//[/!]"
CHANNEL = r"\b(?:unbounded_channel|mpsc::channel)\s*\("
UNWRAP = r"\.(?:unwrap|expect)\s*\(|\bpanic!\s*\("
TEST = r"#\s*\[\s*cfg\s*\(\s*test\s*\)\s*\]"


def count(value: int) -> int:
    if type(value) is not int or value < 0:
        raise ValueError("expected a nonnegative integer count")
    return value


def embedded_lines(stats: dict) -> int:
    return sum(
        sum(count(blob[key]) for key in ("code", "comments", "blanks"))
        + embedded_lines(blob)
        for blob in stats.get("blobs", {}).values()
    )


def inventory(output: str, root: pathlib.Path) -> list[FileMetrics]:
    payload = json.loads(output)
    rust = payload.get("Rust")
    if rust is None and "Total" in payload:
        raise ValueError("no files scanned")
    if not isinstance(rust, dict) or rust.get("inaccurate"):
        raise ValueError("missing or inaccurate Rust results")
    files = {}
    for report in rust["reports"]:
        path = str(root / report["name"])
        if path in files:
            raise ValueError(f"duplicate inventory entry: {path}")
        stats = report["stats"]
        files[path] = FileMetrics(
            path=path,
            sloc=count(stats["code"]),
            comment_lines=count(stats["comments"]) + embedded_lines(stats),
        )
    return [files[path] for path in sorted(files)]


def decode_field(field: dict) -> bytes:
    if "text" in field:
        return field["text"].encode()
    return base64.b64decode(field["bytes"], validate=True)


def collect_matches(output: str, files: dict[str, FileMetrics]) -> None:
    test_files = set()
    for row in output.splitlines():
        event = json.loads(row)
        if event["type"] != "match":
            continue
        data = event["data"]
        path = os.fsdecode(decode_field(data["path"]))
        file = files[path]
        line = decode_field(data["lines"]).lstrip()
        if line.startswith(b"//!") or (
            line.startswith(b"///") and not line.startswith(b"////")
        ):
            file.doc_comment_lines += 1
        matches = [decode_field(hit["match"]) for hit in data["submatches"]]
        if any(hit.startswith(b"#") for hit in matches):
            test_files.add(path)
        for hit in matches:
            if hit.startswith((b"unbounded_channel", b"mpsc::channel")):
                file.unbounded_channels += 1
            if (
                path not in test_files
                and not line.startswith((b"//", b"/*"))
                and hit.startswith((b".", b"panic!"))
            ):
                file.non_test_unwraps += 1


def measure_source(
    target: pathlib.Path,
    root: pathlib.Path,
    mise_detected: bool,
    tools: dict[str, ToolProbeStatus],
) -> tuple[list[FileMetrics], list[str]]:
    """Return source metrics and gaps for unavailable or failed measurements."""
    if not target.exists():
        return [], [f"{TOKEI_GAP} target does not exist: {target}"]
    code, output, gaps = prober.execute_tool_command(
        "tokei",
        [
            "--files",
            "--hidden",
            "--types",
            "Rust",
            "--output",
            "json",
            "--no-ignore",
            "--exclude",
            "target",
            "--exclude",
            "**/.*/**",
            "--",
            str(target),
        ],
        root,
        mise_detected,
        tools["tokei"],
        "Rust size and file inventory",
    )
    if code != 0:
        return [], [f"{TOKEI_GAP} {'; '.join(gaps)}"]
    try:
        files = inventory(output, root)
    except (AttributeError, KeyError, TypeError, ValueError) as error:
        return [], [f"{TOKEI_GAP} invalid output: {error}"]

    # Batch the exact Tokei paths to bound the argument list.
    for start in range(0, len(files), 64):
        batch = {file.path: file for file in files[start : start + 64]}
        code, output, gaps = prober.execute_tool_command(
            "rg",
            [
                "--no-config",
                "--json",
                "--text",
                "-e",
                CHANNEL,
                "-e",
                UNWRAP,
                "-e",
                TEST,
                "-e",
                DOC,
                "--",
                *batch,
            ],
            root,
            mise_detected,
            tools["rg"],
            "Rust documentation and resilience indicators",
        )
        try:
            if code == 0:
                collect_matches(output, batch)
            elif code != 1:
                # Exit 1 means no matches. Startup failures use another status.
                raise ValueError("; ".join(gaps))
        except (AttributeError, KeyError, TypeError, ValueError) as error:
            for file in files:
                file.doc_comment_lines = file.unbounded_channels = (
                    file.non_test_unwraps
                ) = 0
            return files, [f"{RG_GAP} {error}"]
    return files, []
