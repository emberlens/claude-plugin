# Status report

The user can send an Emberlens status report from the app (Analysis, Send status report). It is plain text. They paste it into the chat. Nothing is fetched.

When they paste one:

1. Read its counts against the goals.
2. If it has light and blur counts, read those too.
3. Say which photos to take next. Be specific: which label, how many, in which light.

The counts are free. The light and blur details are Premium.

You can then add those as photo tips with `set_tips`, through the connector's `change_project`. Give it the newest project file. Photo tips need the next app update (see `## Needs the next app update` in SKILL.md). Without the connector or the update, say the tips in the chat.
