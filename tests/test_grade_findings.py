from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "skills" / "emberlens" / "scripts" / "grade_findings.py"
CASES = json.loads((HERE / "fixtures" / "grade_cases.json").read_text())["cases"]


def load():
    spec = importlib.util.spec_from_file_location("grade_findings", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


gf = load()


def label(name, **extra):
    d = {"label": name, "classes": [name], "n": 20, "score": 0.9, "precision": 0.9, "weak": False}
    d.update(extra)
    return d


def grade(**extra):
    d = {
        "grade_version": 1, "kind": "detector", "unit": "box", "min_n": 10, "photo_notes": True,
        "overall": {"n": 60, "score": 0.8},
        "labels": [label("ripe"), label("over"), label("raw")],
        "mixed_up": [], "slices": [], "label_slices": [],
    }
    d.update(extra)
    return d


DIM = {"label": "ripe", "by": "light", "value": "dim", "n": 12, "score": 0.5, "weak": True}
DIM_TIP = "Model misses it in dim light: take more there"


def recipe(*classes):
    return {"classes": [dict(c) for c in classes]}


class GradeFindingsTest(unittest.TestCase):
    def test_text_matches_connector_for_every_case(self):
        self.assertGreaterEqual(len(CASES), 10)
        for case in CASES:
            with self.subTest(case["name"]):
                self.assertEqual(gf.render_text(case["grade"]), case["text"])

    def test_reads_grade_from_pasted_text(self):
        line = json.dumps(CASES[0]["grade"], separators=(",", ":"))
        for text in (line,
                     "Model grade (numbers and label names only). To find weak labels, paste ...\n" + line,
                     "Grade for Claude:\n" + line + "\n",
                     json.dumps({"test_accuracy": 0.9, "grade": CASES[0]["grade"]})):
            self.assertEqual(gf.find_grade(text), CASES[0]["grade"])

    def test_reads_grade_from_pretty_report_and_surrounding_prose(self):
        g = CASES[1]["grade"]
        self.assertEqual(gf.find_grade(json.dumps({"grade": g}, indent=2)), g)
        self.assertEqual(gf.find_grade("here: " + json.dumps(g) + " thanks"), g)

    def test_no_grade_gives_plain_error(self):
        for text in ("Traceback (most recent call last): ...", '{"a": 1}', ""):
            with self.assertRaisesRegex(ValueError, "No Emberlens grade"):
                gf.find_grade(text)

    def test_premium_gate_without_photo_notes(self):
        text = gf.render_text(grade(photo_notes=False, label_slices=[DIM]))
        self.assertTrue(text.startswith("Grade my model is part of Emberlens Premium."))

    def test_tip_changes_merge_and_cap_at_3(self):
        g = grade(label_slices=[DIM, dict(DIM, by="size", value="small")])
        r = recipe({"name": "Ripe", "tips": ["Old one", DIM_TIP, "Old two"]}, {"name": "Over"})
        self.assertEqual(gf.tip_changes(r, g), [{
            "kind": "set_tips", "label": "Ripe",
            "tips": [DIM_TIP, "Model misses small ones: take some from farther away", "Old one"],
        }])

    def test_tip_changes_skip_other_and_retired(self):
        g = grade(label_slices=[dict(DIM, label="other"), DIM], labels=[label("other"), label("ripe")])
        r = recipe({"name": "other"}, {"name": "Ripe", "retired": True})
        self.assertEqual(gf.tip_changes(r, g), [])

    def test_tip_changes_map_joined_labels_to_classes(self):
        g = grade(labels=[label("ripe", classes=["Mango"])], label_slices=[DIM])
        r = recipe({"name": "mango"}, {"name": "Ripe"})
        self.assertEqual(gf.tip_changes(r, g), [{"kind": "set_tips", "label": "mango", "tips": [DIM_TIP]}])

    def test_empty_classes_means_label_name(self):
        g = grade(labels=[label("ripe", classes=[])], label_slices=[DIM])
        self.assertEqual(gf.tip_changes(recipe({"name": "RIPE"}), g)[0]["label"], "RIPE")

    def test_long_mixed_tip_falls_back(self):
        g = grade(mixed_up=[{"label": "raw", "taken_for": "x" * 70, "count": 3, "share": 0.15}])
        r = recipe({"name": "raw"})
        self.assertEqual(gf.tip_changes(r, g)[0]["tips"],
                         ["Often taken for another label: show what sets it apart"])
        g = grade(mixed_up=[{"label": "raw", "taken_for": "over", "count": 3, "share": 0.15}])
        self.assertEqual(gf.tip_changes(r, g)[0]["tips"], ["Often taken for over: show what sets it apart"])

    def test_tip_length_counts_utf16_units(self):
        fallback = "Often taken for another label: show what sets it apart"
        r = recipe({"name": "raw"})
        mango = "\U0001F96D"
        g = grade(mixed_up=[{"label": "raw", "taken_for": mango * 28, "count": 3, "share": 0.1}])
        self.assertEqual(gf.tip_changes(r, g)[0]["tips"], [fallback])
        g = grade(mixed_up=[{"label": "raw", "taken_for": mango * 10, "count": 3, "share": 0.1}])
        self.assertEqual(gf.tip_changes(r, g)[0]["tips"], ["Often taken for %s: show what sets it apart" % (mango * 10)])

    def test_tip_ok_matches_js_trim_and_line_breaks(self):
        self.assertFalse(gf.tip_ok("\ufeffabc"))
        self.assertFalse(gf.tip_ok("abc\ufeff"))
        self.assertFalse(gf.tip_ok("a\u2028b"))
        self.assertFalse(gf.tip_ok("a\nb"))
        self.assertTrue(gf.tip_ok("a b"))

    def test_cli_json(self):
        g = grade(label_slices=[DIM])
        with tempfile.TemporaryDirectory() as d:
            gp, pp = Path(d, "g.txt"), Path(d, "p.json")
            gp.write_text("Model grade (x)\n" + json.dumps(g))
            pp.write_text(json.dumps(recipe({"name": "Ripe"})))
            run = lambda *a, **k: subprocess.run([sys.executable, str(SCRIPT), *a], capture_output=True, text=True, **k)
            r = run(str(gp), "--project", str(pp), "--json")
            self.assertEqual(r.returncode, 0, r.stderr)
            out = json.loads(r.stdout)
            self.assertEqual(set(out), {"premium_needed", "text", "changes"})
            self.assertFalse(out["premium_needed"])
            self.assertEqual(out["changes"], [{"kind": "set_tips", "label": "Ripe", "tips": [DIM_TIP]}])
            out = json.loads(run(str(gp), "--json").stdout)
            self.assertEqual(out["changes"], [])
            self.assertEqual(out["text"], gf.render_text(g))
            # stdin, plain text mode
            r = run("-", input=json.dumps(g))
            self.assertEqual(r.returncode, 0)
            self.assertIn("Weak spots:", r.stdout)
            # Premium gate flag
            gp.write_text(json.dumps(grade(photo_notes=False)))
            self.assertTrue(json.loads(run(str(gp), "--json").stdout)["premium_needed"])
            # no grade: plain error, exit 1, no traceback
            gp.write_text("nothing")
            r = run(str(gp))
            self.assertEqual(r.returncode, 1)
            self.assertIn("No Emberlens grade", r.stderr)
            self.assertNotIn("Traceback", r.stderr)


if __name__ == "__main__":
    unittest.main()
