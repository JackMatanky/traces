"""Contract tests for the source metrics and their report rows.

Run with `mise x tokei@15.0.0 -- uv run --with pydantic test_size.py`.
"""

import json
import pathlib
import shutil
import tempfile
import unittest
from unittest.mock import patch

import diff
import measure
from support import models, process, size


def unavailable(key: str) -> models.ToolProbeStatus:
    return models.ToolProbeStatus(available=False, command=key)


def write_lcov(root, files):
    content = "".join(f"SF:{(root / f).resolve()}\n" for f in files)
    (root / "lcov.info").write_text(content + "end_of_record\n")

class SizeTests(unittest.TestCase):
    def test_messrust_codesize_json_parses_to_hotspots(self):
        payload = {
            "version": "0.1.16",
            "files": [
                {
                    "file": "src/cli/error.rs",
                    "violations": [
                        {
                            "beginLine": 262,
                            "rule": "CyclomaticComplexity",
                            "description": "CC of 24",
                            "priority": 3,
                        },
                        {
                            "beginLine": 10,
                            "rule": "TooManyFunctions",
                            "description": "too many",
                            "priority": 1,
                        },
                    ],
                }
            ],
        }
        hotspots, error = measure.parse_messrust_codesize(json.dumps(payload))
        self.assertIsNone(error)
        self.assertEqual(len(hotspots), 2)
        self.assertEqual(hotspots[0].severity, "warning")
        self.assertEqual(hotspots[1].severity, "high")
        self.assertIn("src/cli/error.rs:262", hotspots[0].raw)

    def test_messrust_invalid_json_yields_error(self):
        hotspots, error = measure.parse_messrust_codesize("not json")
        self.assertEqual(hotspots, [])
        self.assertIsNotNone(error)

    def test_messrust_missing_files_array_yields_error(self):
        hotspots, error = measure.parse_messrust_codesize(
            json.dumps({"version": "0.1.16"})
        )
        self.assertEqual(hotspots, [])
        self.assertIsNotNone(error)

    def test_kimun_deps_json_parses_cycles(self):
        payload = {
            "cycle_count": 2,
            "cycles": [["a.rs", "b.rs"], ["c.rs", "d.rs", "e.rs"]],
            "files": [{"path": f"{name}.rs"} for name in "abcde"],
        }
        cycle_count, details, error = measure.parse_kimun_deps(
            json.dumps(payload)
        )
        self.assertIsNone(error)
        self.assertEqual(cycle_count, 2)
        self.assertEqual(details[1], "c.rs d.rs e.rs")

    def test_kimun_deps_invalid_json_yields_error(self):
        cycle_count, details, error = measure.parse_kimun_deps("[broken")
        self.assertIsNone(cycle_count)
        self.assertEqual(details, [])
        self.assertIsNotNone(error)

    def test_kimun_deps_bad_cycle_count_yields_error(self):
        cycle_count, _, error = measure.parse_kimun_deps(
            json.dumps({"files": [{"path": "a.rs"}], "cycle_count": True})
        )
        self.assertIsNone(cycle_count)
        self.assertIsNotNone(error)

    def test_kimun_empty_scan_and_mismatched_cycles_unmeasured(self):
        for files, count in (([], 0), ([{"path": "lib.rs"}], 1)):
            payload = {"files": files, "cycle_count": count, "cycles": []}
            self.assertIsNone(measure.parse_kimun_deps(json.dumps(payload))[0])

    def test_kimun_score_json_parses(self):
        root = pathlib.Path.cwd()
        status = models.ToolProbeStatus(available=True, command="kimun")
        payload = json.dumps(
            {
                "score": 88.77,
                "grade": "A-",
                "files_analyzed": 144,
                "dimensions": [],
            }
        )
        with patch.object(measure.prober, "execute_tool_command") as run:
            run.return_value = (0, payload, [])
            score, _grade, files, gaps = measure.gather_kimun_score(
                root, root, False, {"kimun": status}
            )
        self.assertEqual(score, 88.77)
        self.assertEqual(_grade, "A-")
        self.assertEqual(files, 144)
        self.assertEqual(gaps, [])
        self.assertIn("--model", run.call_args.args[1])

    def test_kimun_score_null_is_gap(self):
        root = pathlib.Path.cwd()
        status = models.ToolProbeStatus(available=True, command="kimun")
        payload = json.dumps(
            {"score": None, "grade": None, "files_analyzed": 0}
        )
        with patch.object(measure.prober, "execute_tool_command") as run:
            run.return_value = (0, payload, [])
            score, _grade, _files, gaps = measure.gather_kimun_score(
                root, root, False, {"kimun": status}
            )
        self.assertIsNone(score)
        self.assertEqual(len(gaps), 1)
        self.assertTrue(gaps[0].startswith(models.SCORE_GAP))

    def test_score_model_mismatch_blocks_delta(self):
        base = models.ArchitecturalBaselineReport.model_construct(
            tool_versions={"kimun": "0.53.0"},
            score_model="cogcom",
            target=models.TargetDescriptor.model_construct(
                crate="t", path="src"
            ),
        )
        final = models.ArchitecturalBaselineReport.model_construct(
            tool_versions={"kimun": "0.53.0"},
            score_model="legacy",
            target=models.TargetDescriptor.model_construct(
                crate="t", path="src"
            ),
        )
        spec = diff.ARCH_SCORE_SPEC
        reason = diff.deltas_incompatible(base, final, spec)
        self.assertIsNotNone(reason)
        assert reason is not None
        self.assertIn("model", reason)

    def test_messrust_findings_exit_is_not_a_gap(self):
        root = pathlib.Path.cwd()
        status = models.ToolProbeStatus(available=True, command="messrust")
        tools = {"messrust": status}
        violation = {
            "priority": 3,
            "beginLine": 1,
            "rule": "Rule",
            "description": "Finding",
        }
        report = json.dumps(
            {"files": [{"file": "src/lib.rs", "violations": [violation]}]}
        )
        with patch.object(measure.prober, "run_process") as run:
            run.return_value = process.ProcessExecutionResult(2, report, "")
            findings, gaps = measure.gather_hotspots(root, root, False, tools)
        self.assertEqual(len(findings), 1)
        self.assertEqual(gaps, [])

    def test_crap_rejects_unrelated_lcov(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            write_lcov(root, ["other.rs"])
            report = json.dumps(
                {
                    "diagnostics": {
                        "matched_files": 0,
                        "analyzed_files": 1,
                        "source_only": {"examples": ["lib.rs"]},
                    },
                    "entries": [
                        {
                            "file": "lib.rs",
                            "function": "uncovered_fn",
                            "line": 1,
                            "crap": 9.0,
                            "coverage": 100.0,
                        },
                    ],
                }
            )
            with patch.object(measure.prober, "execute_tool_command") as run:
                run.return_value = (0, report, [])
                risks, gaps = measure.gather_crap_risks(
                    root, False, {"cargo_crap": unavailable("cargo_crap")},
                    root,
                )
        self.assertEqual(risks, [])
        self.assertTrue(gaps[0].startswith(models.CRAP_GAP))

    def test_crap_partial_lcov_yields_gap(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory).resolve()
            write_lcov(root, ["covered.rs"])
            report = json.dumps(
                {
                    "diagnostics": {
                        "matched_files": 1,
                        "analyzed_files": 2,
                        "source_only": {"examples": ["uncovered.rs"]},
                    },
                    "entries": [
                        {
                            "file": "uncovered.rs",
                            "function": "b",
                            "line": 1,
                            "crap": 12.0,
                            "coverage": None,
                        }
                    ],
                }
            )
            with patch.object(measure.prober, "execute_tool_command") as run:
                run.return_value = (0, report, [])
                risks, gaps = measure.gather_crap_risks(
                    root, False, {"cargo_crap": unavailable("cargo_crap")},
                    root,
                )
        self.assertEqual(risks, [])
        self.assertTrue(gaps[0].startswith(models.CRAP_GAP))
        self.assertIn("uncovered.rs", gaps[0])

    def test_crap_null_coverage_excluded_with_full_inventory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory).resolve()
            write_lcov(root, ["covered.rs"])
            report = json.dumps(
                {
                    "diagnostics": {
                        "matched_files": 1,
                        "analyzed_files": 1,
                        "source_only": {"examples": []},
                    },
                    "entries": [
                        {
                            "file": "covered.rs",
                            "function": "a",
                            "line": 1,
                            "crap": 4.0,
                            "coverage": 100.0,
                        },
                        {
                            "file": "covered.rs",
                            "function": "b",
                            "line": 5,
                            "crap": 12.0,
                            "coverage": None,
                        },
                    ],
                }
            )
            with patch.object(measure.prober, "execute_tool_command") as run:
                run.return_value = (0, report, [])
                risks, gaps = measure.gather_crap_risks(
                    root, False, {"cargo_crap": unavailable("cargo_crap")},
                    root,
                )
        self.assertEqual(risks, [])
        self.assertEqual(len(gaps), 1)
        self.assertIn("1 functions lack coverage", gaps[0])

    def test_crap_out_of_scope_files_are_not_ranked(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory).resolve()
            write_lcov(root, ["crates/foo/lib.rs"])
            target = root / "crates" / "foo"
            target.mkdir(parents=True)
            report = json.dumps(
                {
                    "diagnostics": {
                        "matched_files": 2,
                        "analyzed_files": 2,
                        "source_only": {"examples": []},
                    },
                    "entries": [
                        {
                            "file": "crates/foo/lib.rs",
                            "function": "in_scope",
                            "line": 1,
                            "crap": 9.0,
                            "coverage": 100.0,
                        },
                        {
                            "file": "other.rs",
                            "function": "out_scope",
                            "line": 1,
                            "crap": 30.0,
                            "coverage": 100.0,
                        },
                    ],
                }
            )
            with patch.object(measure.prober, "execute_tool_command") as run:
                run.return_value = (0, report, [])
                risks, gaps = measure.gather_crap_risks(
                    root, False, {"cargo_crap": unavailable("cargo_crap")},
                    target,
                )
        self.assertEqual([risk.function for risk in risks], ["in_scope"])
        self.assertEqual(len(gaps), 1)
        self.assertIn("outside", gaps[0])

    def test_crap_excludes_policy_ignored_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory).resolve()
            write_lcov(root, ["other.rs"])
            report = json.dumps(
                {
                    "diagnostics": {
                        "matched_files": 2,
                        "analyzed_files": 3,
                        "source_only": {
                            "examples": ["src/cli/a.rs"],
                            "count": 1,
                        },
                    },
                    "entries": [
                        {
                            "file": "src/cli/a.rs",
                            "function": "cli_fn",
                            "line": 1,
                            "crap": 12.0,
                            "coverage": None,
                        },
                        {
                            "file": "other.rs",
                            "function": "other_fn",
                            "line": 1,
                            "crap": 9.0,
                            "coverage": 0.0,
                        },
                    ],
                }
            )
            with (
                patch.object(measure.prober, "execute_tool_command") as run,
                patch.dict(
                    measure.os.environ,
                    {"COVERAGE_IGNORE_REGEX": "src/cli(/|$)"},
                ),
            ):
                run.return_value = (0, report, [])
                risks, gaps = measure.gather_crap_risks(
                    root,
                    False,
                    {"cargo_crap": unavailable("cargo_crap")},
                    root,
                )
        self.assertEqual(
            [risk.function for risk in risks], ["other_fn"]
        )
        joined = " ".join(gaps)
        self.assertNotIn("other.rs", joined)
        self.assertNotIn("src/cli/a.rs", joined)
        self.assertNotIn("cli_fn", joined)
        self.assertNotIn("lack coverage data", joined)

    def test_crap_scope_record_written_for_diff_guard(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory).resolve()
            write_lcov(root, ["lib.rs"])
            report = json.dumps(
                {
                    "diagnostics": {
                        "matched_files": 1,
                        "analyzed_files": 1,
                        "source_only": {"examples": []},
                    },
                    "entries": [
                        {
                            "file": "lib.rs",
                            "function": "a",
                            "line": 1,
                            "crap": 9.0,
                            "coverage": 100.0,
                        }
                    ],
                }
            )
            with patch.object(measure.prober, "execute_tool_command") as run:
                run.return_value = (0, report, [])
                risks, gaps = measure.gather_crap_risks(
                    root, False, {"cargo_crap": unavailable("cargo_crap")},
                    root,
                )
        self.assertEqual(gaps, [])
        self.assertEqual([risk.function for risk in risks], ["a"])
        self.assertEqual(risks[0].crap_score, 9.0)

    def test_diff_suppresses_incompatible_deltas(self):
        def report(
            tool_versions: dict[str, str],
            crap_scope: str | None,
            crap_count: int,
        ) -> models.ArchitecturalBaselineReport:
            metrics = models.BaselineMetrics.model_construct(
                total_sloc=20,
                total_comment_lines=0,
                total_doc_comments=0,
                public_api_item_count=0,
                module_count=1,
                cyclic_dependencies_count=0,
                elevated_crap_functions_count=crap_count,
                high_crap_functions_count=0,
                maintainability_hotspots_count=0,
                duplicate_dependencies_count=0,
                graph_nodes_count=10,
                graph_edges_count=0,
                kimun_cycle_count=0,
                max_file_sloc=20,
                unbounded_channels_count=0,
                non_test_unwraps_count=0,
            )
            return models.ArchitecturalBaselineReport.model_construct(
                baseline_metrics=metrics,
                tool_versions=tool_versions,
                crap_scope=crap_scope,
                target=models.TargetDescriptor(path="src", crate="workspace"),
                gaps=[],
            )

        old = report({"cargo_crap": "0.7.0"}, "target", 2)
        new_crap = report({"cargo_crap": "0.8.0"}, "target", 5)
        new_scope = report({"cargo_crap": "0.7.0"}, "workspace-wide", 5)
        legacy = report({}, None, 5)

        crap_spec = next(
            spec
            for spec in diff.DIFF_METRIC_SCHEMA
            if spec.attribute_name == "elevated_crap_functions_count"
        )
        sloc_spec = next(
            spec
            for spec in diff.DIFF_METRIC_SCHEMA
            if spec.attribute_name == "total_sloc"
        )

        table = diff.generate_diff_table(old, new_crap)
        crap_row = diff.format_markdown_diff_row(
            crap_spec,
            old.baseline_metrics,
            new_crap.baseline_metrics,
            incompatible=diff.deltas_incompatible(
                old, new_crap, crap_spec
            ),
        )
        sloc_row = diff.format_markdown_diff_row(
            sloc_spec,
            old.baseline_metrics,
            new_crap.baseline_metrics,
            incompatible=diff.deltas_incompatible(
                old, new_crap, sloc_spec
            ),
        )
        self.assertIn("incompatible", crap_row)
        self.assertNotIn("incompatible", sloc_row)
        self.assertIn("cargo-crap", table)

        for final in (new_scope, legacy):
            row = diff.format_markdown_diff_row(
                crap_spec,
                old.baseline_metrics,
                final.baseline_metrics,
                incompatible=diff.deltas_incompatible(
                    old, final, crap_spec
                ),
            )
            self.assertIn("incompatible", row)

    def test_startup_failure_is_not_no_matches(self):
        with patch.object(
            process.subprocess, "Popen", side_effect=OSError("exec format")
        ):
            result = process.run_process(["rg"])
        self.assertEqual(result.exit_code, 126)
        self.assertIn("exec format", result.stderr)

    def test_missing_inventory_marks_graph_fallback_unmeasured(self):
        root = pathlib.Path.cwd()
        tools = {key: unavailable(key) for key in ("codegraph", "rustgraph")}
        _, _, gaps = measure.gather_graph_topology(
            root, root, False, tools, {}, None
        )
        spec = next(
            spec
            for spec in diff.DIFF_METRIC_SCHEMA
            if spec.attribute_name == "graph_nodes_count"
        )
        metric = models.BaselineMetrics.model_construct(graph_nodes_count=0)
        self.assertIn(
            "| 0 | not measured | N/A |",
            diff.format_markdown_diff_row(
                spec, metric, metric, final_gaps=gaps
            ),
        )
        _, _, empty_gaps = measure.gather_graph_topology(
            root, root, False, tools, {}, []
        )
        self.assertIn(
            "| 0 | 0 | 0 |",
            diff.format_markdown_diff_row(
                spec, metric, metric, final_gaps=empty_gaps
            ),
        )

    def test_comparison_flags_comment_loss_when_doc_lines_do_not_change(self):
        def report(
            comments: int, sloc: int = 20, gaps: list[str] | None = None
        ) -> models.ArchitecturalBaselineReport:
            metrics = models.BaselineMetrics.model_construct(
                total_sloc=sloc,
                total_doc_comments=0,
                total_comment_lines=comments,
                public_api_item_count=0,
                cyclic_dependencies_count=0,
                elevated_crap_functions_count=0,
                high_crap_functions_count=0,
                maintainability_hotspots_count=0,
                duplicate_dependencies_count=0,
                graph_edges_count=0,
            )
            return models.ArchitecturalBaselineReport.model_construct(
                baseline_metrics=metrics, gaps=gaps or []
            )

        comparison = diff.generate_diff_table(report(4), report(2))
        self.assertIn("| Total Comment Lines | 4 | 2 | -2", comparison)
        self.assertIn("Review comment preservation", comparison)
        self.assertIn(
            "Review comment preservation",
            diff.generate_diff_table(report(4), report(4, sloc=40)),
        )
        for final in (report(4), report(0, gaps=[size.TOKEI_GAP])):
            self.assertNotIn(
                "Review comment preservation",
                diff.generate_diff_table(report(2), final),
            )

    @unittest.skipUnless(
        shutil.which("tokei") and shutil.which("rg"), "requires tokei and rg"
    )
    def test_hidden_files_block_docs_and_nonoverlapping_matches(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory).resolve()
            (root / ".a.rs").write_text("///unbounded_channel(\nfn a() {}\n")
            (root / "block.rs").write_text("/** API docs */\nfn b() {}\n")
            (root / ".hidden").mkdir()
            (root / ".hidden" / "excluded.rs").write_text("fn excluded() {}\n")
            statuses = {
                key: size.prober.probe_tool_capability(key, root, False)
                for key in ("tokei", "rg")
            }
            files, gaps = size.measure_source(root, root, False, statuses)
        self.assertEqual(gaps, [])
        self.assertEqual(
            [pathlib.Path(f.path).name for f in files], [".a.rs", "block.rs"]
        )
        self.assertEqual(
            (files[0].doc_comment_lines, files[0].unbounded_channels), (1, 1)
        )
        self.assertEqual(
            (files[1].doc_comment_lines, files[1].comment_lines), (0, 1)
        )

    def test_invalid_inventory_is_not_a_partial_measurement(self):
        payload = {
            "Rust": {
                "reports": [
                    {"name": "valid.rs", "stats": {"code": 1, "comments": 0}},
                    {
                        "name": "invalid.rs",
                        "stats": {"code": -1, "comments": 0},
                    },
                ]
            }
        }
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory).resolve()
            with patch.object(
                size.prober,
                "execute_tool_command",
                return_value=(0, json.dumps(payload), []),
            ):
                files, gaps = size.measure_source(
                    root,
                    root,
                    False,
                    {"tokei": unavailable("tokei"), "rg": unavailable("rg")},
                )
        self.assertEqual(files, [])
        self.assertTrue(gaps[0].startswith(f"{size.TOKEI_GAP} invalid output:"))

    def test_empty_scan_is_a_gap_not_a_success(self):
        payload = {"Total": {"code": 0}}
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory).resolve()
            with patch.object(
                size.prober,
                "execute_tool_command",
                return_value=(0, json.dumps(payload), []),
            ):
                files, gaps = size.measure_source(
                    root,
                    root,
                    False,
                    {"tokei": unavailable("tokei"), "rg": unavailable("rg")},
                )
        self.assertEqual(files, [])
        self.assertTrue(
            gaps[0].startswith(
                f"{size.TOKEI_GAP} invalid output: no files scanned"
            )
        )

    @unittest.skipUnless(
        shutil.which("tokei") and shutil.which("rg"), "requires tokei and rg"
    )
    def test_real_tools_share_inventory_and_count_matches(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory).resolve()
            source = root / "source with spaces.rs"
            source.write_text(
                "//! Docs with Rust examples.\n//!\n//! ```rust\n"
                "//! let x = 1;\n//! ```\n"
                "//// Not a doc comment.\n"
                'fn main() { a.unwrap(); b.expect("reason"); '
                "mpsc::channel(); }\n"
                "#[cfg(test)]\n"
                "mod tests { fn f() { panic!(); unbounded_channel(); } }\n",
                encoding="utf-8",
            )
            (root / "target").mkdir()
            (root / "target" / "generated.rs").write_text("fn generated() {}\n")
            (root / ".gitignore").write_text("*.rs\n")
            (root / "plain.rs").write_text("fn plain() {}\n")
            statuses = {
                key: size.prober.probe_tool_capability(key, root, False)
                for key in ("tokei", "rg")
            }
            files, gaps = size.measure_source(root, root, False, statuses)
            self.assertEqual(gaps, [])
            self.assertEqual(
                [pathlib.Path(file.path).name for file in files],
                ["plain.rs", source.name],
            )
            self.assertEqual(files[0].doc_comment_lines, 0)
            measured = files[1]
            self.assertEqual(measured.doc_comment_lines, 5)
            self.assertEqual(measured.non_test_unwraps, 2)
            self.assertEqual(measured.unbounded_channels, 2)
            self.assertEqual(measured.sloc, 3)
            self.assertEqual(measured.comment_lines, 6)
            self.assertEqual(
                size.measure_source(source, root, False, statuses),
                ([measured], []),
            )

    def test_unavailable_ripgrep_preserves_size(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory).resolve()
            (root / "file.rs").write_text("fn a() {}\n", encoding="utf-8")
            payload = {
                "Rust": {
                    "reports": [
                        {
                            "name": "file.rs",
                            "stats": {"code": 3, "comments": 4},
                        },
                    ]
                }
            }
            results = [
                (0, json.dumps(payload), []),
                (127, "", ["rg not available"]),
            ]
            with patch.object(
                size.prober, "execute_tool_command", side_effect=results
            ):
                files, gaps = size.measure_source(
                    root,
                    root,
                    False,
                    {"tokei": unavailable("tokei"), "rg": unavailable("rg")},
                )
        self.assertEqual((files[0].sloc, files[0].comment_lines), (3, 4))
        self.assertEqual(
            (files[0].doc_comment_lines, files[0].non_test_unwraps), (0, 0)
        )
        self.assertTrue(gaps[0].startswith(size.RG_GAP))

    def test_doc_zero_is_not_an_implementation_comment_count(self):
        metric = models.BaselineMetrics.model_construct(
            total_doc_comments=0, total_comment_lines=6
        )
        spec = next(
            spec
            for spec in diff.DIFF_METRIC_SCHEMA
            if spec.attribute_name == "total_doc_comments"
        )
        self.assertIn(
            "| 0 | 0 | 0 |", diff.format_markdown_diff_row(spec, metric, metric)
        )
        for gap in (size.RG_GAP, size.TOKEI_GAP):
            with self.subTest(gap=gap):
                row = diff.format_markdown_diff_row(
                    spec, metric, metric, final_gaps=[gap]
                )
                self.assertIn("| 0 | not measured | N/A |", row)
        legacy = models.BaselineMetrics.model_construct(total_comment_lines=6)
        self.assertIn(
            "| not measured | 0 | N/A |",
            diff.format_markdown_diff_row(spec, legacy, metric),
        )
    def test_scoreboard_includes_score_column(self):
        base = models.ArchitecturalBaselineReport.model_construct(
            baseline_metrics=models.BaselineMetrics.model_construct(
                total_sloc=100,
                total_doc_comments=10,
                elevated_crap_functions_count=2,
                public_api_item_count=5,
                graph_edges_count=6,
                kimun_score=88.7,
            ),
            gaps=[],
        )
        missing = models.ArchitecturalBaselineReport.model_construct(
            baseline_metrics=models.BaselineMetrics.model_construct(
                total_sloc=100,
                total_doc_comments=10,
                elevated_crap_functions_count=2,
                public_api_item_count=5,
                graph_edges_count=6,
            ),
            gaps=[models.SCORE_GAP + " invalid"],
        )
        table = diff.generate_scoreboard_table([("t1", base), ("t2", missing)])
        self.assertIn("SLoC | Doc Comments | CRAP > 8.0 | Score |", table)
        self.assertIn("| Score |", table)
        self.assertIn("| t1 | 100 | 10 | 2 | 88.7 |", table)
        self.assertIn("| t2 | 100 | 10 | 2 | not measured |", table)


if __name__ == "__main__":
    unittest.main()
