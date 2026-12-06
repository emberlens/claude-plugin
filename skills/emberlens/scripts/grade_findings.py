#!/usr/bin/env python3
"""Read an Emberlens test grade and say which labels are weak and why.

Usage: python3 grade_findings.py [FILE|-] [--project FILE] [--json]

Input (a file, or stdin): the grade line from training ("Model grade ..." or, in older
SDKs, "Grade for Claude"), the pasted text around it, or a whole report.json.
--project FILE: the Emberlens project file; adds the photo-tip changes for it.
--json: print {"premium_needed", "text", "changes"}; "changes" is the list for the
connector's change_project tool ([] without --project).

Standard library only. Port of the connector's grade_model tool.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys

MAX_TIPS = 3
MAX_TIP = 80
OTHER = "other"
LINE_BREAK = re.compile(r"[\x00-\x1f\x7f-\x9f\u2028\u2029]")

# Where a slice is, in words; and the tip when the model is weak there (None: no tip).
PLACES = {
    "light:dim": ("in dim light", "Model misses it in dim light: take more there"),
    "light:bright": ("in bright light", "Model misses it in bright light: take more there"),
    "light:normal": ("in normal light", None),
    "sharp:blurry": ("in blurry photos", "Model misses it in blurry photos: add a few"),
    "sharp:sharp": ("in sharp photos", None),
    "size:small": ("on small boxes", "Model misses small ones: take some from farther away"),
    "size:large": ("on close-ups", "Model misses close-ups: take some up close"),
    "size:medium": ("on medium-size boxes", None),
}
WEAK_TIP = "Model often misses it: take more, in new places"
PREMIUM_TEXT = (
    "Grade my model is part of Emberlens Premium. It needs photo notes in the export. "
    'In the app, export again with "Add photo notes" on, train again, then share the new grade.'
)


def pct(x) -> str:
    # JS Math.round: halves go up (Python's round() goes to even).
    return "%d%%" % math.floor(100 * x + 0.5)


def same(a, b) -> bool:
    return str(a).lower() == str(b).lower()


def place(s: dict):
    return PLACES.get("%s:%s" % (s["by"], s["value"])) or ("where %s is %s" % (s["by"], s["value"]), None)


def js_trim(text: str) -> str:
    # JS String.trim also strips U+FEFF, which Python's strip() does not.
    previous = None
    while previous != text:
        previous = text
        text = text.strip().strip("\ufeff")
    return text


def tip_ok(tip: str) -> bool:
    # JS and the app count UTF-16 code units, not code points.
    units = len(tip.encode("utf-16-le")) // 2
    return 0 < units <= MAX_TIP and tip == js_trim(tip) and not LINE_BREAK.search(tip)


def mixed_tip(other: str) -> str:
    tip = "Often taken for %s: show what sets it apart" % other
    return tip if tip_ok(tip) else "Often taken for another label: show what sets it apart"


def read(grade: dict):
    """The findings (worst first) and the tips per grade label (label -> list, in order)."""
    findings = []
    tips = {}

    def tip(label, text):
        if not text or label == OTHER:
            return
        lst = tips.get(label, [])
        if text not in lst:
            tips[label] = lst + [text]

    things = "test crops" if grade.get("unit") == "crop" else "test boxes"
    weak = [x for x in grade["label_slices"] if x.get("weak") and x["score"] is not None]
    for s in sorted(weak, key=lambda x: x["score"]):
        where, text = place(s)
        findings.append("%s: %s right %s (%s %s), clearly lower than elsewhere."
                        % (s["label"], pct(s["score"]), where, s["n"], things))
        tip(s["label"], text)
    for m in grade["mixed_up"]:
        share = m.get("share")
        findings.append("%s is taken for %s in %s of its tests (%s times)."
                        % (m["label"], m["taken_for"], pct(share or 0), m["count"]))
        tip(m["label"], mixed_tip(m["taken_for"]))
    for l in grade["labels"]:
        if l.get("weak") and l["score"] is not None:
            findings.append("%s: %s right, clearly lower than the other labels." % (l["label"], pct(l["score"])))
            if l["label"] not in tips:
                tip(l["label"], WEAK_TIP)
    for s in grade["slices"]:
        if s.get("weak") and s["score"] is not None:
            findings.append("All labels: %s right %s (%s %s)." % (pct(s["score"]), place(s)[0], s["n"], things))
    return findings, tips


def render_text(grade: dict) -> str:
    """The same text the connector's grade_model tool gives when no project file is passed."""
    if grade.get("photo_notes") is not True:
        return PREMIUM_TEXT
    findings, tips = read(grade)
    too_few = [l["label"] for l in grade["labels"] if l["score"] is None]
    overall = grade["overall"]
    head = "Grade: %s.\n\n" % ("no test photos" if overall["score"] is None
                               else "%s right on %s test items" % (pct(overall["score"]), overall["n"]))
    if findings:
        head += "Weak spots:\n%s\n\n" % "\n".join("- " + f for f in findings[:8])
    else:
        head += "No clear weak spots. More photos of every label still help.\n\n"
    if too_few:
        head += "Too few test photos to judge: %s (%s test items each are needed).\n\n" % (", ".join(too_few), grade["min_n"])
    if not tips:
        return head.strip()
    planned = "\n".join("- %s: %s" % (label, " / ".join(lst)) for label, lst in tips.items())
    return (
        "%sTips for the next photos:\n%s\n\n" % (head, planned)
        + 'To add them to the project, share the project file from the app (Project settings, Share, Export project file) and say "add the tips".'
    )


def tip_changes(recipe: dict, grade: dict) -> list:
    """Tip changes for the project: grade tips first, then the old tips, at most 3 per label."""
    _, tips = read(grade)
    by_class = []  # [class, fresh tips], in first-seen order
    for l in grade["labels"]:
        for text in tips.get(l["label"], []):
            for name in (l.get("classes") or [l["label"]]):
                cls = next((c for c in recipe.get("classes", []) if same(c["name"], name) and not c.get("retired")), None)
                if cls is None or same(cls["name"], OTHER):
                    continue
                entry = next((e for e in by_class if e[0] is cls), None)
                if entry is None:
                    entry = [cls, []]
                    by_class.append(entry)
                if text not in entry[1]:
                    entry[1].append(text)
    changes = []
    for cls, fresh in by_class:
        merged = []
        for t in fresh + list(cls.get("tips") or []):
            if t not in merged:
                merged.append(t)
        changes.append({"kind": "set_tips", "label": cls["name"], "tips": merged[:MAX_TIPS]})
    return changes


def is_grade(x) -> bool:
    return isinstance(x, dict) and "grade_version" in x and "labels" in x


def _try(text: str):
    try:
        return json.loads(text)
    except ValueError:
        return None


def find_grade(text: str) -> dict:
    """Find the grade in a grade line, pasted text around it, or a whole report.json."""
    candidates = [text]
    candidates += [ln.strip() for ln in text.splitlines() if ln.strip().startswith("{")]
    if "{" in text and "}" in text:
        candidates.append(text[text.index("{"): text.rindex("}") + 1])
    for c in candidates:
        value = _try(c)
        if is_grade(value):
            return value
        if isinstance(value, dict) and is_grade(value.get("grade")):
            return value["grade"]
    raise ValueError(
        "No Emberlens grade found. Paste the line after \"Model grade\" from the training output, "
        "or the whole report.json."
    )


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Say which labels of a trained Emberlens model are weak and why.")
    ap.add_argument("file", nargs="?", default="-", help="grade text or report.json; - or none for stdin")
    ap.add_argument("--project", help="the Emberlens project file, to work out the photo-tip changes")
    ap.add_argument("--json", action="store_true", help="print premium_needed, text and changes as JSON")
    args = ap.parse_args(argv)
    try:
        if args.file == "-":
            raw = sys.stdin.read()
        else:
            with open(args.file, encoding="utf-8") as f:
                raw = f.read()
        grade = find_grade(raw)
        premium_needed = grade.get("photo_notes") is not True
        changes = []
        if args.project and not premium_needed:
            with open(args.project, encoding="utf-8") as f:
                recipe = json.load(f)
            changes = tip_changes(recipe, grade)
        text = render_text(grade)
    except (ValueError, OSError, KeyError, TypeError) as e:
        print("Error: %s" % e, file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps({"premium_needed": premium_needed, "text": text, "changes": changes}, indent=2))
    else:
        print(text)
        if args.project and not premium_needed:
            print("\n" + (json.dumps(changes, indent=2) if changes
                          else "No label in the project file matches these labels, so no tips were added."))
    return 0


if __name__ == "__main__":
    sys.exit(main())
