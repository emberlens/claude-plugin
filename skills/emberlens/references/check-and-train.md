# Check the dataset, then train

Start with the check. Then pick where to train.

## 1. Set up the SDK

You need Python 3.9 or newer. Two commands set up the Emberlens SDK, once. First tell the user what they do: they install the free package `emberlens-sdk`, version 0.4.1, from PyPI into its own folder, `~/.emberlens`. To remove it, delete that folder. Run them only on a yes.

```
python3 -m venv ~/.emberlens
~/.emberlens/bin/pip install emberlens-sdk==0.4.1
```

The SDK program is `~/.emberlens/bin/emberlens`.

If you can run terminal commands, run every step yourself, in order. The user only answers the questions. If you cannot (for example in a chat without a terminal), show the commands and let the user type them.

## 2. Check the dataset first

Run the check and show the report to the user before you train.

```
~/.emberlens/bin/emberlens info '/path/to/export.zip'
~/.emberlens/bin/emberlens check '/path/to/export.zip' --kind detect
```

Use `--kind classify` when the model names the object in a box. Add `--project '/path/to/project.emberlens-project.json'` so the check uses the targets from the project. Add `--json` for machine-readable output.

Show the photo and label counts from `info`. Then show what `check` prints. For example:

```
Dataset check: 120 photos, 260 boxes
  mug  40 of 100 (60 short)
  plate  (220 of 100, done)
Balance: plate has 5.5 times as many boxes as mug.
Exact duplicates: img_0003, img_0041
Near duplicates: img_0010, img_0011
Blur: 4 blurry photos (mug 3, plate 1)
```

What each line means:

- Each label shows its count against the target and how many it is short. Photos to take next go to the labels that are short.
- Balance shows when one label has 5 times as many boxes as another or more. Ask for more photos of the small one.
- Duplicates: say which photos to drop. Near duplicates are photos that look almost the same. Plain or flat photos (blank backgrounds) can show as near duplicates when they are not. Look at them before you drop any.
- Blur needs photo notes in the export (photo notes are a Premium export option). Without them the report says: Blur: not checked. Export with "Add photo notes" on to check it. Never read that as "no blurry photos". Add photo notes needs the next app update (see SKILL.md).
- If the report says Near duplicates are not checked, run `~/.emberlens/bin/emberlens install images` and check again.

If the export has photo notes, `~/.emberlens/bin/emberlens info '/path/to/export.zip'` shows how many photos are blurry, dim or bright (this needs Add photo notes, from the next app update). If most photos of a label are dim or bright, suggest more photos of that label in the other light. Suggest dropping blurry photos in the app (Review, Drop).

Fix the dataset first when a label is far short or the report shows many duplicates. Training on a weak dataset wastes time.

## 3. Choose where to train

Ask what computer the user has. Then:

- **A Mac with Apple silicon, or a PC with an NVIDIA GPU:** train on the laptop. The chip can train this model. The photos stay on the computer.
- **Another computer, or no computer:** train in Google Colab. Training on a slow computer may be slow. Colab runs in the browser and is usually faster, and its free plan usually includes a GPU. The user needs a Google account and Google Drive. If the user has no computer that can train, Colab is the way: it runs in the browser.
- **If the user cannot use Colab:** use Kaggle Notebooks. Its free plan usually includes a GPU too.

## 4a. Train on the laptop

Do these steps in order.

1. Run the setup from step 1, then `info`. Show the photo and label counts.

```
~/.emberlens/bin/emberlens info '/path/to/export.zip'
```

2. Ask the user before you run `install train`. Say it downloads about 1 GB (PyTorch and onnx), once. Run it only on a yes. On a no, use Colab (4b).

```
~/.emberlens/bin/emberlens install train
```

3. Train and write the model file. It takes a few minutes on a Mac with Apple silicon.

```
~/.emberlens/bin/emberlens make-model '/path/to/export.zip' --kind detect
```

Use `--kind classify` for a classifier. `--epochs N` sets the rounds (default 5 for classify, 10 for detect). `--out 'model.onnx'` sets the file.

4. Tell the person the last line it prints. It looks like this: Model: <path>  Test: <right> of <total> right (<pct>%)

5. Tell the person: "Send the .onnx to your iPhone with AirDrop. In Emberlens, open the Test step and tap Add model, then pick the .onnx." Say that Add model (Your model) needs Premium, $19.99 one time, and let the person choose.

6. If the person is building an app, read the integration file for their app next (see SKILL.md).

If the person types the commands, give them the same steps with one line on what each does.

The older two-step way still works: `~/.emberlens/bin/emberlens train detect '/path/to/export.zip'`, then `~/.emberlens/bin/emberlens export-model 'MODEL-FOLDER'` (it needs `install onnx`).

## 4b. Train in Google Colab

Open this notebook: https://colab.research.google.com/github/emberlens/sdk/blob/main/notebooks/train.ipynb

1. On the iPhone, export the project. Save the zip to Google Drive with the share sheet.
2. Open the link, press Run all, and allow Drive.
3. When it ends, open the .onnx on the iPhone from Files, under Google Drive, and add it: open the Test step in Emberlens, tap Add model, then pick the .onnx. Add model needs Premium.

If the user exports to Google Drive from the app, they can skip the share sheet. After training, they tap Get model from Drive on the Test step. This needs the next app update (see SKILL.md).

## 5. After training

The training prints a line that starts with "Model grade". For the weak labels, read `grading.md`.

If training fails, read `errors.md`.
