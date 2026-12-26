import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "skills/memory-init/scripts/setup_memory.py"


def snapshot(folder):
    """Include empty directories and link targets so partial installs are visible."""
    return {
        p.relative_to(folder): p.readlink() if p.is_symlink() else p.read_bytes() if p.is_file() else None
        for p in folder.rglob("*")
    }


class SafetyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.project = self.folder / "project"
        self.project.mkdir()
        self.instructions = self.project / "AGENTS.md"

    def cli(self, action, *options, stdin="", expected=0):
        result = subprocess.run(
            [sys.executable, "-I", "-B", "-X", "utf8", str(SCRIPT), action,
             str(self.project), "--agent", "both", *options],
            input=stdin, encoding="utf-8", capture_output=True, timeout=30,
        )
        self.assertEqual(expected, result.returncode, result.stdout + result.stderr)

    def assert_preflight_rejects(self):
        before = snapshot(self.folder)
        for flag in ("--dry-run", "--yes"):
            with self.subTest(flag=flag):
                self.cli("init", "--blank", flag, expected=2)
                self.assertEqual(before, snapshot(self.folder))

    def test_hardlinked_instructions(self):
        other = self.folder / "original.md"
        other.write_bytes(b"Shared instructions")
        try:
            os.link(other, self.instructions)
        except OSError as exc:
            if getattr(exc, "winerror", None) in (5, 1314):
                self.skipTest("Windows does not grant hardlink creation")
            raise
        self.assert_preflight_rejects()
        self.assertTrue(other.samefile(self.instructions))

    def test_symlinked_directory(self):
        external = self.folder / "external"
        external.mkdir()
        try:
            (self.project / "docs").symlink_to(external, target_is_directory=True)
        except OSError as exc:
            if getattr(exc, "winerror", None) == 1314:
                self.skipTest("Windows does not grant symlink creation")
            raise
        self.assert_preflight_rejects()

    def test_read_only_instructions(self):
        self.instructions.write_bytes(b"Keep read-only")
        self.instructions.chmod(stat.S_IREAD)
        self.addCleanup(self.instructions.chmod, stat.S_IREAD | stat.S_IWRITE)
        self.assert_preflight_rejects()

    def test_unrelated_memory_index(self):
        index = self.project / "docs/memory/INDEX.md"
        index.parent.mkdir(parents=True)
        index.write_bytes(b"# Memory allocation in the runtime")
        self.assert_preflight_rejects()

    def test_bootstrap_would_exceed_codex_byte_budget(self):
        self.instructions.write_bytes(("é" * 16380).encode("utf-8"))
        self.assert_preflight_rejects()

    def test_interrupted_replacement_preserves_original_and_removes_temp_file(self):
        with patch.object(sys, "path", [str(SCRIPT.parent), *sys.path]), patch.object(sys, "dont_write_bytecode", True):
            import setup_memory

        self.instructions.write_bytes(b"Keep me")
        before = snapshot(self.project)
        change = setup_memory.Change("AGENTS.md", b"Keep me", b"Keep me\nNew instructions")
        with patch("os.replace", side_effect=OSError("interrupted")), self.assertRaisesRegex(OSError, "interrupted"):
            setup_memory.write_change(self.project, change)
        self.assertEqual(before, snapshot(self.project))

    def test_answers_recover_missing_page_and_preserve_edits(self):
        options = ("--answers", "-", "--yes")
        answers = '{"customers":"Clinics","features":"Invite-only signup"}'
        self.cli("init", *options, stdin=answers)
        memory = self.project / "docs/memory"
        customers = memory / "business/customers.md"
        customers.write_bytes(customers.read_bytes() + b"\nReviewed by owner.\n")
        features = memory / "product/features.md"
        self.assertIn(b"Invite-only signup", features.read_bytes())
        before = snapshot(self.project)
        features.unlink()
        self.cli("check", expected=1)
        self.cli("init", *options, stdin=answers)
        self.cli("check")
        self.assertEqual(before, snapshot(self.project))


if __name__ == "__main__":
    unittest.main()
