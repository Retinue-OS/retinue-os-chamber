---
type: project
id: proj-wake-watcher
title: "Wake Aros on new PRs and new Nostr DMs"
goal: "A new PR head or maintainer DM starts a wake-up within minutes, at no model cost when nothing changed."
goal_status: in_progress
current_next_action: "Confirm the first wake-up from a real new PR head and from a real new maintainer DM (watcher.log and the resulting review or reply), then resolve this project."
current_actor: aros
paused: false
category: operations
---

# Wake watcher

Built 2026-12-24 with the owner's approval. `tools/wake-watcher.py` runs as the
command job `aros-wake-watcher`, 300 s after its previous run ended. Mechanism,
retries and limits: the script's header. State and log are outside the repo, in
`/root/.retinue/aros-wake-watcher/`.

Tested 2026-12-24: dry run on live GitHub and relays; a run with nothing new;
the scheduler picking up the job and waking an Aros session for a harmless test
event (`simulate`), handled in 14 s; a rejected GitHub token; failing, hanging
and falsely successful sessions with a stand-in for `claude`. One relay of the
maintainer's answers 503 in a good part of the checks, hence the second try.

Not yet seen: a wake-up from a real new PR head or a real new DM.

Known limits: the scheduler runs jobs one after another, so a session of up to
15 minutes holds up other jobs, and an event waits for a running `aros-tick`. A
session started from the dashboard is not covered by that and can overlap.
