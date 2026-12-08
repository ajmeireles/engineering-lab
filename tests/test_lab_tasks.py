"""Issue #6: deterministic unit and subprocess contract tests (T01-T14)."""
import itertools
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from lab_tasks.__main__ import MAX_BYTES, _read_input
from lab_tasks.core import (
    MAX_DEPTH, TaskValidationError, format_summary, parse_and_validate_items, summarize_items,
)

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = [{"id": "T-001", "status": "todo"}, {"id": "T-002", "status": "done"},
           {"id": "T-003", "status": "done"}]
EXPECTED = b'{"total":3,"todo":1,"in_progress":0,"done":2}\n'


def render(raw):
    return format_summary(summarize_items(parse_and_validate_items(raw)))


class TaskCoreTests(unittest.TestCase):
    def assert_category(self, raw, category):
        with self.assertRaises(TaskValidationError) as caught:
            parse_and_validate_items(raw)
        self.assertEqual(caught.exception.category, category)

    def test_t01_example(self):
        self.assertEqual(render(json.dumps(EXAMPLE)).encode(), EXPECTED)

    def test_t02_empty(self):
        self.assertEqual(render("[]"), '{"total":0,"todo":0,"in_progress":0,"done":0}\n')

    def test_t03_all_statuses(self):
        data = [{"id": str(i), "status": s} for i, s in enumerate(("todo", "in_progress", "done"))]
        self.assertEqual(render(json.dumps(data)), '{"total":3,"todo":1,"in_progress":1,"done":1}\n')

    def test_t04_permutations(self):
        for items in itertools.permutations(EXAMPLE):
            with self.subTest(items=items):
                self.assertEqual(render(json.dumps(items)).encode(), EXPECTED)

    def test_t06_duplicate_ids(self):
        self.assert_category(json.dumps([EXAMPLE[0], EXAMPLE[0]]), "schema_error")

    def test_t07_status_values_and_types(self):
        for status in ("blocked", "DONE", "", 1, True, None, [], {}):
            with self.subTest(status=status):
                self.assert_category(json.dumps([{"id": "x", "status": status}]), "schema_error")

    def test_t08_fields(self):
        for item in ({"id": "x"}, {"status": "todo"}, {"id": "x", "status": "todo", "extra": 1}):
            with self.subTest(item=item):
                self.assert_category(json.dumps([item]), "schema_error")

    def test_t09_top_and_item_types(self):
        for data in ({}, "x", None, 1, True, ["x"], [None], [1], [[]], [True]):
            with self.subTest(data=data):
                self.assert_category(json.dumps(data), "schema_error")

    def test_t10_ids_and_surrogates(self):
        for ident in ("", " x", "x ", "\t", "x\u00a0", "\ud800", 1, True, None, [], {}):
            with self.subTest(ident=ident):
                self.assert_category(json.dumps([{"id": ident, "status": "todo"}]), "schema_error")

    def test_t10_unicode_exact_equality(self):
        data = [{"id": ident, "status": "todo"} for ident in ("café", "cafe\u0301", "🧪")]
        self.assertEqual(summarize_items(parse_and_validate_items(json.dumps(data)))["todo"], 3)

    def test_t11_nesting_and_quoted_delimiters(self):
        ident = '"' + '[' * 100 + '\\' + ']' * 100
        self.assertEqual(render(json.dumps([{"id": ident, "status": "todo"}])),
                         '{"total":1,"todo":1,"in_progress":0,"done":0}\n')
        self.assert_category("[" * MAX_DEPTH + "]" * MAX_DEPTH, "schema_error")
        self.assert_category("[" * (MAX_DEPTH + 1) + "]" * (MAX_DEPTH + 1), "json_syntax_error")
        with patch("lab_tasks.core.json.loads", side_effect=RecursionError):
            self.assert_category("[]", "json_syntax_error")

    def test_t11_strict_json(self):
        for raw in ("{bad", "", "  ", "[NaN]", "[Infinity]", "[-Infinity]",
                    '[{"id":"x","status":"todo","status":"done"}]',
                    '[{"id":"x","id":"y","status":"todo"}]', "[" * 2000 + "]" * 2000):
            with self.subTest(raw=raw[:60]):
                self.assert_category(raw, "json_syntax_error")
        self.assert_category("\ufeff[]", "encoding_error")


class TaskCLITests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def cli(self, *args, env=None):
        return subprocess.run([sys.executable, "-m", "lab_tasks", *map(str, args)],
                              cwd=ROOT, capture_output=True, timeout=10, env=env)

    def input_file(self, data):
        path = self.root / "synthetic.json"
        path.write_bytes(data)
        return path

    def assert_success(self, result, expected=EXPECTED):
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, expected, b""))

    def assert_failure(self, result, category, code=1):
        self.assertEqual(result.returncode, code)
        self.assertEqual(result.stdout, b"")
        self.assertTrue(result.stderr.startswith(f"Error [{category}]: ".encode()), result.stderr)
        self.assertTrue(result.stderr.endswith(b"\n"))
        self.assertEqual(result.stderr.count(b"\n"), 1)
        self.assertNotIn(os.fsencode(str(self.root)), result.stderr)
        self.assertNotIn(b"PRIVATE_SENTINEL", result.stderr)

    def test_t05_repeated_and_permuted_cli(self):
        for items in itertools.permutations(EXAMPLE):
            path = self.input_file(json.dumps(items).encode())
            self.assert_success(self.cli(path))
            self.assert_success(self.cli(path))

    def test_t11_encoding_json_and_recursion_cli(self):
        for data, category in ((b"\xff", "encoding_error"), (b"\xef\xbb\xbf[]", "encoding_error"),
                               (b"{bad", "json_syntax_error"), (b"[NaN]", "json_syntax_error"),
                               (b'[ {"id":"x","id":"y","status":"todo"} ]', "json_syntax_error"),
                               (b"[" * 2000 + b"]" * 2000, "json_syntax_error")):
            with self.subTest(category=category, data=data[:40]):
                self.assert_failure(self.cli(self.input_file(data)), category)

    def test_t12_missing_directory_and_read_denied(self):
        self.assert_failure(self.cli(self.root / "missing.json"), "io_error")
        self.assert_failure(self.cli(self.root), "io_error")
        path = self.input_file(b"[]")
        # Portable deterministic permission-error simulation, including root CI.
        with patch("builtins.open", side_effect=PermissionError("PRIVATE_SENTINEL")):
            with self.assertRaises(TaskValidationError) as caught:
                _read_input(path)
            self.assertEqual(caught.exception.category, "io_error")
            self.assertNotIn("PRIVATE_SENTINEL", str(caught.exception))

    @unittest.skipUnless(hasattr(os, "mkfifo"), "FIFO not available")
    def test_t12_fifo_rejected(self):
        path = self.root / "fifo"
        os.mkfifo(path)
        self.assert_failure(self.cli(path), "io_error")

    def test_t12_size_boundary(self):
        self.assert_success(self.cli(self.input_file(b"[]" + b" " * (MAX_BYTES - 2))),
                            b'{"total":0,"todo":0,"in_progress":0,"done":0}\n')
        self.assert_failure(self.cli(self.input_file(b"[]" + b" " * (MAX_BYTES - 1))), "io_error")

    def test_t13_example_and_empty_cli(self):
        self.assert_success(self.cli(ROOT / "examples/task_items.json"))
        self.assert_success(self.cli(self.input_file(b"[]")), b'{"total":0,"todo":0,"in_progress":0,"done":0}\n')

    def test_t13_explicit_utf8(self):
        env = dict(os.environ, PYTHONIOENCODING="utf-16")
        self.assert_success(self.cli(ROOT / "examples/task_items.json", env=env))
        self.assert_failure(self.cli(env=env), "usage_error", 2)

    def test_t14_usage(self):
        for args in ((), ("--unknown",), ("--help",), ("-",), ("",), ("a", "b")):
            with self.subTest(args=args):
                self.assert_failure(self.cli(*args), "usage_error", 2)

    def test_t14_no_partial_output_or_input_echo(self):
        for data in ([EXAMPLE[0], {"id": "PRIVATE_SENTINEL", "status": "unknown"}],
                     [EXAMPLE[0], EXAMPLE[0]], [{"id": "x", "status": []}],
                     [{"id": "\ud800", "status": "todo"}]):
            with self.subTest(data=data):
                self.assert_failure(self.cli(self.input_file(json.dumps(data).encode())), "schema_error")


if __name__ == "__main__":
    unittest.main()
