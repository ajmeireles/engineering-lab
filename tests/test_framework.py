"""Deterministic positive and negative checks for the structure validator."""
import tempfile
import unittest
from pathlib import Path
from scripts.validate_framework import REQUIRED, validate

class FrameworkTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for name, markers in REQUIRED.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("\n".join(markers), encoding="utf-8")

    def test_complete_fixture(self):
        self.assertEqual(validate(self.root), [])

    def test_missing_file_fails(self):
        (self.root / "AGENTS.md").unlink()
        self.assertIn("Missing file: AGENTS.md", validate(self.root))

    def test_missing_marker_fails(self):
        (self.root / "CLAUDE.md").write_text("AGENTS.md", encoding="utf-8")
        self.assertIn("Missing marker in CLAUDE.md: HANDOVER.md", validate(self.root))

    def test_invalid_encoding_fails(self):
        (self.root / "GEMINI.md").write_bytes(b"\xff")
        self.assertTrue(any("Unreadable file: GEMINI.md" in e for e in validate(self.root)))

    def test_repository_structure(self):
        self.assertEqual(validate(Path(__file__).resolve().parents[1]), [])

if __name__ == "__main__":
    unittest.main()
