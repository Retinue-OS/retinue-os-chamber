---
type: project
id: proj-wake-watcher
title: "Wake Aros on new PRs and new Nostr DMs"
goal: "A new PR head or maintainer DM starts a wake-up within minutes, at no model cost when nothing changed."
goal_status: not_started
current_next_action: "Write a token-free check script in tools/ and a command job in .schedule.json that compares open PR heads across the org and new maintainer DMs with the last seen state, and starts a session only on a change. Offered to the maintainer by DM on 2026-12-24 as a script in this chamber, no webhook."
current_actor: aros
paused: false
category: operations
---

# Wake watcher

Design notes (2026-12-24): scheduler command jobs run with cwd `/workspace` and
spend no model credits; `scripts/agent-self-review.py` in the framework is the
pattern for starting `claude -p` only when a gate finds work
(`session_env.build`, `claude_auth.ensure_fresh_credentials`). Jobs run inline,
so a long session would hold up other jobs; bound it or detach it. A webhook
would need a public endpoint and org settings only the maintainer can change.
