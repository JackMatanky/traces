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


class SizeTests(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()
