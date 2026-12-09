# Emberlens plugin for Claude

This plugin gives Claude two things:

- **The Emberlens skill** (`skills/emberlens/`). It checks and trains a dataset from an Emberlens export, reads a model grade, adds the model or the app-ready kit to an iOS, Android, Flutter or React Native app, estimates phone speed, and explains app and SDK errors. It runs on your computer.
- **The Emberlens connector** (`.mcp.json`). Three read-only tools at `https://mcp.emberlens.app/mcp`: `check_fit`, `plan_dataset` and `change_project`. The connector stores nothing and keeps no logs.

Docs: https://emberlens.app/connector.html

## Install

```
claude plugin marketplace add ./    # run in the repo root; a bare "." is refused
claude plugin install emberlens@emberlens
```

To try the skill alone, install the plugin, then disable the `emberlens` MCP server (in Claude Code, with `/mcp`) and test the skill alone.

## Owner steps (before submitting)

Paths starting with `docs/` or `mcp/` are from the repo root; `skills/...` and `.mcp.json` are inside `plugin/`. Only the owner can do these. See `docs/connector-submission.md` for the fields to paste.

1. Deploy the Worker: `npx wrangler deploy` in `mcp/`.
2. Test the three tools in MCP Inspector against `https://mcp.emberlens.app/mcp`.
3. Add the URL as a custom connector in the Claude app. Run the mango prompt in `docs/emberlens-mcp-to-skill-brief.md`, section Acceptance.
4. In a fresh Claude Code session, install the plugin with the two lines above and run the mango prompt in `docs/emberlens-mcp-to-skill-brief.md`, section Acceptance. Then disable the `emberlens` MCP server (in Claude Code, with `/mcp`) and check the skill-only flow.
5. Release `emberlens-sdk` 0.4.0 (it has `emberlens check`) to PyPI first, following `sdk/PUBLISHING.md` section 5. Submit the plugin only after it is on PyPI. An older SDK fails at "Check the dataset" with `invalid choice: 'check'`.
6. Check the plugin files. From the repo root, run `npx -y @anthropic-ai/claude-code plugin validate . --strict`, then `npx -y @anthropic-ai/claude-code plugin validate ./plugin --strict`. This needs no global install. Exit code 0 means pass.
7. Measure speed and memory on a real iPhone and fill the table in `skills/emberlens/references/estimate.md` (it says `not measured yet` until then).
8. At claude.ai/directory/manage, submit the connector as an MCP connector and `plugin/` as a plugin bundle.

When a feature in the skill's "Needs the next app update" section ships in the App Store, move its line and bump the plugin version.

## Tests

The tests are outside this folder, so they do not ship with the plugin. From the repo root, run `python3 -m unittest discover -s tests/plugin`.
