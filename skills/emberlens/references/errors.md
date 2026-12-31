# Fix an error

Match the error text to a case. Matching ignores upper and lower case. Several fixes may apply. Give each fix once.

## Python is missing, or the SDK is not installed

Error: `python3: command not found`, `command not found: python3`, or `No module named ...`

Python is missing or the SDK is not installed. Install Python 3.9 or newer from python.org if it is missing. Ask the user before you install the SDK. On a yes, run these commands and try again.

```
python3 -m venv ~/.emberlens
~/.emberlens/bin/pip install emberlens-sdk==0.4.1
```

## The SDK is too old for the command

Error: `argument command: invalid choice: 'check'` (or another command name)

The installed SDK is older than the skill. This skill needs version 0.4.1. On a yes from the user, run `~/.emberlens/bin/pip install emberlens-sdk==0.4.1`, then run the command again.

## The computer ran out of memory while training

Error: `CUDA out of memory`, `MPS backend out of memory` or `MPS out of memory`

The computer ran out of memory while training. Train in Google Colab instead (see `check-and-train.md`). A smaller `--epochs` value only makes training shorter. It does not lower the peak memory.

## The export path is wrong

Error: `FileNotFoundError` with a path that ends in `.zip`, or `Can't find ... Check the path.`

The export path is wrong. Check that the zip exists at that path. If the path has spaces, put it in quotes. Use the zip you exported from the Emberlens app. Also: `... is not a .zip or a folder`, and `... is not a valid zip file`, mean the file is not the export. Export again from the app.

## The app refused the project file

Error: `This is not an Emberlens project file`, `This project file is damaged` or `This project file is too large`

The app refused the project file. Call `plan_dataset` again to make a new project file, then use that one. Do not edit the file by hand. Without the connector, make a new project in the app (New project).

## The project file is newer than the app

Error: `needs a newer version of Emberlens`

The project file is newer than your app. Update Emberlens from the App Store, then open the project file again.

## `emberlens check` errors

- `Use --kind detect or --kind classify.`: the `--kind` value is wrong. Use one of the two.
- `Near duplicates: not checked (needs Pillow ...)`: this is not a failure. Run `~/.emberlens/bin/emberlens install images`, then check again.
- `Blur: not checked. Export with "Add photo notes" on ...`: this is not a failure. The export has no photo notes. Blur is not checked, and the number is not zero. Add photo notes needs the next app update (see SKILL.md).
- `The annotation files point to images that are not in ...`: the export is incomplete. Export again from the app.
- `The zip has an unsafe path`: do not use this zip. Export again from the app.

## No grade found

Error: `No Emberlens grade found. Paste the line after "Model grade" from the training output, or the whole report.json.` (from `emberlens read-grade`), or `This model has no grade. Train it again with this SDK version.`

The pasted text has no grade. Ask the user to paste the line after "Model grade" from the training output, or the whole `report.json` from the model folder. If the model has no grade, ask the user, then set the SDK to version 0.4.1 (`~/.emberlens/bin/pip install emberlens-sdk==0.4.1`) and train again.

## Something else

I do not know this error. Check these three things first:

1. Python 3.9 or newer is installed.
2. The export path is right.
3. The export is the zip from the Emberlens app.

If all three are fine, ask the user to paste the full error text, including the lines above it.
