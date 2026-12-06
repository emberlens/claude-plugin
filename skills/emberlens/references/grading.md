# Grade the model

Grade my model reads the test grade of a trained model. It says which labels are weak and why, and which photos to take next.

It is Premium ($19.99 one time), and it needs the next app update (see SKILL.md). The export must have photo notes ("Add photo notes" on), because the grade splits the test results by light, blur and box size.

## Get the grade

Both `train` and `make-model` print a line that starts with "Model grade" at the end of training. To print it again, run:

```
~/.emberlens/bin/emberlens grade 'MODEL-FOLDER'
```

`MODEL-FOLDER` is the model folder that `train` printed, or its `report.json`. This prints:

Model grade (numbers and label names only). To find weak labels, paste the next line into your AI assistant and say "grade my model":

and then one line of numbers and label names. The user can paste that line here. A whole `report.json` also works. If the SDK is older, the line may start with "Grade for Claude". It holds no photos.

If the training ran in Colab, the notebook prints the same line.

## Read the grade

Save the pasted text to a file, or pipe it in. Run the script that comes with this skill. Use its full path, which is `scripts/grade_findings.py` in this skill's folder (the commands below show the short path):

```
python3 scripts/grade_findings.py 'grade.txt'
python3 scripts/grade_findings.py - --json < 'grade.txt'
```

It uses only the Python standard library. It says which labels are weak, where (dim light, blurry photos, small boxes) and which labels get mixed up. Show its text to the user. Say what it means in plain words, then say which photos to take next.

Add `--project 'project.emberlens-project.json'` with the bare project file (the one with `classes` at the top). Then the script also works out the photo tips for the weak labels.

With `--json` it prints three keys:

- `premium_needed`: true when the export has no photo notes. Then `text` says that Grade my model is part of Premium and needs photo notes, and what to do: export again with "Add photo notes" on, train again, share the new grade. Say this to the user. Do not try to grade without photo notes.
- `text`: what to show the user.
- `changes`: the `changes` list for `change_project` (`set_tips`). It is empty without `--project`.

If the script says "No Emberlens grade found", the pasted text has no grade. See `errors.md`.

## Put the tips in the project

With `--project`, the `text` still ends with this sentence: To add them to the project, share the project file from the app ... and say "add the tips". Leave that sentence out when you already have `changes`.

With the connector connected: call `change_project` with the newest project file and the `changes` from the script. Do not write the tips by hand. The tips go on the labels; the app shows them while the user takes photos. Each label keeps at most 3 tips, and the new ones come first.

Without the connector: show the tips in the chat. The user adds them in the app, on the label (photo tips).

Photo tips need the next app update (see SKILL.md). Before then, give the tips as text and the user notes them.

Every tip is a short line in plain words (80 characters or fewer, on one line). Do not invent others.

## Say it plainly

- Numbers are shares of right answers on test photos. "mug: 60% right in dim light (14 test boxes)".
- If a label has too few test photos to judge, say so. Do not guess.
- The model is graded on photos it did not train on.
- End with the next step: more photos of the weak labels, in the places named. Then train again.
