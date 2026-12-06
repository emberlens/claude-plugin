from __future__ import annotations

import re
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPO = ROOT.parent
SKILL = ROOT / "skills" / "emberlens"
REFS = [
    "get-app.md", "check-and-train.md", "grading.md", "integrate-ios-swiftui.md",
    "integrate-android-kotlin.md", "integrate-flutter.md", "integrate-react-native.md",
    "errors.md", "estimate.md", "status-report.md",
]
INTEGRATIONS = [r for r in REFS if r.startswith("integrate-")]
TEMPLATES = REPO / "packages" / "emberlens_domain" / "lib" / "kit" / "templates"


DESCRIPTION = (
    "Train, grade and ship a custom image model that runs on the phone, from an Emberlens export. "
    "Use when the user has an Emberlens export zip or project file, wants to check or train a dataset from it "
    '(laptop or Google Colab), pastes an Emberlens "Model grade" line or report.json, wants to add an Emberlens '
    "model or app-ready kit to an iOS, Android, Flutter or React Native app, asks how fast a model runs on a phone, "
    "pastes an Emberlens status report, or hits an Emberlens app or SDK error."
)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def all_skill_files():
    return [SKILL / "SKILL.md"] + [SKILL / "references" / r for r in REFS]


def kit_functions() -> set:
    """Names of the public functions in the three kit templates."""
    names = set()
    for f in ("swift_template.dart", "kotlin_template.dart", "dart_template.dart"):
        for line in read(TEMPLATES / f).splitlines():
            if re.search(r"\b(?:private|fileprivate)\b", line):
                continue
            m = re.search(r"\b(?:func|fun)\s+(\w+)\s*\(", line) or re.search(r"Future<[^\n(]*>\s+(\w+)\s*\(", line)
            if m and not m.group(1).startswith("_"):
                names.add(m.group(1))
    return names


class SkillFilesTest(unittest.TestCase):
    def test_frontmatter(self):
        text = read(SKILL / "SKILL.md")
        m = re.match(r"---\nname: (.+)\ndescription: (.+)\n---\n", text)
        self.assertIsNotNone(m)
        self.assertEqual(m.group(1), "emberlens")
        self.assertEqual(m.group(2), DESCRIPTION)
        self.assertTrue(1 <= len(m.group(2)) <= 1024)

    def test_every_reference_exists_and_is_linked(self):
        skill = read(SKILL / "SKILL.md")
        for r in REFS:
            self.assertTrue((SKILL / "references" / r).is_file(), r)
            self.assertIn("references/" + r, skill)

    def test_sdk_setup_lines_exact(self):
        text = read(SKILL / "references" / "check-and-train.md")
        self.assertIn("python3 -m venv ~/.emberlens", text)
        self.assertIn("~/.emberlens/bin/pip install emberlens-sdk", text)

    def test_colab_url_exact(self):
        url = "https://colab.research.google.com/github/emberlens/sdk/blob/main/notebooks/train.ipynb"
        self.assertIn(url, read(SKILL / "references" / "check-and-train.md"))

    def test_sdk_commands_exist(self):
        parsers = set(re.findall(r'add_parser\("([\w-]+)"', read(REPO / "sdk/python/emberlens/cli.py")))
        found = 0
        for f in all_skill_files():
            for word in re.findall(r"~/\.emberlens/bin/emberlens\s+([\w-]+)", read(f)):
                found += 1
                self.assertIn(word, parsers, "%s: %s" % (f.name, word))
        self.assertGreater(found, 5)

    def test_commands_quote_export_path(self):
        for f in all_skill_files():
            for line in read(f).splitlines():
                if "~/.emberlens/bin/emberlens" not in line:
                    continue
                for tok in line.split()[1:]:
                    bare = re.search(r"EXPORT|\.zip$|\.json$|\.onnx$", tok) and not tok.startswith(("'", '"', "--"))
                    self.assertFalse(bare, "%s: unquoted path in: %s" % (f.name, line))

    def test_errors_cover_known_fixes(self):
        text = read(SKILL / "references" / "errors.md").lower()
        for trigger in [
            "python3: command not found", "No module named", "CUDA out of memory", "MPS backend out of memory",
            "FileNotFoundError", "This is not an Emberlens project file", "needs a newer version of Emberlens",
            "No Emberlens grade",
        ]:
            self.assertIn(trigger.lower(), text)

    def test_integration_calls_only_kit_functions(self):
        kit = kit_functions()
        for name in ("classify", "findAndName", "detect"):
            self.assertIn(name, kit)
        for r in INTEGRATIONS:
            text = read(SKILL / "references" / r)
            self.assertTrue(any(n in text for n in ("classify", "findAndName", "detect")), r)
            for call in re.findall(r"\b(?:model|EmberlensModel)\.(\w+)\(", text):
                self.assertIn(call, kit, "%s calls %s" % (r, call))

    def test_react_native_js_calls_defined_methods(self):
        text = read(SKILL / "references" / "integrate-react-native.md")
        defined = set(re.findall(r"@ReactMethod\s+fun\s+(\w+)", text))
        defined &= set(re.findall(r"RCT_EXTERN_METHOD\((\w+)", text))
        self.assertTrue(defined)
        called = set(re.findall(r"NativeModules\.EmberlensKit\.(\w+)\(", text))
        self.assertTrue(called)
        self.assertLessEqual(called, defined)

    def test_next_update_heading(self):
        text = read(SKILL / "SKILL.md")
        self.assertIn("## Needs the next app update", text)
        section = text.split("## Needs the next app update", 1)[1]
        for feature in ("app-ready kit", "Add photo notes", "Grade my model", "Get model from Drive"):
            self.assertIn(feature.lower(), section.lower())

    def test_estimate_has_no_invented_speed(self):
        rows = [l for l in read(SKILL / "references" / "estimate.md").splitlines() if l.startswith("|")]
        data = [r for r in rows[2:]]
        self.assertGreaterEqual(len(data), 2)
        for r in data:
            cells = [c.strip() for c in r.strip("|").split("|")]
            self.assertEqual(len(cells), 5, r)
            for cell in cells[3:]:
                ok = cell == "not measured yet" or (re.match(r"^\d", cell) and "measured" in cell)
                self.assertTrue(ok, "bad cell %r in %s" % (cell, r))

    def test_no_competitor_or_from_claude(self):
        for f in all_skill_files():
            text = read(f).lower()
            for bad in ("roboflow", "edge impulse", "from claude"):
                self.assertNotIn(bad, text, f.name)

    def test_no_project_settings_your_model_path(self):
        for f in all_skill_files():
            text = " ".join(read(f).split())
            self.assertNotIn("Project settings, then Your model", text, f.name)
            self.assertNotIn("Project settings, Your model", text, f.name)

    def test_premium_list_names_your_model_and_photo_notes(self):
        text = read(SKILL / "SKILL.md")
        line = [l for l in text.splitlines() if l.startswith("- Premium:")][0]
        self.assertIn("Your model", line)
        self.assertIn("photo notes", line)

    def test_errors_covers_old_sdk(self):
        self.assertIn("invalid choice: 'check'", read(SKILL / "references" / "errors.md"))


if __name__ == "__main__":
    unittest.main()
