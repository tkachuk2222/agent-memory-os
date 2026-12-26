"""Keep the script-free Claude plugin consistent with the local workflows."""
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/agent-memory-os"


class PluginTests(unittest.TestCase):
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
