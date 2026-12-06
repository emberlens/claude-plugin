from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT.parent


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


class PluginFilesTest(unittest.TestCase):
    def test_plugin_json(self):
        data = load(ROOT / ".claude-plugin" / "plugin.json")
        self.assertEqual(data["name"], "emberlens")
        self.assertEqual(data["version"], "0.1.0")
        self.assertEqual(data["license"], "BSD-3-Clause")
        self.assertEqual(data["author"]["email"], "contact@emberlens.app")
        self.assertEqual(
            data["description"],
            "Train, grade and ship a custom image model that runs on the phone, with the Emberlens iPhone app and SDK.",
        )
        self.assertEqual(
            data["keywords"], ["emberlens", "on-device", "image model", "onnx", "dataset"]
        )
        self.assertEqual(data["homepage"], "https://emberlens.app/connector.html")

    def test_mcp_json(self):
        data = load(ROOT / ".mcp.json")
        server = data["mcpServers"]["emberlens"]
        self.assertEqual(server["type"], "http")
        self.assertEqual(server["url"], "https://mcp.emberlens.app/mcp")

    def test_marketplace_points_at_plugin(self):
        data = load(REPO / ".claude-plugin" / "marketplace.json")
        self.assertEqual(data["name"], "emberlens")
        self.assertEqual(data["owner"]["name"], "Emberlens")
        self.assertEqual(len(data["plugins"]), 1)
        entry = data["plugins"][0]
        self.assertEqual(entry["name"], "emberlens")
        folder = (REPO / entry["source"]).resolve()
        self.assertTrue((folder / ".claude-plugin" / "plugin.json").is_file())

    def test_readme_has_owner_steps(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("Owner steps (before submitting)", text)

    def test_no_large_files(self):
        for p in ROOT.rglob("*"):
            if p.is_file() and "__pycache__" not in p.parts:
                self.assertLessEqual(p.stat().st_size, 200 * 1024, str(p))


if __name__ == "__main__":
    unittest.main()
