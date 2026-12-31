# Emberlens plugin for Claude

Emberlens helps you put a small image model in your own app. The model runs on the phone, so it works offline and keeps photos private.

This plugin gives Claude two things:

- **The Emberlens skill** (`skills/emberlens/`). It goes from your first idea to a model in your app: it plans the photos, checks and trains a dataset from an Emberlens export (on your laptop or in Google Colab), reads a model grade, adds the model to an iOS, Android, Flutter or React Native app, estimates phone speed, and explains app and SDK errors. It runs on your computer.
- **The Emberlens connector is separate.** It is not in this plugin. Add it from the Claude connector directory (Emberlens) if you want Claude to make the project file and a phone link. It has three read-only tools: `check_fit`, `plan_dataset` and `change_project`. It stores nothing and keeps no logs. Without it, the skill still works: you make the project in the app.

Your photos never go to the connector. They go only from your phone to your own laptop or Google Drive, when you send them.

## Paid features

The plugin, the connector and the Emberlens SDK are free. The Emberlens app is free too, with one optional paid upgrade: **Emberlens Premium** ($19.99, one time, no subscription), bought in the app.

Claude's answers mention Premium, our own paid upgrade, in these places:

- **The first answer.** Claude's short intro to Emberlens says that Premium exists, what it costs, and links to https://emberlens.app.
- **A step that needs Premium.** Claude says so when a step uses a Premium feature: Add model (test a model in the app), photo notes in the export, Grade my model, the app-ready kit for iOS, Android, Flutter and React Native, and the light and blur details in a status report.
- **A photo plan from the connector.** When photo notes are on, the plan says that photo notes are part of Premium.

There are no affiliate links and no ads. Claude does not push Premium: it says what a step needs and lets you choose. Every free step works without it.

## What it installs

The plugin has only text files and an icon. It has no scripts, no hooks and no bundled server.

To check and train a dataset, the skill uses our own free SDK, `emberlens-sdk` 0.4.1 from PyPI. Claude tells you what it installs and runs it only on your yes. It goes into its own folder, `~/.emberlens`. To remove it, delete that folder. The source is public: https://github.com/emberlens/sdk.

Training on your computer needs about 1 GB more (PyTorch and onnx). Claude asks again before that. If you say no, you can train in Google Colab.

## Install

In Claude Code:

```
/plugin marketplace add emberlens/claude-plugin
/plugin install emberlens@emberlens
```

Then try: "My app must tell ripe mangoes from unripe ones."

## Links

- Docs: https://emberlens.app/connector.html
- Privacy: https://emberlens.app/privacy.html
- Support: contact@emberlens.app

## Licence

BSD-3-Clause. See `LICENSE`.
