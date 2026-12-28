"""Keep the script-free Claude plugin consistent with the local workflows."""
import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/agent-memory-os"


class PluginTests(unittest.TestCase):
    def component(self, folder, name):
        source = (PLUGIN / folder / f"{name}.md").read_text(encoding="utf-8")
        self.assertTrue(source.startswith("---\n"), name)
        metadata, body = source[4:].split("\n---\n", 1)
        fields = {}
        for line in metadata.splitlines():
            key, value = line.split(": ", 1)
            self.assertNotIn(key, fields, name)
            fields[key] = value
        self.assertTrue(fields["description"].strip(), name)
        self.assertTrue(body.strip(), name)
        return fields, body

    def test_explicit_commands_reference_bundled_components(self):
        expected = {
            "setup-memory": {"onboard"},
            "review-project": {"memory-review", "memory-audit", "memory-cross-review",
                               "behavior-reviewer", "memory-reviewer", "cross-reviewer"},
            "end-session": {"memory-handoff", "memory-sync", "memory-remember"},
        }
        self.assertEqual({p.stem for p in (PLUGIN / "commands").rglob("*.md")}, set(expected))
        for name, targets in expected.items():
            fields, body = self.component("commands", name)
            self.assertEqual(fields, {"description": fields["description"],
                                      "disable-model-invocation": "true"})
            self.assertIn("$ARGUMENTS", body)
            self.assertEqual(set(re.findall(r"agent-memory-os:([a-z-]+)", body)), targets)
            for target in targets:
                self.assertTrue((PLUGIN / "skills" / target / "SKILL.md").is_file()
                                or (PLUGIN / "agents" / f"{target}.md").is_file(), target)
            for folder in (ROOT, PLUGIN):
                self.assertIn(f"/agent-memory-os:{name}", (folder / "README.md").read_text(encoding="utf-8"))

    def test_specialists_have_only_file_read_and_search_tools(self):
        names = {"behavior-reviewer", "memory-reviewer", "cross-reviewer"}
        self.assertEqual({p.stem for p in (PLUGIN / "agents").rglob("*.md")}, names)
        for name in names:
            fields, body = self.component("agents", name)
            self.assertEqual(fields, {"name": name, "description": fields["description"],
                                      "tools": "Read, Glob, Grep"})
            self.assertIn("read-only", body)

    def test_marketplace_targets_the_packaged_skill_set(self):
        manifest = json.loads((PLUGIN / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        catalog = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        entry, = catalog["plugins"]
        self.assertEqual(entry["name"], manifest["name"])
        self.assertEqual((ROOT / entry["source"]).resolve(), PLUGIN)
        self.assertTrue((PLUGIN / manifest["icon"]).is_file())
        self.assertEqual((PLUGIN / "LICENSE").read_bytes(), (ROOT / "LICENSE").read_bytes())
        allowed = {".md", ".png", ".json"}
        for path in PLUGIN.rglob("*"):
            if path.is_file() and path.name != "LICENSE":
                self.assertIn(path.suffix, allowed, path)
        self.assertTrue((PLUGIN / "skills/onboard/SKILL.md").is_file())
        self.assertEqual(len(list((PLUGIN / "skills").glob("*/SKILL.md"))), 7)

    def test_directory_bundle_keeps_project_setup_separate(self):
        onboard = (PLUGIN / "skills/onboard/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Write only under `docs/memory/`", onboard)
        for doc in PLUGIN.rglob("*.md"):
            text = doc.read_text(encoding="utf-8").lower()
            for term in ("/plugin install", "claude.md", "agents.md"):
                self.assertNotIn(term, text, doc.name)

    def test_plugin_review_and_memory_skills_match_project_skills(self):
        copies = list((ROOT / "skills/memory-init/assets").glob("memory-*.md"))
        self.assertEqual(len(copies), 6)
        for original in copies:
            copy = PLUGIN / "skills" / original.stem / "SKILL.md"
            self.assertEqual(original.read_bytes(), copy.read_bytes(), original.name)
