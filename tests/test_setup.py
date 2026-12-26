"""Exercise the public CLI and the runner installed into a consumer project."""

import codecs
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


CLI = Path(__file__).resolve().parents[1] / "memory.py"
SKILLS = {"init", "sync", "audit", "review", "cross-review", "handoff", "remember"}


class SetupTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "sample project"
        self.root.mkdir()
        self.memory = self.root / "docs/memory"

    def cli(self, action, *options, stdin="", status=0, script=CLI):
        args = [sys.executable, "-I", "-B", "-X", "utf8", str(script), action]
        if action != "questions":
            args.append(str(self.root))
        result = subprocess.run(
            [*args, *options], cwd=self.root, input=stdin, encoding="utf-8",
            capture_output=True, timeout=30,
        )
        self.assertEqual(status, result.returncode, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def snapshot(self):
        return {
            p.relative_to(self.root): p.read_bytes() if p.is_file() else None
            for p in self.root.rglob("*")
        }

    def assert_skills(self, folder):
        files = list((self.root / folder / "skills").glob("memory-*/SKILL.md"))
        self.assertEqual({"memory-" + skill for skill in SKILLS}, {f.parent.name for f in files})
        for path in files:
            frontmatter = path.read_text(encoding="utf-8").split("---", 2)[1]
            self.assertIn("name: " + path.parent.name, frontmatter.splitlines())
            self.assertRegex(frontmatter, r"(?m)^description: \S")

    def test_interview_populates_the_correct_topics_and_installs_both_clients(self):
        topics = {
            "name": "agents/shared-context.md", "vision": "business/vision.md",
            "customers": "business/customers.md", "pricing": "business/pricing.md",
            "competitors": "business/competitors.md", "features": "product/features.md",
            "roadmap": "product/roadmap.md", "architecture": "architecture/overview.md",
            "constraints": "agents/shared-context.md",
        }
        questions = json.loads(self.cli("questions"))
        self.assertEqual(topics.keys(), questions.keys())
        answers = {key: f"Sample answer for {key}" for key in questions}
        answers["features"] = "A task-prioritization tool"
        self.cli("init", "--agent", "both", "--mode", "dual",
                 stdin="\n".join(answers.values()) + "\ny\n")
        for key, rel in topics.items():
            self.assertIn(answers[key], (self.memory / rel).read_text(encoding="utf-8"))
        self.assert_skills(".agents")
        self.assert_skills(".claude")
        self.assertIn("Mode: dual", (self.memory / "agents/workflow.md").read_text(encoding="utf-8"))
        self.cli("check", "--agent", "both")

    def test_bom_stdin_and_repeat_preserve_answers_edits_and_mode(self):
        data = "\ufeff" + json.dumps({"name": "Розклад", "pricing": "Перший місяць безкоштовний"},
                                     ensure_ascii=False)
        self.cli("init", "--answers", "-", "--yes", "--mode", "multi", stdin=data)
        self.assertIn("Розклад", (self.memory / "agents/shared-context.md").read_text(encoding="utf-8"))
        self.assertIn("Перший місяць", (self.memory / "business/pricing.md").read_text(encoding="utf-8"))
        self.assertIn("Mode: multi", (self.memory / "agents/workflow.md").read_text(encoding="utf-8"))
        with (self.memory / "product/roadmap.md").open("a", encoding="utf-8") as file:
            file.write("\nOwner edit after setup.\n")
        before = self.snapshot()
        self.cli("init", "--answers", "-", "--yes", stdin=data)
        self.assertEqual(before, self.snapshot())
        self.cli("init", "--yes")
        self.assertEqual(before, self.snapshot())

    def test_resume_interview_only_prompts_for_missing_topics(self):
        self.cli("init", "--blank", "--yes")
        price = self.memory / "business/pricing.md"
        features = self.memory / "product/features.md"
        price.write_bytes(b"Keep this edited price.")
        features.unlink()
        before = self.snapshot()
        output = self.cli("init", stdin="Invite only\ny\n")
        self.assertIn("[1/1] What can users do today?", output)
        self.assertIn(b"Invite only", features.read_bytes())
        after = self.snapshot()
        del after[features.relative_to(self.root)]
        self.assertEqual(before, after)
        self.cli("check")

    def test_preview_cancel_and_empty_check_have_no_side_effects(self):
        (self.root / "AGENTS.md").write_bytes(b"Keep existing guidance.")
        before = self.snapshot()
        preview = self.cli("init", "--dry-run")
        self.assertIn("docs/memory/INDEX.md", preview)
        self.assertEqual(before, self.snapshot())
        self.cli("init", "--blank", stdin="n\n")
        self.assertEqual(before, self.snapshot())
        self.cli("check", status=1)
        self.assertEqual(before, self.snapshot())

    def test_single_client_install_and_run_from_the_installed_bundle(self):
        for client, folder, entry, other, other_entry in (
            ("codex", ".agents", "AGENTS.md", ".claude", "CLAUDE.md"),
            ("claude", ".claude", "CLAUDE.md", ".agents", "AGENTS.md"),
        ):
            with self.subTest(client=client):
                self.root = self.root.parent / client
                self.root.mkdir()
                self.cli("install", "--agent", client, "--yes")
                installed = self.root / folder / "skills/memory-init/scripts/setup_memory.py"
                self.assertTrue(installed.is_file())
                self.assertFalse((self.root / entry).exists())
                self.assertFalse((self.root / "docs").exists())
                self.cli("init", "--agent", client, "--blank", "--yes", script=installed)
                self.assert_skills(folder)
                self.assertTrue((self.root / entry).is_file())
                self.assertFalse((self.root / other).exists())
                self.assertFalse((self.root / other_entry).exists())
                self.cli("check", "--agent", client, script=installed)
                missing = self.root / folder / "skills/memory-review/SKILL.md"
                missing.unlink()
                self.assertIn("memory-review", self.cli("check", "--agent", client, status=1))
                self.assertFalse(missing.exists())

    def test_preserves_instruction_bytes_and_routes_through_override_and_nested_claude(self):
        original = codecs.BOM_UTF8 + b"# Existing\r\n\r\nNo trailing newline"
        entries = [self.root / rel for rel in ("AGENTS.md", "AGENTS.override.md", ".claude/CLAUDE.md")]
        for entry in entries:
            entry.parent.mkdir(exist_ok=True)
            entry.write_bytes(original)
        self.cli("init", "--blank", "--yes")
        self.assertFalse((self.root / "CLAUDE.md").exists())
        for entry in entries:
            data = entry.read_bytes()
            self.assertTrue(data.startswith(original))
            self.assertNotIn(b"\n", data.replace(b"\r\n", b""))
            self.assertEqual(1, data.count(b"<!-- agent-memory-os:start"))
            self.assertIn(b"/memory-sync" if entry.name == "CLAUDE.md" else b"$memory-sync", data)
        for page in [*entries, *self.memory.rglob("*.md")]:
            links = re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf-8"))
            for link in links:
                target = (page.parent / link).resolve()
                self.assertTrue(target.is_relative_to(self.memory.resolve()), link)
                self.assertTrue(target.is_file(), f"{page.name} -> {link}")
        before = self.snapshot()
        self.cli("init", "--blank", "--yes")
        self.assertEqual(before, self.snapshot())

    def test_custom_skill_prevents_any_installation(self):
        user_skill = self.root / ".claude/skills/memory-remember/SKILL.md"
        user_skill.parent.mkdir(parents=True)
        user_skill.write_bytes(b"Local customization")
        before = self.snapshot()
        self.cli("init", "--blank", "--yes", status=2)
        self.assertEqual(before, self.snapshot())

    def test_incomplete_instruction_markers_prevent_writes(self):
        (self.root / "CLAUDE.md").write_bytes(b"Existing\n<!-- agent-memory-os:start v1 -->\n")
        before = self.snapshot()
        self.cli("init", "--blank", "--yes", status=2)
        self.assertEqual(before, self.snapshot())

    def test_credential_like_answer_is_rejected_without_echo(self):
        marker = "synthetic-value-for-test"
        data = json.dumps({"constraints": "api_key=" + marker})
        output = self.cli("init", "--answers", "-", "--yes", stdin=data, status=2)
        self.assertNotIn(marker, output)
        self.assertEqual({}, self.snapshot())


if __name__ == "__main__":
    unittest.main()
