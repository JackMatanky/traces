#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "pydantic>=2.0",
# ]
# ///
"""Deterministic architectural metrics gatherer for rust-design.

Gathers SLoC, doc comments, graph topology, public API items, CRAP scores,
maintainability hotspots, and duplicate dependencies. Generates validated JSON.

Usage:
    .agents/skills/rust-design/scripts/measure.py <target_path> [out]
    uv run measure.py <target_path> [out]
"""

from __future__ import annotations

import datetime
import json
import math
import os
import pathlib
import re
import sys
from typing import Any

from support import environment, io, models, prober, size

# ---------------------------------------------------------------------------
# Metric Thresholds & Sampling Limits
# ---------------------------------------------------------------------------
CRAP_EVALUATION_THRESHOLDS: dict[str, float] = {
    "elevated": 8.0,
    "high": 15.0,
}

COLLECTION_SAMPLE_LIMITS: dict[str, int] = {
    "top_fan": 10,
    "public_api": 15,
    "crap": 25,
    "hotspots": 20,
}

ANSI_COLOR_ESCAPE_PATTERN: re.Pattern[str] = re.compile(
    r"\x1b\[[0-9;]*[a-zA-Z]"
)
RUST_SYMBOL_DECLARATION_PATTERN: re.Pattern[str] = re.compile(
    r"^\s*(?:pub(?:\s*\([^)]*\))?\s+)?(?:async\s+)?"
    r"(fn|struct|enum|trait|type|union)\s+([A-Za-z0-9_]+)"
)


def strip_ansi_color_escapes(raw_text: str) -> str:
    """Remove terminal ANSI color escape codes from tool output."""
    return ANSI_COLOR_ESCAPE_PATTERN.sub("", raw_text)


def extract_lexical_fallback_symbols(
    scanned_files: list[models.FileMetrics],
) -> int:
    """Count symbol declarations as a fallback when graph tools are absent.

    Args:
        scanned_files: List of scanned source file records.

    Returns:
        Estimated count of struct, enum, fn, trait, and type definitions.
    """
    total_declarations: int = 0
    for f in scanned_files:
        p = pathlib.Path(f.path)
        try:
            content = p.read_text(encoding="utf-8", errors="replace")
            for line in content.splitlines():
                if RUST_SYMBOL_DECLARATION_PATTERN.search(line):
                    total_declarations += 1
        except OSError:
            continue
    return total_declarations


def gather_graph_topology(
    target_p: pathlib.Path,
    workspace_root: pathlib.Path,
    mise_detected: bool,
    probe_tools: dict[str, models.ToolProbeStatus],
    file_map: dict[str, models.FileMetrics],
    fallback_files: list[models.FileMetrics] | None,
) -> tuple[int, int, list[str]]:
    """Collect graph node/edge counts and per-file symbol counts."""
    graph_nodes: int = 0
    graph_edges: int = 0
    gaps: list[str] = []

    if probe_tools["codegraph"].available:
        code, out, tool_gaps = prober.execute_tool_command(
            "codegraph",
            ["status", "-j"],
            workspace_root,
            mise_detected,
            probe_tools["codegraph"],
            "graph status",
        )
        gaps.extend(tool_gaps)
        if code == 0:
            try:
                cg_data: dict[str, Any] = json.loads(out)
                graph_nodes = cg_data.get("nodeCount", 0)
                graph_edges = cg_data.get("edgeCount", 0)
            except (ValueError, TypeError):
                gaps.append("Failed to parse codegraph status JSON output")

        filter_arg: str = (
            str(target_p.relative_to(workspace_root))
            if target_p.is_relative_to(workspace_root)
            else str(target_p)
        )
        code, out, _ = prober.execute_tool_command(
            "codegraph",
            ["files", "-j", "--filter", filter_arg],
            workspace_root,
            mise_detected,
            probe_tools["codegraph"],
            "file symbols",
        )
        if code == 0:
            try:
                files_json: Any = json.loads(out)
                if isinstance(files_json, list):
                    for item in files_json:
                        fpath: str = item.get("path", "")
                        if fpath in file_map:
                            file_map[fpath].node_count = item.get(
                                "nodeCount", item.get("symbols", 0)
                            )
            except (ValueError, TypeError, AttributeError):
                pass
    elif probe_tools["rustgraph"].available:
        code, out, tool_gaps = prober.execute_tool_command(
            "rustgraph",
            ["structure", "--json"],
            workspace_root,
            mise_detected,
            probe_tools["rustgraph"],
            "graph structure",
        )
        gaps.extend(tool_gaps)
        if code == 0:
            try:
                rg_data: dict[str, Any] = json.loads(out)
                graph_nodes = len(rg_data.get("items", []))
            except (ValueError, TypeError):
                gaps.append("Failed to parse rustgraph structure JSON")
    elif fallback_files is None:
        gaps.append(
            f"{models.GRAPH_NODES_GAP} no graph tool or Rust file inventory"
        )
    else:
        # Lexical symbol extraction fallback
        fallback_count = extract_lexical_fallback_symbols(fallback_files)
        graph_nodes = fallback_count
        gaps.append(
            "Neither codegraph nor rustgraph available; "
            "used lexical symbol declaration fallback for node counts"
        )

    return graph_nodes, graph_edges, gaps


def gather_dependencies(
    workspace_root: pathlib.Path,
    mise_detected: bool,
    probe_tools: dict[str, models.ToolProbeStatus],
    crate_name: str,
) -> tuple[models.DependencySummary, list[str]]:
    """Gather condensed dependency summary (fan-in/out, edges, cycles)."""
    node_set: set[str] = set()
    edge_count: int = 0
    fan_in: dict[str, int] = {}
    fan_out: dict[str, int] = {}
    cycles: list[str] = []

    args: list[str] = ["dependencies", "--lib"]
    if crate_name != "workspace":
        args.extend(["--package", crate_name])

    code, out, gaps = prober.execute_tool_command(
        "cargo_modules",
        args,
        workspace_root,
        mise_detected,
        probe_tools["cargo_modules"],
        "module dependency graph",
    )
    if code != 0 and crate_name != "workspace":
        # Fallback without --package if flag was unsupported
        code, out, gaps = prober.execute_tool_command(
            "cargo_modules",
            ["dependencies", "--lib"],
            workspace_root,
            mise_detected,
            probe_tools["cargo_modules"],
            "module dependency graph (workspace fallback)",
        )

    if code == 0:
        for line in out.splitlines():
            if "->" in line:
                parts: list[str] = line.split("->")
                src: str = parts[0].strip().strip('"').strip(";")
                dst: str = parts[1].strip().strip('"').strip(";")
                if src and dst:
                    node_set.add(src)
                    node_set.add(dst)
                    edge_count += 1
                    fan_out[src] = fan_out.get(src, 0) + 1
                    fan_in[dst] = fan_in.get(dst, 0) + 1

    top_limit: int = COLLECTION_SAMPLE_LIMITS["top_fan"]
    top_fan_in: list[tuple[str, int]] = sorted(
        fan_in.items(), key=lambda kv: kv[1], reverse=True
    )[:top_limit]
    top_fan_out: list[tuple[str, int]] = sorted(
        fan_out.items(), key=lambda kv: kv[1], reverse=True
    )[:top_limit]

    summary = models.DependencySummary(
        total_nodes=len(node_set),
        total_edges=edge_count,
        cycles=cycles,
        top_fan_in=[
            models.DependencyDegree(module=m, in_degree=d)
            for m, d in top_fan_in
        ],
        top_fan_out=[
            models.DependencyDegree(module=m, out_degree=d)
            for m, d in top_fan_out
        ],
    )
    return summary, gaps


def gather_public_api(
    workspace_root: pathlib.Path,
    mise_detected: bool,
    probe_tools: dict[str, models.ToolProbeStatus],
    crate_name: str,
) -> tuple[models.PublicApiSurface, list[str]]:
    """Gather public API items via cargo-public-api scoped to crate."""
    items: list[str] = []
    args: list[str] = []
    if crate_name != "workspace":
        args = ["--package", crate_name]

    code, out, gaps = prober.execute_tool_command(
        "cargo_public_api",
        args,
        workspace_root,
        mise_detected,
        probe_tools["cargo_public_api"],
        "public API surface",
    )
    if code != 0 and crate_name != "workspace":
        # Fallback without --package
        code, out, gaps = prober.execute_tool_command(
            "cargo_public_api",
            [],
            workspace_root,
            mise_detected,
            probe_tools["cargo_public_api"],
            "public API surface (workspace fallback)",
        )

    if code == 0:
        clean_text = strip_ansi_color_escapes(out)
        items = [ln.strip() for ln in clean_text.splitlines() if ln.strip()]

    surface = models.PublicApiSurface(
        item_count=len(items),
        items_sample=items[: COLLECTION_SAMPLE_LIMITS["public_api"]],
    )
    return surface, gaps


def gather_crap_risks(
    workspace_root: pathlib.Path,
    mise_detected: bool,
    probe_tools: dict[str, models.ToolProbeStatus],
    scan_root: pathlib.Path,
) -> tuple[list[models.CrapRiskRecord], list[str]]:
    """Gather coverage-backed scores for the requested target."""
    scope = scan_root.resolve()
    coverage = workspace_root / "lcov.info"
    if not coverage.is_file():
        return [], [f"{models.CRAP_GAP} missing {coverage}"]
    args = [
        "--path", str(scope), "--lcov", str(coverage),
        "--missing", "pessimistic", "--min", "0", "--format", "json",
    ]
    code, out, gaps = prober.execute_tool_command(
        "cargo_crap",
        args,
        workspace_root,
        mise_detected,
        probe_tools["cargo_crap"],
        "test risk scoring",
    )
    if code != 0:
        return [], [f"{models.CRAP_GAP} {' '.join(gaps)}"]
    try:
        payload = json.loads(out)
        pattern = coverage_ignore_pattern()
        if size.count(payload["diagnostics"]["analyzed_files"]) == 0:
            raise ValueError("cargo-crap analyzed no files")
        covered = lcov_covered_files(coverage)
        risks, skipped = parse_crap_entries(
            payload["entries"], workspace_root, scope, covered, pattern
        )
    except ScopeLeak as leak:
        detail = ", ".join(leak.files[:3])
        gaps.append(
            f"{models.CRAP_GAP} cargo-crap analyzed files outside the "
            f"target: {detail}"
        )
        return leak.risks, gaps
    except (ValueError, TypeError, KeyError, OSError) as error:
        return [], [f"{models.CRAP_GAP} {error}"]
    if skipped:
        gaps.append(f"{models.CRAP_GAP} {skipped} functions lack coverage data")
    return risks, gaps


def coverage_ignore_pattern() -> re.Pattern[str] | None:
    """Compile the project coverage policy regex from the environment."""
    ignore = os.environ.get("COVERAGE_IGNORE_REGEX", "").strip()
    if not ignore:
        return None
    return re.compile(ignore)


def lcov_covered_files(coverage: pathlib.Path) -> set[str]:
    """Collect resolved file paths from the LCOV SF records."""
    covered: set[str] = set()
    with coverage.open() as handle:
        for line in handle:
            if line.startswith("SF:"):
                covered.add(
                    str(pathlib.Path(line[3:].strip()).resolve())
                )
    return covered


def parse_crap_entries(
    entries: list[dict[str, Any]],
    workspace_root: pathlib.Path,
    scope: pathlib.Path,
    covered: set[str],
    pattern: re.Pattern[str] | None = None,
) -> tuple[list[models.CrapRiskRecord], int]:
    """Keep ranked functions with coverage data and reject scope leaks."""
    if not isinstance(entries, list):
        raise TypeError("invalid entries array")
    risks: list[models.CrapRiskRecord] = []
    skipped = 0
    out_of_scope: list[str] = []
    unmatched: list[str] = []
    for entry in entries:
        path = (workspace_root / entry["file"]).resolve()
        if not path.is_relative_to(scope):
            out_of_scope.append(entry["file"])
            continue
        if pattern is not None and pattern.search(entry["file"]):
            continue
        if str(path) not in covered:
            unmatched.append(entry["file"])
            continue
        if entry["coverage"] is None:
            skipped += 1
            continue
        coverage = entry["coverage"]
        if type(coverage) not in (float, int) or not 0 <= coverage <= 100:
            raise ValueError("invalid CRAP coverage percentage")
        risk = models.CrapRiskRecord(
            function=entry["function"],
            location=f"{entry['file']}:{size.count(entry['line'])}",
            crap_score=entry["crap"],
        )
        if not math.isfinite(risk.crap_score):
            raise ValueError("non-finite CRAP score")
        if risk.crap_score > CRAP_EVALUATION_THRESHOLDS["elevated"]:
            risks.append(risk)
    if out_of_scope:
        raise ScopeLeak(risks, out_of_scope)
    if unmatched:
        detail = ", ".join(unmatched[:3])
        raise ValueError(
            f"LCOV lacks coverage for {len(unmatched)} analyzed "
            f"files. Unmatched: {detail}"
        )
    return sorted(risks, key=lambda risk: -risk.crap_score), skipped


class ScopeLeak(Exception):
    """Carry in-scope risks plus out-of-scope file names for the caller."""

    def __init__(
        self,
        risks: list[models.CrapRiskRecord],
        files: list[str],
    ) -> None:
        self.risks = risks
        self.files = files


def parse_messrust_codesize(
    output: str,
) -> tuple[list[models.MaintainabilityHotspot], str | None]:
    """Parse messrust JSON codesize output into hotspot records.

    Returns records and an error message, or None when parsing succeeds.
    """
    try:
        payload = json.loads(output)
    except json.JSONDecodeError as error:
        return [], f"invalid JSON output: {error}"
    files = payload.get("files") if isinstance(payload, dict) else None
    if not isinstance(files, list):
        return [], "missing or invalid 'files' array"
    severity_by_priority: dict[int, models.HotspotSeverity] = {
        1: "high",
        2: "high",
    }
    hotspots: list[models.MaintainabilityHotspot] = []
    for entry in files:
        if not isinstance(entry, dict) or not isinstance(
            entry.get("file"), str
        ) or not isinstance(entry.get("violations"), list):
            return [], "invalid file record"
        path = entry["file"]
        for violation in entry["violations"]:
            if not isinstance(violation, dict):
                return [], "invalid violation record"
            priority = violation.get("priority")
            if type(priority) is not int or priority < 1:
                return [], "invalid violation priority"
            severity = severity_by_priority.get(
                priority,
                "warning" if priority == 3 else "info",
            )
            line = violation.get("beginLine", "")
            rule = violation.get("rule", "UnknownRule")
            description = violation.get("description", "")
            hotspots.append(
                models.MaintainabilityHotspot(
                    raw=f"{path}:{line} [{rule}] {description}",
                    severity=severity,
                )
            )
    return hotspots, None


def gather_hotspots(
    workspace_root: pathlib.Path,
    target_p: pathlib.Path,
    mise_detected: bool,
    probe_tools: dict[str, models.ToolProbeStatus],
) -> tuple[list[models.MaintainabilityHotspot], list[str]]:
    """Gather maintainability hotspots from messrust JSON codesize."""
    scan_root = target_p
    if target_p.is_dir() and (target_p / "src").is_dir():
        scan_root = target_p / "src"
    args: list[str] = [
        str(scan_root),
        "json",
        "codesize",
        "--minimumpriority",
        "3",
        "--ignore-tests",
    ]
    code, out, gaps = prober.execute_tool_command(
        "messrust",
        args,
        workspace_root,
        mise_detected,
        probe_tools["messrust"],
        "maintainability hotspots",
        success_codes=(0, 2),
    )
    if gaps:
        return [], [f"{models.MESSRUST_GAP} {' '.join(gaps)}"]
    hotspots, parse_error = parse_messrust_codesize(
        strip_ansi_color_escapes(out)
    )
    if parse_error is None and (code == 2) != bool(hotspots):
        parse_error = "exit status does not match the findings"
    if parse_error is not None:
        return [], [f"{models.MESSRUST_GAP} {parse_error}"]
    return hotspots, []


def parse_kimun_deps(
    output: str,
) -> tuple[int | None, list[str], str | None]:
    """Parse Kimün km deps JSON into cycle count and cycle details.

    Returns (cycle_count, cycles, error). error is None on success.
    """
    try:
        payload = json.loads(output)
    except json.JSONDecodeError as error:
        return None, [], f"invalid JSON output: {error}"
    if not isinstance(payload, dict):
        return None, [], "expected a JSON object"
    files = payload.get("files")
    if not isinstance(files, list) or not files:
        return None, [], "no files analyzed"
    cycle_count = payload.get("cycle_count")
    cycles = payload.get("cycles")
    if type(cycle_count) is not int or cycle_count < 0:
        return None, [], "missing or invalid 'cycle_count'"
    if not isinstance(cycles, list) or len(cycles) != cycle_count:
        return None, [], "cycle count does not match the cycle records"
    details: list[str] = []
    for cycle in cycles:
        if not isinstance(cycle, list) or not cycle or not all(
            isinstance(item, str) and item for item in cycle
        ):
            return None, [], "invalid cycle record"
        details.append(" ".join(cycle))
    return cycle_count, details, None


def gather_kimun_graph(
    workspace_root: pathlib.Path,
    target_p: pathlib.Path,
    mise_detected: bool,
    probe_tools: dict[str, models.ToolProbeStatus],
) -> tuple[int | None, list[str], list[str]]:
    """Gather file-graph cycles from Kimün km deps.

    Returns (cycle_count, cycle_details, gaps). cycle_count is None
    when the graph could not be measured.
    """
    args: list[str] = ["deps", str(target_p), "--format", "json"]
    code, out, gaps = prober.execute_tool_command(
        "kimun",
        args,
        workspace_root,
        mise_detected,
        probe_tools["kimun"],
        "file graph cycles",
    )
    if code != 0 or gaps:
        return None, [], [f"{models.KIMUN_GAP} {' '.join(gaps)}"]
    cycle_count, details, parse_error = parse_kimun_deps(
        strip_ansi_color_escapes(out)
    )
    if parse_error is not None:
        gaps.append(f"{models.KIMUN_GAP} {parse_error}")
        return None, [], gaps
    return cycle_count, details, gaps


def gather_kimun_score(
    workspace_root: pathlib.Path,
    target_p: pathlib.Path,
    mise_detected: bool,
    probe_tools: dict[str, models.ToolProbeStatus],
) -> tuple[float | None, str | None, int | None, list[str]]:
    """Gather an advisory score for a nonempty Kimün scan."""
    code, out, gaps = prober.execute_tool_command(
        "kimun",
        ["score", str(target_p), "--format", "json", "--model", "cogcom"],
        workspace_root,
        mise_detected,
        probe_tools["kimun"],
        "code health score",
    )
    if code != 0 or gaps:
        return None, None, None, [f"{models.SCORE_GAP} {' '.join(gaps)}"]
    try:
        payload = json.loads(strip_ansi_color_escapes(out))
        score, grade, files = (
            payload["score"], payload["grade"], payload["files_analyzed"]
        )
        if (
            type(score) not in (int, float)
            or not math.isfinite(score)
            or not 0 <= score <= 100
            or not isinstance(grade, str)
            or not grade
            or type(files) is not int
            or files <= 0
        ):
            raise ValueError("invalid score or empty scan")
        return float(score), grade, files, []
    except (ValueError, TypeError, KeyError) as error:
        return None, None, None, [f"{models.SCORE_GAP} {error}"]


def gather_duplicate_dependencies(
    workspace_root: pathlib.Path,
    mise_detected: bool,
    probe_tools: dict[str, models.ToolProbeStatus],
    crate_name: str,
) -> list[str]:
    """Gather duplicate dependencies from cargo tree -d."""
    args: list[str] = ["-d"]
    if crate_name != "workspace":
        args.extend(["-p", crate_name])

    code, out, _ = prober.execute_tool_command(
        "cargo_tree",
        args,
        workspace_root,
        mise_detected,
        probe_tools["cargo_tree"],
        "duplicate dependencies",
    )
    if code != 0 and crate_name != "workspace":
        code, out, _ = prober.execute_tool_command(
            "cargo_tree",
            ["-d"],
            workspace_root,
            mise_detected,
            probe_tools["cargo_tree"],
            "duplicate dependencies (workspace fallback)",
        )

    if code == 0:
        return [ln.strip() for ln in out.splitlines() if ln.strip()]
    return []


def gather_metrics(
    target_path_str: str, env: models.EnvironmentContext
) -> models.ArchitecturalBaselineReport:
    """Gather and compose full validated baseline report."""
    workspace_root: pathlib.Path = pathlib.Path(env.workspace_root)
    target_p: pathlib.Path = pathlib.Path(target_path_str)
    if not target_p.is_absolute():
        target_p = workspace_root / target_p

    crate_ctx = environment.resolve_target_crate(target_p, workspace_root)

    probe_tools: dict[str, models.ToolProbeStatus] = (
        prober.probe_all_registered_tools(workspace_root, env.mise_detected)
    )

    measured_files, size_gaps = size.measure_source(
        target_p, workspace_root, env.mise_detected, probe_tools
    )
    file_map: dict[str, models.FileMetrics] = {
        f.path: f for f in measured_files
    }

    all_gaps: list[str] = list(size_gaps)
    inventory_missing = any(gap.startswith(size.TOKEI_GAP) for gap in size_gaps)

    graph_nodes, graph_edges, topo_gaps = gather_graph_topology(
        target_p,
        workspace_root,
        env.mise_detected,
        probe_tools,
        file_map,
        None if inventory_missing else measured_files,
    )
    all_gaps.extend(topo_gaps)

    dep_summary, dep_gaps = gather_dependencies(
        workspace_root,
        env.mise_detected,
        probe_tools,
        crate_ctx.crate_name,
    )
    all_gaps.extend(dep_gaps)

    public_api, api_gaps = gather_public_api(
        workspace_root,
        env.mise_detected,
        probe_tools,
        crate_ctx.crate_name,
    )
    all_gaps.extend(api_gaps)

    crap_risks, crap_gaps = gather_crap_risks(
        workspace_root, env.mise_detected, probe_tools, target_p
    )
    all_gaps.extend(crap_gaps)

    hotspots, hotspot_gaps = gather_hotspots(
        workspace_root, target_p, env.mise_detected, probe_tools
    )
    all_gaps.extend(hotspot_gaps)

    kimun_cycle_count, kimun_cycles, kimun_gaps = gather_kimun_graph(
        workspace_root, target_p, env.mise_detected, probe_tools
    )
    all_gaps.extend(kimun_gaps)
    score, score_grade, score_files, score_gaps = gather_kimun_score(
        workspace_root, target_p, env.mise_detected, probe_tools
    )
    all_gaps.extend(score_gaps)

    duplicate_deps = gather_duplicate_dependencies(
        workspace_root,
        env.mise_detected,
        probe_tools,
        crate_ctx.crate_name,
    )

    elevated_crap_count: int = sum(
        1
        for c in crap_risks
        if c.crap_score > CRAP_EVALUATION_THRESHOLDS["elevated"]
    )
    high_crap_count: int = sum(
        1
        for c in crap_risks
        if c.crap_score > CRAP_EVALUATION_THRESHOLDS["high"]
    )

    total_sloc = sum(f.sloc for f in measured_files)
    baseline_metrics = models.BaselineMetrics(
        total_sloc=total_sloc,
        total_comment_lines=sum(f.comment_lines for f in measured_files),
        total_doc_comments=sum(f.doc_comment_lines for f in measured_files),
        public_api_item_count=public_api.item_count,
        module_count=len(measured_files),
        cyclic_dependencies_count=len(dep_summary.cycles),
        elevated_crap_functions_count=elevated_crap_count,
        high_crap_functions_count=high_crap_count,
        maintainability_hotspots_count=len(hotspots),
        duplicate_dependencies_count=len(duplicate_deps),
        graph_nodes_count=graph_nodes,
        graph_edges_count=graph_edges,
        kimun_cycle_count=kimun_cycle_count,
        kimun_score=score,
        max_file_sloc=max((f.sloc for f in measured_files), default=0),
        unbounded_channels_count=sum(
            f.unbounded_channels for f in measured_files
        ),
        non_test_unwraps_count=sum(f.non_test_unwraps for f in measured_files),
    )

    return models.ArchitecturalBaselineReport(
        timestamp=datetime.datetime.now(datetime.UTC).isoformat(),
        target=models.TargetDescriptor(
            path=target_path_str,
            crate=crate_ctx.crate_name,
        ),
        baseline_metrics=baseline_metrics,
        files=measured_files,
        public_api=public_api,
        dependencies_summary=dep_summary,
        crap_risks=crap_risks[: COLLECTION_SAMPLE_LIMITS["crap"]],
        hotspots=hotspots[: COLLECTION_SAMPLE_LIMITS["hotspots"]],
        duplicate_dependencies=duplicate_deps,
        kimun_cycle_detail=kimun_cycles,
        score_model="cogcom" if score is not None else None,
        score_grade=score_grade,
        score_files_analyzed=score_files,
        crap_scope="target" if not crap_gaps else None,
        tool_versions={
            key: status.version
            for key, status in probe_tools.items()
            if status.version
        },
        gaps=all_gaps,
    )


def main() -> None:
    """Execute baseline metrics collection from command line."""
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(
            "Usage: measure.py <target_path> [output_file]",
            file=sys.stderr,
        )
        sys.exit(1)

    target_path: str = sys.argv[1]
    out_file: str | None = sys.argv[2] if len(sys.argv) > 2 else None
    env_context: models.EnvironmentContext = (
        environment.resolve_environment_context()
    )

    report: models.ArchitecturalBaselineReport = gather_metrics(
        target_path, env_context
    )
    io.output_report(report, out_file)


if __name__ == "__main__":
    main()
