# Emberlens plugin for Claude

Emberlens helps you put a small image model in your own app. The model runs on the phone, so it works offline and keeps photos private.

This plugin gives Claude two things:

- **The Emberlens skill** (`skills/emberlens/`). It goes from your first idea to a model in your app: it plans the photos, checks and trains a dataset from an Emberlens export (on your laptop or in Google Colab), reads a model grade, adds the model to an iOS, Android, Flutter or React Native app, estimates phone speed, and explains app and SDK errors. It runs on your computer.
- **The Emberlens connector** (`.mcp.json`). Three read-only tools at `https://mcp.emberlens.app/mcp`: `check_fit`, `plan_dataset` and `change_project`. The connector stores nothing and keeps no logs.

Your photos never go to the connector. They go only from your phone to your own laptop or Google Drive, when you send them.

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
