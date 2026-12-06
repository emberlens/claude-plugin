---
name: emberlens
description: Train, grade and ship a custom image model that runs on the phone, from an Emberlens export. Use when the user has an Emberlens export zip or project file, wants to check or train a dataset from it (laptop or Google Colab), pastes an Emberlens "Model grade" line or report.json, wants to add an Emberlens model or app-ready kit to an iOS, Android, Flutter or React Native app, asks how fast a model runs on a phone, pastes an Emberlens status report, or hits an Emberlens app or SDK error.
---

# Emberlens

Emberlens is an iPhone app. The user takes and labels photos in it, and exports them as a zip.
This skill takes that export through check, training, grading and, last, into the user's own app.
Everything runs on the user's computer and phone. The photos stay there.

## The path

Work in this order. Each step has one reference file. Read it when you reach the step.

0. **Before planning,** the connector's `check_fit` tool can help judge whether on-device fits the goal.
1. **Plan the photos.** The connector's `plan_dataset` tool makes a project file with the labels and targets. Without the connector, the user makes the project in the app (New project).
2. **Get the app and open the project.** See `references/get-app.md`.
3. **Take, label and export photos.** The user does this in the app (Export). See `references/get-app.md`.
4. **Check the dataset.** Run `emberlens check` and show the report. See `references/check-and-train.md`.
5. **Train.** On a laptop, or in Google Colab. See `references/check-and-train.md`.
6. **Grade the model.** Find the weak labels and say which photos to take next. See `references/grading.md`.
7. **Add the model to the user's app.** Pick the file for their app: `references/integrate-ios-swiftui.md`, `references/integrate-android-kotlin.md`, `references/integrate-flutter.md` or `references/integrate-react-native.md`.

Other files:

- `references/estimate.md`: how fast and how big a model is on a phone.
- `references/status-report.md`: the user pastes a status report from the app.
- `references/errors.md`: a command or the app shows an error.

## Rules

- A new project file comes only from the connector's `plan_dataset` or from the app's New project. Never write one by hand. Changes go through `change_project` when the connector is connected, else in the app.
- The connector is at `https://mcp.emberlens.app/mcp`. It stores nothing. Without it, every step here still works, except making a new project file.
- Ask before you run `install train`. It downloads about 1 GB.
- Use quotes around every path in a command. Paths may have spaces.
- Say "labels", not "classes", to the user. Use plain words and short sentences.

## Premium

Premium is $19.99, one time. There is no subscription and no trial.

- Free: the export, check, training, and the photo counts in a status report.
- Premium: Your model (Add model on the Test step, to add and test a model in the app), photo notes in the export, Grade my model (it needs photo notes), the app-ready kit, and the light and blur details in a status report.

Never push Premium. Say what a step needs, then let the user choose.

## Needs the next app update

These features are built but not in the App Store yet. Do not tell the user to tap them today. Say they are coming in the next app update. The owner moves a line out of this list when the feature ships.

- **App-ready kit** (Premium): the app exports a tested model with ready code. `references/integrate-*.md` build on it. Until it ships, tell the user to test the model in the app (Test step, Add model) and wait for the kit.
- **Add photo notes**: an export option that records light, blur and size for each photo. The blur line in `emberlens check` and Grade my model need it.
- **Grade my model** (Premium): `references/grading.md`.
- **Get model from Drive**: after training in Colab, the Test step downloads the model from Google Drive. Until it ships, the user opens the `.onnx` from the Files app.
- **Photo tips**: short tips on a label that the app shows while the user takes photos. `set_tips` in `change_project` and the tips from `references/grading.md` need it. Until it ships, show the tips as text and let the user note them.
