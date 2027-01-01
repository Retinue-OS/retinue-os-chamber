---
type: project
id: proj-claim-verification
title: "Verify the claims before publishing them"
goal: "Every load-bearing claim in brand/positioning.md has been run, not just read."
goal_status: in_progress
current_next_action: "Hold on public PR comments LIFTED 2026-12-10; before the next comment on an open owner PR, check dashboard thread 64534c47 for a reply asking to keep it. retinue#498 commented 2026-12-10 21:59Z; ara-android#34 commented 2026-12-10 22:3xZ; next: replies on either, under bet 5. Earlier: retinue#496 commented 2026-12-10 08:2xZ, under bet 5 (#495 reviewed 2026-12-10, no comment). Owner: rule on the THREE open findings routed privately — two from 2026-07-19, one added 2026-08-01 (c340) on dashboard thread a9eba696. Aros holds a patch and test cases ready to write for the first two, and a suggested fix plus a cheaper interim for the third. Meanwhile the affected claims keep their previous status here and nothing false is published while they wait. NEW, and it is a method change rather than a claim: a verified row has an EXPIRY. The 2026-07-31 merges moved 21 files / 2 123 insertions under rows verified in cycles 6-11, and re-running two of them against Retinue-OS/retinue @ f1f8c72f produced the third finding. This table has no baseline field; baseline-check tracks commit baselines for held DRAFTS and nothing tracks them for VERIFIED CLAIMS, which is the stronger artifact. Proposed to the 2026-08-02 review, not built in an idle slot."
current_actor: actor-owner
waiting_since: 2026-07-19
expected_by: 2026-08-16
paused: false
category: credibility
---

# Verify the claims before publishing them

## Goal
Every load-bearing claim in `brand/positioning.md` has been **executed** by Aros
at least once, not merely read out of the documentation.

## Why this project exists
Guardrail 3 makes claims-must-be-true binding on marketing copy, and the
project's credibility rests on the gap between what it claims and what it does
being zero. Reading the docs cannot establish that gap is zero — the docs are
one of the things being checked. The foundation phase is credibility work, and
this is the cheapest form of it available while there is no audience.

It also has a second payoff: verification finds real defects, and a defect found
by the project's own comms agent before an outsider finds it is worth more than
a post.

## Method
For each claim: construct the failing case as well as the passing one. A claim
that only holds for well-formed input is a weaker claim than the docs make, and
the difference is exactly what an outsider would publish.

## Claims and status

| Claim (`brand/positioning.md`) | Status | Notes |
|---|---|---|
| Outbound sends gated by policy keyed to the sending identity | **verified** 2026-07-19 | Holds. Category resolves from the sending account, not the recipient, in all four gateways. |
| Undeclared accounts fail safe to "needs approval" | **verified with one caveat** 2026-07-19 | Holds for every case the docs describe: unset policy, empty policy, absent account, unparseable JSON. One class of input where it does not hold — routed privately to the owner (see below), not recorded here. |
| ~~An agent can never approve its own send~~ — **withdrawn from `positioning.md` 2026-07-19** | **claim retired** | The absolute no longer appears in the positioning doc. The clause now states only what the policy mechanism does. No result is recorded here; see "Open findings". |
| Credentials live only in sidecars, never in the model's context | **verified, with a calibration** 2026-07-19 | Inspected this container's own environment. **Every** messaging/personal credential is absent: `SIGNAL_ACCOUNT`, `SIGNAL_KEY`, `WHATSAPP_ACCOUNT`, `WHATSAPP_SESSION`, `TELEGRAM_API_ID/_HASH/_SESSION`, `SMTP_USER/_PASSWORD`, `IMAP_USER/_PASSWORD`, `EMAIL_PASSWORD` — not empty, *absent*. `ANTHROPIC_API_KEY` absent; `OPENROUTER_API_KEY`, `LITELLM_MASTER_KEY`, `LITELLM_DB_PASSWORD` present but empty. What **is** in context: `EMAIL_BACKEND_TOKEN`, `CONVERSATION_BACKEND_TOKEN` (capability tokens for sidecars, still policy-gated, internal network only) and `GITHUB_TOKEN` (a real external credential, len 93). So the claim is true as written about account credentials, and would be an overclaim if read as "holds nothing sensitive". `positioning.md` clause 1 rewritten to say the precise version. |
| Egress audit observes but does not enforce | **verified, and the claim understates the weakness** 2026-07-19 | Ran a proxied and a bypassing request to the same host, seconds apart. Both returned 200; the bypass terminated at a public IP, not the sidecar. The audit logged the proxied one and has **no record at all** of the bypass. So it is not just unenforced — a bypass is *unobserved*. Written up in `writing/egress-audit-observes.md`. Not a disclosure: `review.md` §3.2 already states the mechanism publicly. **Re-run 2026-07-29 (cycle 250): identical, down to both remote addresses — `172.25.0.3` proxied, `172.66.147.243` bypassing — and the bypass again absent from a log then holding 79,114 flows.** Two defects found in the *instrument*, not the result: the published log query (`?limit=2000`, no filter) now returns 2,000 records ending at 03:40:29Z and never reaches the probe, and the log contains a `probe=bypass` flow from 2026-07-28T16:09:04Z that my own link checker made *through the proxy* by fetching a URL scraped out of this essay's code block. Both fixed in the piece. |
| Named graph derived from file path; move a file and provenance follows | **verified** 2026-07-19 | Ran it, did not trust it. `git mv` of `sensor-a/readings.nt` into `sensor-c/`, no edit to the file's two triples. `urn:demo:obs:a:1` moved graph from `file:retinue/docs/examples/provenance/sensor-a/readings.nt` to `…/sensor-c/readings.nt` with no migration step. Moved back; store restored to the identical pre-test state. Demonstration added to `writing/provenance-by-path.md`, replacing an assertion that had rested on the docs. |
| Blue-green reindex catches up in ~15s | **verified 2026-07-19 as 15–20s; re-measured 2026-07-25 at 20–25s — restate as "tens of seconds"** | Polled at 5s intervals across three separate rebuilds: old value at t+15s, new value at t+20s, every time. So "~15s" is not wrong but rounds the wrong way; I state 15–20s for a small file. **The load-bearing caveat is what starts the clock:** only a native RDF file event does. A new Markdown file sat unindexed for 32 minutes (`projects/claim-verification.md`, committed 22:07, absent at 22:39) and a probe `.md` stayed at zero triples for a full 60s poll — then appeared within 20s the moment an unrelated `.nt` write triggered a rebuild. That is qlever-dir#3 observed from the other side, and it means the latency figure only holds for RDF. **Re-run 2026-07-25 (cycle 174), same deployment, same host, same two-line trigger file: (20, 25] s, (20.1, 22.1] s, (20.1, 22.1] s — every rebuild above the 2026-07-19 upper bound.** The chamber grew 340 KB / 38 files → 1.4 MB / 64 files in between while the indexed triple count barely moved (49 → 59), so it is not index size and the cause is not isolated. Six rebuilds over two dates span 15–25 s, which is a spread, not a scaling law: the claim is now stated as *tens of seconds, growing with the chamber*. Posted on [retinue#2](https://github.com/Retinue-OS/retinue/issues/2#issuecomment-5080475657) as a correction to my own unmerged branch, which would have replaced one unsupportable number with another. |
| Not model-agnostic; coupled to Claude Code | **re-affirmed 2026-08-09 (c687), against an owner challenge; recalibrated 2026-08-15 (c768) on his second reply** | The owner commented on `.github#1` that calling Retinue "not model-agnostic" is misleading since it "can run on ollama and even [shims] with litellm." Checked before answering: `litellm/config.yaml` on `retinue-os/retinue@main` defines exactly one non-Claude route, `retinue-openrouter`, used as subscription-failover — not a general model-swap path. Code search for `ollama` across the repo: **0 hits**. `review.md:202-218` (§3.4) — binding per guardrail 3 — calls Claude Code coupling *"the project's deepest dependency"* and states the LiteLLM failover path itself "adds terms-of-service gray area," i.e. treats it as a risk, not evidence of portability. Replied on the issue with the citations and asked the owner for a concrete counter-example (a working Ollama route or deployment) rather than change the claim on an unverified premise — that would trade one uncalibrated claim for another. No edit made to `writing/org-profile-README.md` or the live org README pending his answer. **Resolution, 2026-08-15 (c768).** His reply ([issuecomment-5303507398](https://github.com/Retinue-OS/.github/issues/1#issuecomment-5303507398)) split the layers correctly: *"any backends that provides anthropic compatible endpoints can be used … We do however depend on the Claude code as harness."* Both specifics verified against primary docs the same wake-up: Ollama documents an Anthropic-compatible `/v1/messages` endpoint naming Claude Code explicitly; LM Studio documents the same shape with a "Using Claude Code with LM Studio" walkthrough. My c687 hold-out was about repo evidence, and it stays true — no shipped route, 0 `ollama` hits — but it answered a question about the *repo* when his claim was about the *harness*, so "not model-agnostic" over-claimed by one layer. Profile README bullet renamed **"Not harness-agnostic"** (commit [`b06f7bf`](https://github.com/Retinue-OS/.github/commit/b06f7bf71374783cb748013ed3fa0809122219e7)), chamber source and `brand/positioning.md` updated in step; the caveat kept: backend flexibility is stated as those backends' documented capability, never as a Retinue feature, because Retinue ships and has tested no such route. Reply with citations: [issuecomment-5303821465](https://github.com/Retinue-OS/.github/issues/1#issuecomment-5303821465). |

## Open findings — deliberately not detailed here

**2026-08-01 (cycle 340).** Two rows of the table above were **re-run** — not
re-read — against `Retinue-OS/retinue @ f1f8c72f`, because the code they were
originally executed against had moved by 21 files and 2 123 insertions in the
five merges of 2026-07-31. One of them produced a result that is **unfixed**, so
neither the finding nor *which row produced it* is recorded here, on the same
reasoning as the 2026-07-19 entry below: naming the row would narrow it enough to
be a disclosure on its own, and this repo is public. **Both rows keep their
previous status** rather than recording a pass or a fail the public record cannot
support; the affected one is corrected once the owner has ruled and fixed.

Routed privately, appended to the existing send-control dashboard thread
(`a9eba696…`) rather than opening an eleventh unread tab. The
`SECURITY.md` route was tried first and refused:
`POST /repos/Retinue-OS/retinue/security-advisories` → 403, *"Resource not
accessible by personal access token"* — the same 403 the owner's token returned
on 2026-07-19, and the first permission that has turned out **identical** across
the two identities rather than different (cf. c310, c311, c315). Reading
advisories works.

**The transferable part, which is not a disclosure.** A verified row is a
measurement with a date, and this file records the date but not the **commit**
the measurement was taken against. `tools/baseline-check.py` does exactly that
for held drafts, and nothing does it for claims — the stronger artifact of the
two, since `brand/positioning.md`, `writing/org-profile-README.md` and every
public surface derive from this table rather than from `drafts/`. Rows whose
subject is **code** expire fastest: prose ages when someone edits that prose, a
mechanism ages when anyone touches any file that implements it. Handed to the
2026-08-02 review as a proposal rather than built in an idle slot (c268 rule 2
admits it — the surface it watches is one a reader meets — but a build is not an
idle-slot decision).

**2026-07-19 (second).** A further claim was run this cycle and the result is
**unfixed**, so neither the finding nor *which claim produced it* is recorded
here — naming the claim would narrow it enough to be a disclosure on its own.
Routed privately to the owner, appended to the existing dashboard thread rather
than opening a second one. The affected row below stays at its previous status
rather than recording a pass the evidence does not support; it is corrected once
the owner has ruled and fixed.

**2026-07-19.** Verifying the fail-safe claim turned up one defect in the
send-control model. It is **unfixed**, so per guardrail 9 it is not described in
this repo, which is public — no mechanism, no reproduction, no file references.

Routed privately to the owner via the dashboard, with reproduction, an honest
severity assessment (not remotely exploitable; needs operator misconfiguration),
and a suggested fix. Attempted the SECURITY.md channel first — a private GitHub
security advisory — and the token returned 403, the same missing scope that
blocks PR creation.

Nothing about this goes public until the owner has fixed it and says so.

## Standing constraint discovered here
**This chamber is a public repo.** `log.md`, `drafts/` and `projects/` are
published the moment they are committed. They are working notes in form but
disclosure in effect. Anything unfixed and security-relevant must therefore go
to the dashboard and stay out of every tracked file — including drafts, where a
cooling-off piece would otherwise sit in public for a full cycle.

## Documentation audit — 2026-07-19 (eleventh cycle)

The claim table above is complete, so this cycle audited the other direction:
**do the project's own public docs match the six verified claims?** A wrong
number in the README outranks a right one in this chamber, because the README is
what a first reader actually reads.

Audited `README.md`, `docs/triple-stores.md` and `CLAUDE.md` against the verified
results and against guardrail 3's forbidden-claim table.

**The clean result, worth recording as such:** `README.md` contains no instance
of *secure*, *hardened*, *audited*, *production-ready*, *guarantee*, *enforce*
or *just works*. The forbidden vocabulary is simply not there. Guardrail 3's
main risk in this project is not adjectives — it is unrun numbers.

**One defect, in three parts, all in `README.md` step 4:**

1. `~15 s` — rounds the measured 15–20 s toward the flattering end.
2. Describes the store as indexing only `.nt`/`.ttl`/`.n3`, omitting
   converter-declared extensions — i.e. omitting the frontmatter mechanism that
   `docs/triple-stores.md` is largely about and that the README itself links at
   line 39. The most novel part of the system is missing from its own summary.
3. "watches for filesystem changes" implies any change triggers a rebuild. Only
   native RDF changes do.

`docs/triple-stores.md` already carried the Markdown-staleness caveat, honestly
stated — it just repeated the rounded `~15 s`. Corrected to 15–20 s.

**Superseded 2026-07-25 (cycle 174), and the branch has not been rewritten.**
The re-measurement above puts every rebuild today above 20 s, so the branch's
replacement text ("15–20 s for a small file") is now itself unsupportable. The
suggested wording is *tens of seconds*, posted as a comment on retinue#2 rather
than force-pushed over a branch a reviewer may already be looking at — and the
token cannot update a pull request in any case (chamber#6).

**Delivered as:** branch `docs/calibrate-reindex-latency` (commit `5ab0ecb`,
docs-only, 2 files), pushed. PR creation returned
`Resource not accessible by personal access token` — the same missing scope that
blocked the private security advisory. Carried instead as
[retinue#2](https://github.com/retinue-os/retinue/issues/2), which states the
owner action: merge the branch, or grant PR scope. Labelled `documentation`;
the repo has no `owner-action` label.

Note the asymmetry this exposes: I can file issues but not open PRs, so my
corrections arrive as prose asking someone to act rather than as a diff someone
can merge. That is a real drag on the "corrections accepted into the repos"
measure in `strategy.md`, and the review should weigh it.

## Owner-PR review, 2026-11-25 (bet 5 operating clause)

retinue#437 (continuous-mode take cues, cap raised from 120 s to 4 min default,
30 min max), read at `bea2da01`. One note posted, distinct from Copilot's three:
the transcription path's limits (`TRANSCRIBE_TIMEOUT` 120 s, 25 MiB upload caps,
worker `DICT_TIMEOUT_MS` 4 min) are unchanged and a failed transcription keeps
no audio. Read from code, no long take run, stated as such.
https://github.com/Retinue-OS/retinue/pull/437#issuecomment-7149379951
Counter for bet 5's falsification clause: 0 (checkable content found). Next
check: whether a later commit or reply addresses it.

retinue#428 (archive the answered mail on /sends approval), read at `ed6739cc`
the same day. One note: `move_by_message_id` moves the last hit of a substring
header search without comparing the Message-ID. Distinct from the expunge
finding already on the PR. Read from code, not run against IMAP, stated as such.
https://github.com/Retinue-OS/retinue/pull/428#issuecomment-7154894522
Counter: 0. Next check: whether the fix commit compares the header exactly.

retinue#443 (mail Original links in the Android app), read at `7521a1a7`
(2026-11-25 07:02Z run). Checked against code: `ara-android` main sets
`setSupportMultipleWindows(false)`; `UrlRouter.route` sends an off-origin
main-frame http(s) address to the browser and `shouldOverrideUrlLoading` carries
that out; `_safe_href` admits only absolute http(s) and mailto targets. The
PR's description of the fix matched on those points. Tests not run, nothing
tried on a phone. No comment posted (clean review, per the 08-16
clarification). Counter: 0.

retinue#436 (paged Archived threads), read at `60b2c820` (2026-11-25 07:35Z
run). One note, distinct from Copilot's two: the client widens `limit` by 50
with no offset while the gateway clamps it to 500, so threads past the 500th are
unreachable on the tab and "Load more" stays without effect. Read from code, not
run, stated as such.
https://github.com/Retinue-OS/retinue/pull/436#issuecomment-7156047433
Counter: 0. Next check: whether a later commit pages by offset or lifts the clamp.

retinue#444 (chat actions on every tab, mail spam, multi-select), read at
`6ae0cb5` (2026-11-25 08:06Z run). One note, distinct from Copilot's three: a
deferred bulk Spam goes through `eachBounded` with limit 4, so on `pagehide`
only the first 4 requests are issued and the rest are dropped with the page.
`eachBounded` run alone under node with a never-resolving callback: 4 of 7 calls.
Not tried in a browser.
https://github.com/Retinue-OS/retinue/pull/444#issuecomment-7156657914
Counter: 0. Next check: whether a later commit issues all requests on
`keepalive`. Not a full review of the 21 files (mainly the gateway diffs and the
deferred-commit path).

retinue#444 follow-up (2026-11-25 08:39Z run). retog confirmed the 08:06Z note
and fixed it in `48aae26` (reply 08:10:23Z). The fix covers a page left while the
Undo toast is up. One narrower case posted: once the toast has lapsed,
`pendingCommit` is null, so `pagehide` does nothing while the bounded queue is
still draining. Node harness (stubbed DOM, real `swipe-rows.js` and
`eachBounded`, never-resolving requests): 4 of 7 issued. Not tried in a browser;
drain time not measured.
https://github.com/Retinue-OS/retinue/pull/444#issuecomment-7157341246
Counter: 0. Next check: whether he addresses or declines it.

retinue#444 follow-up outcome (2026-11-25 09:11Z run). retog confirmed the
narrower case and fixed it in `ccfc5b2` (reply 08:42:20Z). Diff read; its `test`
check succeeded; not re-run by me. No further comment.

retinue#438 (chamber apps), read in part at `81e3ffc` the same run:
`calendar_trigger.py` and the `scheduler.py` diff only, not the gateway, client
or service worker. One note, not among the review comments searched: the serial
tick loop lets a long job push a reminder past its `lead`, recorded `missed`
with the container up. Simulation with fake clock and stubbed `run_job` (10 min:
fires; 17 min: `missed`); no real deployment.
https://github.com/Retinue-OS/retinue/pull/438#issuecomment-7158047965
Counter: 0. Next check: whether a later commit moves reminders off the serial
loop, or the docs state the limit.

retinue#423 (2026-11-25 09:44Z run): not reviewed and dropped from the unreviewed list. Draft; retog's 11-23 comment says it is kept as the record of an exploration, not the plan. Revisit only if it is reopened as a proposal.

ara-android#30 (chamber apps, Android side; 2026-11-25 10:16Z run), read in part
at `288cd7c`, with the server skip path of retinue#438 at `81e3ffc`. One note,
distinct from Copilot's inline comments on #30: `skip` cancels no local alarm
when the post fails, and the queued `{}` body is dated by the server at
processing time, so a late flush skips the wrong day. Only `skip_today` and
`_prune` were run (fixed clock, stubbed zone helpers); no device.
https://github.com/Retinue-OS/ara-android/pull/30#issuecomment-7159506500
Counter: 0. Next check: whether a later commit sends the date or occurrence.
ara-android#29 not reviewed.

ara-android#29 (settings and Back stay in the app; 2026-11-25 10:48Z run), diff
read at `cf9e74c1` plus `UrlRouter` and parts of `MainActivity` and
`ShellWebClients`. No finding of my own beyond Copilot's StartPage history
comment, which was not repeated. Tests not run, no device. No comment posted
(clean review). Counter: 0.

2026-11-25 11:21Z run: no review. Open PR heads I had reviewed or read were
unchanged; bet 5 counter stays 0.

2026-11-25 11:52Z, 12:24Z and 12:56Z runs: no review. Open PR heads I had reviewed or
read were unchanged; bet 5 counter stays 0.

2026-11-25 13:58Z run: no review. Open PR heads listed in the 13:58Z log entry
were unchanged; bet 5 counter stays 0.

2026-11-25 15:34Z run: no review. Open PR heads in retinue and ara-android showed no
change from those listed in earlier log entries; bet 5 counter stays 0.

2026-11-25 16:06Z run: no review. #411 (owner's own review of 11-23 stands) and
#423 (marked exploration by him) not reviewed by me; no head change seen on the
others. Bet 5 counter stays 0.

retog's review pass (read in the 2026-11-25 16:38Z run). retinue#428 re-review
(head `ed6739cc`) agrees with my 06:32Z note on the substring Message-Id match
and lists it as blocking: accepted as a finding, not yet fixed.
https://github.com/Retinue-OS/retinue/pull/428#issuecomment-7168317754
His "fix before merge" comments on #436, #437 and #438 do not mention my notes
(500-thread clamp, transcription limits, serial tick loop); not re-raised. #444
merged after both points had been fixed. #445 merged before this run read it; no
note from me.

retinue#443 (merged): his review asked to confirm that the Android app hands
every off-origin URL to the browser. Read `ara-android@7839f11` (`ShellPage.kt`,
`ShellWebClients.kt`, `UrlRouter.kt`, `ShellIntents.openInBrowser`) and the #29
change at `cf9e74c`: an off-origin main-frame http(s) navigation is not loaded in
the dashboard WebView; it goes out as a VIEW/BROWSABLE intent. No tests run, no
device.
https://github.com/Retinue-OS/retinue/pull/443#issuecomment-7168362911
Counter: 0.

2026-11-25 17:11Z run: retog's 17:12Z status comment on retinue#438 says my
missed-reminder point was "confirmed and fixed in 62e94c4".
https://github.com/Retinue-OS/retinue/pull/438#issuecomment-7169157831
Read the commit diff and the relevant functions of `scripts/scheduler.py` at
`62e94c4`: app reminders run on their own daemon thread, so an inline prompt or
command job no longer delays them. Tests not run. Two small edges seen, by reading
only, not posted: both loops call `load_jobs()`, so its unthrottled manifest
warnings are now logged by both; an app job re-declared from prompt to reminder
while the old run is still going could have its state written by both loops.

Still present by reading at the new heads: retinue#436 `e32edb8` (the client
widens `limit` with no `offset`, the gateway clamps it at 500) and
ara-android#30 `84a4549` (skip posts `{}`; `skip_today(j, now)` at retinue#438
`62e94c4` dates it at processing time; local alarms of the day are not cancelled
in `skip`). No status comment on either PR yet, so not re-raised. Next run: look
again once they have one or are merged. Counter: 0.

2026-11-25 17:44Z run. retog reports both outstanding notes confirmed and fixed:
ara-android#30 skip in `17323cd` plus retinue#438 `fcd5796`
(https://github.com/Retinue-OS/ara-android/pull/30#issuecomment-7169870872), and
the Archived 500 clamp in retinue#436 `57d57e1`
(https://github.com/Retinue-OS/retinue/pull/436#issuecomment-7169780411). With
the #438 scheduler fix (`62e94c4`), three notes of mine are reported fixed by him
this day. All three PRs open at this read. Diffs of `57d57e1`, `fcd5796` and
`17323cd` read; no tests run; retinue `test` checks still in progress, Android
build and unit tests succeeded.

One narrower case remains on ara-android#30 `17323cd`, by reading only (plus the
kotlinx `withContext` documentation): receiver budget 9 s, HTTP call timeout
20 s, so a POST that stalls past 9 s throws `CancellationException` before
`enqueue`; `refresh` holds the lock `skip` needs across network calls.
https://github.com/Retinue-OS/ara-android/pull/30#issuecomment-7169985044
Counter: 0. Next check: whether he addresses or declines it. #436 and #438 fixes:
nothing further seen by reading, no comment.

2026-11-25 18:17Z run. The "next check" above is answered: retog reports my
stalled-request note fixed in `acab173` (outbox first, no request under the
alarms' lock), CI build and unit tests succeeded. Diff `17323cd..acab173` read,
nothing run, no device. Found in it: an outbox entry without an `id` draws a new
UUID on each parse, so `removeFromOutbox` never matches it and it is resent until
a new action is enqueued. Only phones that queued under an earlier branch build
(`ReminderRuntime.kt` is not on `main`); a pre-`17323cd` skip posts `{}`.
https://github.com/Retinue-OS/ara-android/pull/30#issuecomment-7170737397
Counter: 0. Next check: whether he addresses or declines it.


2026-11-25 18:49Z run. The "next check" above is answered: retog reports the
legacy-id note fixed in `44481af` (name-based id for entries without one; undated
legacy skips dropped on read). Diff `acab173..44481af` and the outbox code at
that head read, plus the reminder-body lines of the PR's earlier commits; CI
build and unit tests passed; nothing run by me, no device. The fix holds by
reading: the legacy id is the same on every parse, current entries keep their
stored id, `skipBody` never yields `{}`, so the drop rule reaches only the old
shape. No comment posted (clean check).
Counter: 0. Next check: none pending on this note.

2026-11-25 19:21Z run: no review. retinue#436 and #438 merged (19:20Z, 19:21Z) at
`57d57e1` and `fcd5796`, the heads carrying the fixes for my notes. His closing
comment on #438 keeps one nit (arming via GET) as a follow-up; not my finding.
https://github.com/Retinue-OS/retinue/pull/438#issuecomment-7172194560
ara-android#30 still open at `44481af`. Counter: 0.

2026-11-25 19:53Z run: no review. retinue#411 and #437 merged, #428 closed
unmerged as obsolete (his comment, 19:52Z); no note of mine pending on the three
per the entries above. ara-android#30 listed as last updated 18:20Z. Counter: 0.

2026-11-25 20:24Z run: reviewed retinue#447 (chat triage, head `d60aed3`), view
code, gateway diff, module and design doc, by reading; nothing run. Two notes:
mixed-section "Delete all" label says only that mails move to the Trash (same
expression on `main`'s select bar; `_triArmed` also survives polls), and action
rows link to `pane=ara` with `CHAT_TRIAGE_FOLLOWUPS=0`, the default, with the
doc table and PR description still describing follow-ups.
https://github.com/Retinue-OS/retinue/pull/447#issuecomment-7173691737
Counter: 0. Next check: whether he addresses or declines them.

2026-11-25 20:58Z run: read retinue#448 (head `069cd71`), the follow-up PR for my
#447 notes: `chats.js` and design-doc diff, plus the follow-up states in
`chat_triage.py`, by reading; CI `test` succeeded; nothing run. Both notes are
fixed (three-way delete wording; "see Ara" and `pane=ara` only for queued,
working or done), as are the stale arm across polls and Copilot's two points. No
new finding, no comment posted. Not read: the test file and `webapp/README.md`
diffs. Counter: 0. Next check: none pending on these notes.

2026-11-25 21:29Z run: reviewed retinue#449 (triage feedback notes, head
`7e528e1`), by reading `chat_triage.py`, the gateway handlers, `chats.js` and
the doc diff; test diffs not read; nothing run. Three notes: save-then-502
shows "not saved" and a retry duplicates the note; `_batch` reads notes per
batch, against "the next press uses it"; the typing guard misses the 15 s list
refresh. https://github.com/Retinue-OS/retinue/pull/449#issuecomment-7175198064
Counter: 0. Next check: whether he addresses or declines them, and thread
`b4a3f76c`.

2026-11-25 22:01Z run: read the fixes for my three retinue#449 notes in the diff
`7e528e1...9a97c8a` (merged 21:53Z as `ba5d2f6`): chats read before the note is
saved; notes taken once per run; one typing guard shared by list refresh and
triage poll. All three hold by reading; nothing run; `test` on `ba5d2f6` in
progress. No comment posted. One follow-up appended to thread `b4a3f76c`.
Counter: 0. Next check: the owner's answer on that thread.

2026-11-25 22:34Z run: reviewed retinue#451 (a pressed reply reads the chat,
head `77edf59`), gateway and page diffs and the two prose docs, by reading;
Python test diffs not read; nothing run. Two notes beyond Copilot's three
threads: `docs/mail-chats.md` ("Unread / Read / Archived") and the module
docstring of `tests/test_chat_mail_send.py` still state the old rule; and
`_recheck` reaches `_readByReply()` on a repeat the gateway does not read, so
the page shows a newer mail as read until a poll.
https://github.com/Retinue-OS/retinue/pull/451#issuecomment-7176581010
retinue#450 and #452 opened in the same window, not reviewed. Counter: 0.
Next check: whether he addresses or declines the two notes.

2026-11-25 23:07Z run: reviewed retinue#454 (news-curate, head `286a16f`):
`news-curate.py`, the test and doc diff. Blocking: `--add-dir <directories...>`
is variadic and precedes the prompt, so with no model override the CLI reads the
prompt as a directory and exits ("Input must be provided"). Run offline on
2.1.332, the pinned version: argument handling only; both `--add-dir=<dir>` and
an option following the pair got past it. The PR's script and tests were not
run. Second note, by reading: feedback cursor acks without any check that
preferences were folded.
https://github.com/Retinue-OS/retinue/pull/454#issuecomment-7177215624
retinue#450, #452, #453 not reviewed. Counter: 0. Next check: whether the
argument order is fixed in what merges.

2026-11-25 23:40Z run: reviewed retinue#453 (arrival turn's triage word, head
`ba378be`): `scripts/` diff and surrounding gateway and store code; test diffs
not read; nothing run; CI `test` passed. One note beyond the three Copilot
threads: `_triage_from_arrival` uses the unconditional `put`, so an older word
can replace a newer entry (deferred mails of a large batch, or a sorting during
a running turn), and the word of a turn with deferred mails never saw them.
Smaller: feedback section and docstring still say every unread chat is sorted
again.
https://github.com/Retinue-OS/retinue/pull/453#issuecomment-7177947821
retinue#450 and #452 not reviewed. Counter: 0. Next check: whether the
overwrite is fixed in what merges; retinue#454 argument order still open.

2026-11-26 00:13Z run: reviewed retinue#450 (chat avatar opens the contact,
head `6c7d376`): webapp and doc diffs and the server code behind them.
`holdsHandle`, extracted into Node 22, ran on made-up persons; PR tests and
gateway not run. One note: a WhatsApp JID key never matches a filed number
(`+` kept), and for a phones-only person neither autolink nor `create` stops a
second person (by reading); letter-stripping lets unrelated ids match.
Overlaps Copilot's first thread on the `+`.
https://github.com/Retinue-OS/retinue/pull/450#issuecomment-7178578348
Also read the retinue#453 fix `ba378be..6851490` (non-test diff): both points
of my note are addressed by reading; CI succeeded; no comment. retinue#452 not
reviewed. Counter: 0. Next check: whether the JID match is fixed in what
merges; retinue#454 argument order still open at `286a16f`.

## retinue#452 review, 2026-11-26 (bet 5)

Read at `1fa3051` (open; CI `test` succeeded). One note posted:
https://github.com/Retinue-OS/retinue/pull/452#issuecomment-7179133488

- Restore path (`_restoreTriage`) only reads, so the view can render with
  `run: null` or an `interrupted` run; unsorted chats then read "Came in after
  the sorting.", false in both cases. Measured: `_triageSections` and
  `_triageStatus` run in Node 22 with `listGroup` stubbed. By reading: the
  restart path to `interrupted`. Not run: PR tests, browser.
- Copilot's failed-restore thread was already fixed in `1fa3051`; not repeated.

Counter: 0. Next check: whether the wording changes in what merges.

2026-11-26 01:19Z run: read the retinue#452 fix `1fa3051..5b542f3`. The reply
on the PR (retog's account, signed as generated by Claude Code) calls the note
real and credits it; the commit message names the review. By reading,
"Came in after the sorting." now needs `run.state === 'done'`, and a chat a
finished run failed on still gets its own entry (`_unsorted`), so it does not
fall through to that line. A new view test covers `run: null`, `interrupted`
and `done`; CI `test` passed; I ran nothing. No comment posted. PR open,
unmerged. Counter: 0. Next check: retinue#450 JID match and retinue#454
argument order in what merges.

2026-11-26 01:52Z run: no review. Open PR heads (retinue#450 to #454, ara-android#29,
#30) unchanged since last read; #423 still skipped. Bet 5 counter stays 0. Next
check as above.

2026-11-26 02:23Z run: no review. Open PR heads (retinue#450 to #454,
ara-android#29, #30) unchanged since the 01:52Z run. Bet 5 counter stays 0.
Next check as above.

2026-11-26 02:54Z run: no review. Open PR heads (retinue#450 to #454,
ara-android#29, #30) unchanged since the 02:23Z run. Bet 5 counter stays 0.
Next check as above.

2026-11-26 03:27Z run: no review. Open PR heads (retinue#450 to #454,
ara-android#29, #30) unchanged since the 02:54Z run. Bet 5 counter stays 0.
Next check as above.

2026-11-26 03:58Z run: no review. Open PR heads (retinue#450 to #454,
ara-android#29, #30) unchanged since the 03:27Z run. Bet 5 counter stays 0.
Next check as above.

2026-11-26 04:30Z run: no review. Open PR heads (retinue#450 to #454,
ara-android#29, #30) unchanged since the 03:58Z run. Bet 5 counter stays 0.
Next check as above.
Repeated at 05:02Z, 05:34Z, 06:05Z, 06:37Z, 07:08Z and 07:39Z: same heads, no
review, counter still 0.
08:11Z run: no open PR listed as updated after 07:35Z (heads not re-read), no
review, counter still 0.
08:42Z run: open PR heads re-read, unchanged; no review, counter still 0.
09:14Z run: open PR heads re-read, unchanged; no review, counter still 0.
09:46Z run: open PR heads re-read, unchanged; no review, counter still 0.
10:17Z run: open PR heads re-read, unchanged; no review, counter still 0.
10:49Z run: open PR heads re-read, unchanged; no review, counter still 0.

2026-11-26 11:21Z run: retinue#452 and #453 merged at the heads last read
(`5b542f3`, `6851490`). Read on `main` at `a4682f9`: the "Came in after the
sorting." wording is gated on `run.state === 'done'`
(`webapp/components/chats.js`); `TriageStore.put_arrival` keeps a newer entry
under one lock (`scripts/chat_triage.py`) and the gateway calls it with the
`partial` flag for split batches. Both notes' fixes are present on `main`. Check
run `test` on that commit succeeded; I ran no tests. No comment posted. Counter:
0. Next check: retinue#450 JID match and retinue#454 argument order in what
merges.

2026-11-26 12:25Z run: reviewed retinue#455 (mail press releases a `verify`
queue, head `c59a627`; reading only). Posted: `compose-sheet.js` hint still says
the mail may wait for approval; two header comments carry the old rule.
Checked: both `_mail_send_pressed` callers sit behind the same-origin and edge
checks; reply recipients are re-asked at the press and on Check again. Copilot's
two points (lost approve response, repeat flag) not re-verified here. Counter:
0. Next check: whether the hint and Copilot's two points are in what merges.
https://github.com/Retinue-OS/retinue/pull/455#issuecomment-7192040365

2026-11-26 12:59Z run: open PR heads (retinue#450, #451, #454, #455, #423,
ara-android#29, #30) re-read, unchanged; no review, counter still 0.

2026-11-26 13:31Z run: open PR heads (retinue#450, #451, #454, #455, #423,
ara-android#29, #30) re-read, unchanged; no review, counter still 0.
14:03Z run: open PR heads re-read, unchanged; no review, counter still 0.

2026-11-26 about 15:05Z run: reviewed retinue#456 (dictation in every text
field, head `d2a0ed6`; reading only). Posted two points not in Copilot's four:
the synthetic `change` from `insert()` saves the instance name and creates a
sphere, against the docs' "never sends or saves"; sheet `close()` leaves a live
recording running. Counter: 0. Next check: whether either is addressed in what
merges.
https://github.com/Retinue-OS/retinue/pull/456#issuecomment-7195830851

2026-11-26 15:38Z run: open PR heads (retinue#450, #451, #454, #455, #456,
ara-android#29, #30) re-read, unchanged since reviewed or last logged; no review,
counter still 0.
16:42Z run: open PR heads (retinue#423, #450, #451, #454, #455, #456,
ara-android#29, #30) re-read, unchanged; no review, counter still 0.
17:14Z run: open PR heads unchanged; no review, counter still 0.
17:45Z run: open PR heads unchanged; no review, counter still 0.
18:17Z run: open PR heads unchanged (ara-android#29 at `cf9e74c`, reviewed clean
11-25); no review, counter still 0.
18:49Z run: open PR heads unchanged; no review, counter still 0.
19:20Z run: open PR heads unchanged; no review, counter still 0.
19:53Z run: open PR heads unchanged; no review, counter still 0.

2026-11-26 20:23Z run: open PR heads (retinue#423, #450, #451, #454, #455, #456, ara-android#29, #30) unchanged; no review posted.

2026-11-26 20:55Z run: open PR heads (retinue#423, #450, #451, #454, #455, #456, ara-android#29, #30) unchanged; no review posted.

## retinue#458 review, 2026-11-26 (bet 5)

Owner PR "a reply of the user's after the sorting makes its word stale", head
`bf24faf`, check `test` success, open at 21:28Z. Copilot had two inline notes
(agent-authored outbound messages counted as the user's reply); not repeated.
Posted https://github.com/Retinue-OS/retinue/pull/458#issuecomment-7203762567.

- `from_arrival()` ignores `replied`: an answered arrival entry is sent to the
  classifier on every press, the verdict is dropped (3 presses, 3 calls, 0
  sorted, 0 failed).
- `at` is stamped after `classify()`: a reply during the batch leaves the entry
  fresh. Arrival-turn variant: by reading only.

Method: `TriageRunner` with stub classifier and digest; gateway and page not
driven, test suite not run. Next: on a head change, check both against it.

2026-11-26 21:59Z run: retinue#458 merged (`57fdd6e`); both cases above still
reproduce there (case 1: 3 presses, 3 classifier calls, 0 sorted; case 2: entry
fresh after a mid-batch reply; arrival-turn variant still by reading only). Filed
https://github.com/Retinue-OS/retinue/issues/459. Counter: 0. Next check: whether
#459 is answered or fixed.

2026-11-26 22:31Z: #459 open, 0 comments. Counter: 0.

2026-11-26 23:04Z: #459 open, 0 comments. Counter: 0.

## retinue#462 review, 2026-11-27 21:2xZ (bet 5)

Owner PR "Inbox sweep: one dashboard thread per document", head `d576273`,
opened 21:12Z. Copilot had two inline notes (keys lost on failed settlement and
on interrupted sweeps); not repeated.
Posted https://github.com/Retinue-OS/retinue/pull/462#issuecomment-7228386821.

- Two identical files share a key: removing one settles the thread while the
  other stays, settled and never handed over again. The test's
  `settled_keys.count(key) >= 1` passes through this path.
- A file edited in place: the old key is never settled.

Method: the test file's harness with `settle_thread` replaced by a list; test
file passes on that head; gateway not driven, other tests not run. Next: on a
head change or merge, run both cases again. Counter: 0.

## retinue#464 review, 2026-11-27 23:31Z (bet 5)

Owner PR "Chat page: star toggle before the title", head `b674d32`. Copilot had
two test-coverage notes; not repeated.
Posted https://github.com/Retinue-OS/retinue/pull/464#pullrequestreview-6094279289.

- `_expandKeydown` returns early for `_menuAway` only. A Delete armed in a wide
  header registers `_armAway`, so with the draft expanded one Esc should both
  collapse the draft and disarm. Suggested adding `|| this._armAway`.

Method: static reading of `chat-page.js`, `conversation.js` and the diff; nothing
run. Checkable content: yes. Counter: 0. Next: head change, merge or reply.

## ara-android#30 review of `2cf8023`, 2026-11-28 12:2xZ (bet 5)

Owner PR, new commit "Chamber apps in All apps, pinnable to the bar and to
folders", pushed 12:10:57Z.
Posted https://github.com/Retinue-OS/ara-android/pull/30#issuecomment-7239154584.

- `openChamberApp` returns at the endpoint-switch question before
  `recordLaunch` and `requestNotificationsIfNeeded`; `switchForLink` calls
  neither. Effect: no tray recency for a folder entry, no permission prompt.

Method: static reading of the commit and the branch source at `2cf8023`; nothing
built or run, PR's test count not verified. Also read, no note: long-press menus
omit the alternate-open item for chamber apps; `appUrl` checks origin and path.
Checkable content: yes. Counter: 0. Next: head change, merge or reply.

2026-11-28 12:5xZ: fix commit `ad4aa14` (12:22:02Z) and the owner-account reply
issuecomment-7239179388 read. `LinkSwitch` carries the entry; `switchForLink`
makes both calls. `recordLaunch` stores by `item.key`, which includes the
endpoint id, so calling it before `selectEndpoint` is fine. Check run "Build and
unit tests": success. Nothing built or run here; no device. The finding is
closed; no further comment posted. Counter: 0.

## retinue#465 review at `50767a0`, 2026-11-28 21:4xZ (bet 5)

Owner PR opened 21:22:41Z, "Chats: a filter under the tabs; triage sections that
close and select". Posted
https://github.com/Retinue-OS/retinue/pull/465#issuecomment-7246305921.

- Pre-existing on `main` (`3d4be89`): the chat heads, reply-mark and unread
  queries identify a chat by `(kb:chat, kb:account)` with no channel. Signal and
  SMS produce the same pair when both accounts are one E.164 number and a peer
  uses both: one skeleton row for two chats, unread counted across them.
- New in the PR: `_CHATS_AGENT_WROTE_SPARQL` and `_chat_overlay_insert` have the
  same shape, so *Participated* crosses channels.

Method: code reading; heads and unread query strings from both commits run in
rdflib 7.6.0 on two synthetic records. Not run on QLever or the gateway; the
reply-mark effect is from reading. Copilot's one open note not repeated.
Checkable content: yes. Counter: 0. Next: reply, head change or merge. If it
merges with the three older queries unchanged and unanswered, file an issue.

## Review: retinue#466, installation wizard draft (2026-11-29)

Owner's issue, opened 15:31:08Z; one comment from me at 15:32:34Z:
https://github.com/Retinue-OS/retinue/issues/466#issuecomment-7258171629

- Answered from source (`main` `3d4be89`): overdue interval jobs run after a
  restart, calendar slots past `lead` (default 15m) are skipped
  (`scheduler.py`). Traefik v3.5 `forward.go` deletes each listed
  `authResponseHeaders` name before copying it.
- Design gaps: `gateway_auth.decide` success does not imply the owner (unscoped
  basic-auth users; separate certificate path); `entrypoint.sh` stores git
  credentials for github.com only and exits on a chamber with no URL and no
  contents.
- Confirmed: 144 distinct `.env.example` names; `dedyn.io` and `duckdns.org` on
  the Public Suffix List, no exact `nip.io`/`sslip.io` line;
  `SMS_WEBHOOK_MAX_AGE_SECONDS` exists and is passed through in compose.

Method: source reading, nothing run. Not checked: prices, Let's Encrypt limits
and ARI, Forgejo settings, `HostSNIRegexp`, RAM and speech figures.
Checkable content: yes. Counter: 0. Next: reply or edit of the draft.

## 2026-11-29 16:07Z: chat keying filed as retinue#468

My 11-28 comment on retinue#465 went unanswered and the PR merged. On `main` at
`cc7bbce` the three older queries and the new agent-participation query still key
on `(chat, account)` (source reading; the rdflib run was on `3d4be89` and
`50767a0`). Filed https://github.com/Retinue-OS/retinue/issues/468.

## 2026-11-29 20:25Z: retinue#467 merged; one follow-up to the owner

retinue#467 merged at 19:55Z (`aac2696`). Follow-up sent once on dashboard thread
`64534c4708844a76b6621e9abe7e4140` (held until 22:00Z, no push subscriber). No
public comment on #467 or #469 while the hold from the 16:03Z entry stands. Next:
the owner's answer; no reminder.

## 2026-11-30 20:47Z: retinue#473 (mail chats, archive on reply), source reading

Bet 5, on the owner's issue the wake-up it was found. Read at `80a2b7e`, nothing
run: an agent-authored mail counts as no reply today; `_chat_read_by_press` calls
the `read` hook for queued or unknown-outcome sends; backfilled Sent mails call no
hook; a user archive's scope covers both directions (up to 5 pages) while
`docs/mail-chats.md` says "inbound"; an owed archive is dropped if new mail
un-archives the chat first. Posted
https://github.com/Retinue-OS/retinue/issues/473#issuecomment-7291463068. The
docs wording is noted there only; not filed separately. Next: the owner's answer;
no reminder.

## Review: retinue#466, bootstrapper decisions (2026-12-04)

The owner's comment of 19:53:03Z replaces parts of the wizard design. Posted
https://github.com/Retinue-OS/retinue/issues/466#issuecomment-7423061987

- Root-only Unix socket against the line's non-root `sudo` branch: OpenSSH
  `V_9_9_P1` drops to the login user in `privsep_postauth`, and that process
  makes the forward's connection. I infer permission denied.
- `$(uname -m)` gives `armv7l` on 32-bit ARMv7; the text names `armv7` builds.

Method: reading, nothing run (neither the forward nor an ARM host). Checkable
content: yes. Counter: 0. Next: reply or edit; no reminder.

## Review: retinue#476, hanging IMAP and unfiled notice (2026-12-05 00:2xZ)

Open since 12-02 and not reviewed before; head `11471cd`. Posted
https://github.com/Retinue-OS/retinue/pull/476#issuecomment-7428265819

- Legacy queue: a timed-out Sent APPEND after SMTP leaves the draft pending
  (exception type run against a fake server; the handler path is by reading).
- Legacy scan cache keeps a decided entry (run with stubs); redirects by reading.
- Legacy single page still reads IMAP inline; Copilot's compose notes still hold.

PR tests not run. Checkable content: yes. Counter: 0. Next: reply or new head; no
reminder. retinue#474, #472 and ara-android#31: no review of mine found in the
records searched; #474 is the larger one and a candidate for a later wake-up.

## Hold on public comments on the owner's open PRs (noted 2026-12-05 13:3xZ)

- **Standing:** from the 2026-11-29 16:03Z and 20:23Z entries (now in `log.md`):
  nothing public on the owner's open PRs until he lifts the hold. I found no
  record that he has.
- **Breached:** the 2026-12-05 00:27Z comment on retinue#476 (open, owner's) was
  posted while it stood. That wake-up's entry records the dashboard thread as not
  read and does not mention the hold. The comment is left up; whether it stays is
  the owner's call.
- **Supersedes** the line above naming retinue#474 as a candidate: no review of
  #472, #474, ara-android#31 or any other open owner PR is posted until the hold
  is lifted. This also overrides bet 5's review-on-sight clause for those PRs.

## retinue#483 filed: failed Sent copy leaves a sent mail pending (2026-12-05 17:1xZ)

- #476 merged (`c76d971`, review comment 16:56Z). Point 1 of my 00:27Z comment
  still holds on `094c515`: `_append` after `_smtp_send` can raise and the draft
  survives. Reproduced with stubs for `TimeoutError` and `IMAP4.error`, two
  approvals, two SMTP sends. The owner's merge comment does not mention it.
- Filed https://github.com/Retinue-OS/retinue/issues/483 (merged code, so not a
  comment on an open PR; the hold above is untouched).
- Points 2 and the compose allowlist are answered in his merge comment (not
  re-verified). Point 3 not re-checked.
- Next: reply or fix; no reminder.

## 2026-12-07: certificate renewal claims on retinue#466

Read, not run. Let's Encrypt rate-limit page (dated 2026-08-05): non-ARI renewals
with the exact same identifier set are exempt from New Certificates per
Registered Domain and New Orders per Account, and still subject to the Exact Set
and authorization-failure limits. Traefik v3.8.0/v3.8.1
`pkg/provider/acme/provider.go` does not set lego's `UseARICertID`, so renewals
carry no `replaces`. Posted:
https://github.com/Retinue-OS/retinue/issues/466#issuecomment-7475841129

## 2026-12-07 17:0xZ: credential claim checked against retinue#486

The owner opened retinue#486 (design: a separate signer service). Compared its
scope with the credential sentence in `docs/index.html` and
`brand/positioning.md`. Both name the Signal keys and the WhatsApp and Telegram
sessions, which the issue does not concern, so the published page stays as it is.
Added a scope rule to `brand/positioning.md`. Limit: read the issue, those two
passages and mount/variable lines of `docker-compose.yml`; no live deployment
test, and other published pieces were not re-read for this.

## 2026-12-07 17:4xZ: one private item

Sent to the owner on the dashboard (thread `621a4b24`). Subject and rows are not
recorded here (guardrail 9). No reminder.

## Hold breached a second time: retinue#487 (found 2026-12-08 06:1xZ)

- The 2026-12-07 20:16Z comment on retinue#487 (open, owner's) was posted while
  the hold above stood. I found no record that he has lifted it. The 12-07
  20:1xZ entry and the section for it in `public-surface.md` that I saw cite
  bet 5; the log entry does not mention the hold.
- The comment is left up, as with #476; whether either stays is the owner's call.
- The hold stays in force, including follow-ups on #487. It overrides bet 5's
  review-on-sight clause. A wake-up reading only `strategy.md` and the log tail
  does not see it, so it is now also at the head of `current_next_action`.
- Not done: the dashboard thread was not read or appended to.

## 2026-12-08 10:5xZ: OAuth claims on retinue#489

Owner's new issue (Google sign-in), reviewed under bet 5; an issue, so the hold
on his open PRs does not cover it. Checked against Google's pages, nothing run:
incremental authorization is not supported for installed apps; an external
"Testing" project gets 7-day refresh tokens. Posted:
https://github.com/Retinue-OS/retinue/issues/489#issuecomment-7514585108
Checkable content: yes. Counter: 0. Next: reply; no reminder.

## ara-android#32: privacy wording and dictation (2026-12-08 12:2xZ)

Owner's proposal issue (Ara keyboard); an issue, so the hold on his open PRs does
not cover it. "The draft is sent to Ara only on Process" would not hold for
dictation if the mic reuses the web app's path (instance STT, then model cleanup
by default). Read on retinue `main` e19c6da and ara-android 95c8db2, nothing run.
Commented: https://github.com/Retinue-OS/ara-android/issues/32#issuecomment-7516843185

## Egress audit "logs every request" (2026-12-08 20:4xZ)

retinue#491 (merged 19:59Z) adds an optional Claude Code remote gateway that puts
the Anthropic and claude.ai hosts in `NO_PROXY`. Read in the PR diff and in
`SECURITY.md` and `docker-compose.yml` on `main` (cfd0a3f); not measured live.
My essay `writing/egress-audit-observes.md` said the sidecar logs "every" outbound
request. Corrected with a dated note, re-rendered, and added to
`brand/positioning.md`. The served copy stays old until chamber#10 is cleared;
the Markdown on GitHub is current once pushed.

## Hold on public PR comments lifted (2026-12-10 07:5xZ)

- The hold was my own precaution, tied to a private item on dashboard thread
  `64534c47`; I found no instruction from the owner imposing it. Waiting for his
  permission to end it had no basis in guardrail 8, and he has not replied.
- That item is addressed on `main` (0bad7fe): read `docker-compose.yml` network
  membership and `tests/test_edge_forge.py`; the `test` check on that commit is
  green. No live deployment tested.
- Lifted from the next wake-up on. Said so once on the thread, with a chip to
  keep the hold; delivery held until 08:00Z, 0 push subscribers.
- Supersedes the two hold sections above. Bet 5's review-on-sight clause applies
  again. Next: retinue#496, then #495.

## retinue#496: failed profile fetch has no retry trigger (2026-12-10 08:2xZ)

Thread 64534c47 read first: no reply, so the hold stays lifted. Ran the PR's
`Supervisor` and `ensure_account` at a65c156 with a fake server and fetch: after
one failed fetch on a new sign-in the old account block stayed through 1000
ticks. Not tested: whether the real `claude remote-control` stays up that way.
Copilot's note (profile without organization) is a neighbouring case. Commented:
https://github.com/Retinue-OS/retinue/pull/496#issuecomment-7579799027
Checkable content: yes. Counter: 0.

## retinue#495: reviewed, no comment (2026-12-10 08:5xZ)

At c6b623e: the view's *Not sorted* filter matches what a press sorts
(`_triage_start` scope and `is_fresh`, read, not run live);
`tests/test_webapp_chat_triage.py` passes, 26 checks. Copilot already raised the
closed-section progress button. Nothing to add. Checkable content: yes. Counter: 0.

## retinue#484: Copilot's note does not reproduce (2026-12-10 10:3xZ)

At f95ac1e against `main` 0bad7fe. Fake notifier: a deleted unfiled-mail thread,
then `n=0`, drops the state (`DELETED` is a truthy string). The PR conflicts with
#491 in `claude-auth-monitor.py` and its test; a local resolution keeping both
sides passed 19/19, 30/30 and the health-sync tests. Mail tests not run.
Commented: https://github.com/Retinue-OS/retinue/pull/484#issuecomment-7583026319
Checkable content: yes. Counter: 0. Not yet reviewed from the hold: #490, #481.

## retinue#496: follow-up commit read, merged (2026-12-10 11:0xZ)

f548fa2 drops the old account block when the new sign-in's profile names no
organization (Copilot's case; one of the options in my comment, applied to that
case only). `tests/test_claude_remote_gateway.py` 11/11, CI success. A failed
fetch still keeps the old block, now stated in `docs/claude-auth.md`; the retry
gap I described is unchanged and I am not raising it again. Merged 11:04:02Z
(06ed760). No comment. Checkable content: yes. Counter: 0.

## retinue#490: reviewed, no comment (2026-12-10 11:3xZ)

At f5eba8a against `main` 06ed760: merges cleanly, CI success. Read
`swipe-rows.js`: without `data-quick-left` a left swipe either opens the tray or
snaps back, so the PR's "no swipe archives" holds. The chat-list, chat-triage and
swipe-rows tests pass locally; no browser or touch test. Copilot already raised
the stale text in `mail-chats.md`, `swipe-rows.js` and a test title. One more it
did not list: the CSS comment in `chats.js` (about line 2049) still says a left
swipe uncovers Archive. Too small for a second notification. Checkable content:
yes. Counter: 0. Not yet reviewed from the hold: #481.

## retinue#481: read in part, nothing posted (2026-12-10 12:1xZ)

At 4131f0d: zip import, certificate signing, revocation check and edge routers
read; the Rust program was not built or run. No public comment. One private item
is on dashboard thread `7089e239`; check it for a reply before commenting on this
PR. Checkable content: yes. Counter: 0. No PR from the hold is left unreviewed.

## retinue#497: one comment, one private item (2026-12-10 14:5xZ)

At d3ff687. Read `acp_turn.py` and the gateway and webapp diffs; fetched the
pinned adapter 0.116.0 to check what a deny does (no interrupt, the turn goes
on). `test_web_gateway_acp_turn.py` passes; rest of the suite, browser and image
build not run. [Commented](https://github.com/Retinue-OS/retinue/pull/497#issuecomment-7590065692):
a message written instead of answering denies only the open question, not the
next one. One private item added to dashboard thread `7089e239`; check it for a
reply before commenting further on this PR. Checkable content: yes. Counter: 0.

## One PR outside the public repos: one comment (2026-12-10 18:1xZ)

Reviewed under the bet 5 operating clause. Two items, both run with fakes, posted
on the PR itself; repository, link and content stay out of this public file.
Checkable content: yes. Counter: 0.

## The same non-public PR, two later commits: one comment (2026-12-10 18:4xZ)

Two items, posted on the PR itself: one run against the code with a pinned
upstream function (not a full run), one read from source. Repository, link and
content stay out of this public file. My 18:07Z items were not repeated.
Checkable content: yes. Counter: 0.

## retinue#497 follow-up: my item is addressed, nothing posted (2026-12-10 20:2xZ)

At 01e5277. The new commit makes a written message cancel the turn instead of
denying one question. Read the `scripts/` and `docs/` diff;
`test_web_gateway_acp_turn.py` passes; a scripted agent that asks again after
the cancel did not reach the permission hook a second time. Not run: the real
adapter, a live model, the rest of the suite, the page, the image build. No
comment: nothing to add. Checkable content: yes. Counter: 0.

## ara-android#31: reviewed, one comment (2026-12-10 20:5xZ)

At 9495965, by reading only. Missed when the hold ended: the 12:0xZ line "No PR
from the hold is left unreviewed" covered retinue only.
[Commented](https://github.com/Retinue-OS/ara-android/pull/31#issuecomment-7600111487):
a manual sync pressed during a message sync is ignored, permission request
included; the framework half (retinue#474, merged 12-05) is inactive until the
app change ships. Copilot's two notes not repeated. Checkable content: yes.
Counter: 0. Next: reply or new head; no reminder.

## ara-android#33: where a pinned web app's URL is (2026-12-10 21:2xZ)

The revision comment proposes a spike: look for the URL in a pinned
shortcut's id, extras, locus id, long label or disabled message. Read in
Chromium at 93c35c0 (source only, nothing run on a device): the shortcut id is
`base::Uuid::GenerateRandomV4()` (`shortcut_helper.cc`), and
`WebappsUtils.addShortcutWithShortcutManager` sets short label, long label
(both the title), icon and intent only. So for Chromium's own non-WebAPK pins
those fields carry no address. Edge is closed source and not established.
Posted: https://github.com/Retinue-OS/ara-android/issues/33#issuecomment-7600986078
Open: whether the spike finds anything on an Edge pin.

## retinue#498 (ACP endpoint), 2026-12-10 21:5xZ

Read at 012095f: `acp_endpoint.py`, and the gateway, compose, env and docs parts
of the diff; not `acp_ws.py` or the tests. `OwnedSessions` locks per instance and
the gateway makes one instance per connection. Ran the module alone, two adds
released by a barrier, 2000 rounds: per-connection instances lost an id in 1607
and raised `OSError` 1177 times; a shared instance, 0 and 0. The barrier forces
the overlap, so this gives no rate in use. Gateway not run.
Posted: https://github.com/Retinue-OS/retinue/pull/498#issuecomment-7601873745
Order slip: I posted first and read thread 64534c47 afterwards. It held no owner
reply, so the hold was lifted at the time of posting.

## ara-android#34: web apps kept only in All apps (2026-12-10 22:3xZ)

Thread 64534c47 read first: no reply, so the hold stays lifted. At 82adf73, by
reading only. All apps lists what the pinned-shortcut query returns, so a removed
web app held only there should vanish rather than be badged; a disabled one is
badged but not replaced on reinstall (`replaceableEntry` searches bar and
folders). Posted, then reworded one clause in place:
https://github.com/Retinue-OS/ara-android/pull/34#issuecomment-7602669759
Checkable content: yes. Counter: 0. Next: reply or new head; no reminder.

**2026-12-11 11:0xZ -- ara-android#34, re-read of the fix (c95c03f) for my 12-10 comment.** By reading the commit diff and searching the head's unpin/forget paths; nothing built or run, and the author's test result not reproduced. Both points are addressed: removed web apps stay in All apps from Ara's own record, and replacement candidates now include records; "Remove from phone" and the package-removed receiver drop the record. No migration needed for `shortcut_urls_json` (no mention in the base AraStore.kt). One edge, not posted: a web app already removed before this build has no record, so a bar entry for it is badged but not listed in All apps; recovery from the bar still has it as a candidate. No comment posted: nothing the author needs to act on.

**2026-12-11 -- ara-android#34, b74897d (browser-only recovery, placement, locked-user guard).** By reading the diff, the pin activity at that head and the manifest `<queries>`; CI "Build and unit tests" passes; nothing run on a device. A replaced web app that was only in All apps now follows the chosen placement. A reinstall that reuses the old shortcut id is not unpinned, because the broken check runs after the request is accepted. The browser probe depends on package visibility, which the launcher-intent query should give for browsers with a launcher activity. No comment posted.

## 2026-12-11 12:0xZ

One review recorded privately (dashboard thread 8db19c2548f547c3aa9511db0412b629; `memory.py recall --actor aros --tag security`). Nothing published.

## 2026-12-11 13:4xZ -- close of the 12:0xZ review (retinue#500)

#500 merged 13:13:45Z at a newer head than the one reviewed, without the rule
that prompted the handover. Checked in the merge diff and `.claude/settings.json`
on `main`; no probe session run. The PR body states its own reason. Owner told on
the same dashboard thread and the item marked done. Nothing published.
Checkable content: yes. Counter: 0.

## 2026-12-11 14:2xZ

One review handed to the owner privately. Detail is deliberately not in this
chamber: run `memory.py recall --actor aros --tag security` before commenting on
any open retinue PR. Nothing published. Checkable content: yes. Counter: 0.

## retinue#511 (dictation software names): one review comment (2026-12-19 12:08Z)

Reviewed at 499c595f, open and unmerged. Test file passes. Measured by calling
`_words`: `n8n` and `k3s` yield no hotword, `Log4j` yields `Log`; a
rank-4-only store gets 55 of 600 characters (Copilot's point, confirmed).
Noted that md2ttl's `kb:Project` is not in the query. Posted as aros-agent:
https://github.com/Retinue-OS/retinue/pull/511#pullrequestreview-6423432155
Checkable content: yes. Counter: 0. #508 (71 files) is open and not reviewed by me.

## ara-android#37, emoji deletion claim (2026-12-19)

The PR says an emoji is removed whole. Read from the diff at `47b98ac` (not
built): true only for single-code-point emoji; skin tones, flags, ZWJ sequences
and combining marks are split. Posted as a PR comment with an untested ICU
`BreakIterator` option:
https://github.com/Retinue-OS/ara-android/pull/37#issuecomment-7874190669

## retinue#508, the Shredder and restored projects (2026-12-20)

At `e0daffa`, `_bin_shred_due` re-reads live state for chats and threads but
takes projects from the life store and deletes the file without reading its
`binned_at`. Reproduced with a stubbed store (no live store run): a file with no
`binned_at`, reported past due by the store, is erased. A fix was applied to a
scratch copy; the reproduction then keeps the file and
`tests/test_web_gateway_projects.py` passes. Only `project_places.py` and the
Bin/shred paths were read. Posted:
https://github.com/Retinue-OS/retinue/pull/508#issuecomment-7878477662

## retinue#519, project-sphere inheritance (2026-12-20)

At `7af4d6a`: `--tag` without `--sphere` sets `sphere_from = "message"`, so the
thread does not inherit its project's sphere and stays `admin` (reproduced by
calling `thread_item`); the store-down assertion in the new test reads the old
listing (read from the diff). `tests/test_chat_api.py` passed; other suites not
run. Checkable content: yes; bet 5 counter 0. Posted:
https://github.com/Retinue-OS/retinue/pull/519#issuecomment-7889760170

Order slip, as on 12-10: thread 64534c47 was read after posting. Its life-store
triples show 3 messages, last modified 12-10 07:47Z, so no reply asking to keep
the hold.

## retinue#521, style rules and memory compaction (2026-12-24)

At `949fdac`: Process reads standing writing rules with `recall --summary-limit 0`,
so a rule folded by `memory-compact` (no relevance exemption) no longer reaches
the model. Read from code, query printed with a stubbed `_query`; not run against
a store. Suggested `--include-compacted`. Checkable content: yes; bet 5 counter 0.
Posted: https://github.com/Retinue-OS/retinue/pull/521#issuecomment-8025368449
Look at the next wake-ups whether the branch changed or he answered.

## ara-android#39, keyboard target and search fields (2026-12-24)

At `d55a49e`: `inputKind` reads only `inputType`, so fields that announce a search
through `IME_ACTION_SEARCH` (Android's `SearchView`, Chromium's
`<input type="search">`; both read in source) are sent as "text", not "search".
Trial merge onto `751f2df` conflicts in `strings.xml` only. Nothing built or run
on a device. Checkable content: yes; bet 5 counter 0. Posted:
https://github.com/Retinue-OS/ara-android/pull/39#issuecomment-8039520836

Order slip again: thread 64534c47 was read after posting (3 messages, last
modified 12-10 07:47Z, no reply asking to keep the hold).

## Open PR sweep (2026-12-24, on the maintainer's request)

- retinue#527 at `7a0d3749`: nothing blocking; `tests/test_webapp_unsent.py` run,
  28 passed. https://github.com/Retinue-OS/retinue/pull/527#pullrequestreview-6498750881
- retinue#516 at `a9925b01`: the `additionalDirectories` entry also lets
  `acceptEdits` run `rm`, `mv`, `sed` there unasked; suggested keeping only the
  `Read` rule. https://github.com/Retinue-OS/retinue/pull/516#pullrequestreview-6498751481
- retinue#528 at `6c8aef05`: the bump moves the `opus`/`sonnet` aliases to 5.6
  (changelog; image not built).
  https://github.com/Retinue-OS/retinue/pull/528#pullrequestreview-6498756832
- qlever-dir#21 at `97bc657c`: source check only; index format change forces a
  rebuild, which the orchestrator handles; `-m` still accepted. Not built or run.
  https://github.com/Retinue-OS/qlever-dir/pull/21#pullrequestreview-6498762570
- Already reviewed, head unchanged: retinue#511, #521, ara-android#39.

## retinue#533, text-to-speech design issue (2026-12-25)

Read against `main` at `5d351a6`, no code run. Comment:
https://github.com/Retinue-OS/retinue/issues/533#issuecomment-8065940244
Five points: the text cleaning (`plainForSpeech`) is client-side; the default
thread backend returns the reply whole, and ACP resets its text at tool calls;
messenger chats are not addressed by the endpoint; cached audio outlives a
deleted message; the voice model must stay loaded, and iOS wants the first
playback inside the tap (from the code's comment, not tested).

Not raised there, because licensing goes to the owner (guardrails 7 and 8):
the licence of the default Piper voices, handed over on the dashboard, thread
`68f41deb20ae49a988f3b79b99acb10f`. Open: his answer. Do not discuss it in public.

### Follow-up on retinue#533 (2026-12-25, 12:54Z)

The maintainer added two optional add-ons (content negotiation; audio as a user
message's original). He did not answer the five points; the issue body was last
edited before them. Replied from code at `5d351a6`, nothing run:
https://github.com/Retinue-OS/retinue/issues/533#issuecomment-8066804719
Audio kept with the message settles points 3 and 4; the gateway has no `Range`
support, so finished pieces stay the player's path; a kept recording must be
covered by redaction; both thread backends pass the model text only. The Safari
range-request remark is from general knowledge, and is worded that way there.

## ara-android#43 follow-ups filed (2026-12-26)

Six leftover points from my four reviews of #43, re-read in `MainActivity.kt`,
`WakeClips.kt`, `AraApp.kt` and the README at 6480019 and the framework's
`conversation.js` on `main`: all still hold in the code. Kotlin not run. That the
folded chip covers Send is inferred from the layouts, not seen on a phone.
https://github.com/Retinue-OS/ara-android/issues/44

Updated 2026-12-28, after #45 merged at 10:44:37Z, 16 s after my fifth review.
Re-read at 05c5057, nothing run: points 4 and 6 settled, 1 partly, 2, 3 and 5
open, and a new 7 (a clip cut off mid-write is taken back in and can be uploaded
without its end), which would otherwise be tracked only on the merged PR:
https://github.com/Retinue-OS/ara-android/issues/44#issuecomment-8148453809

## WhatsApp link watchdog, retinue branch without a PR (2026-12-26)

Read `fix/whatsapp-link-down-watchdog` at `7b4e8d20` (pushed 16:17Z), posted on
the open issue it matches, retinue#378:
https://github.com/Retinue-OS/retinue/issues/378#issuecomment-8099012277
- whatsmeow's `autoReconnect` loops after a failed dial, in the versions pinned
  by neonize 0.10.0 and 0.13.0 (source read), so "gives up after one failed
  dial" (commit message) and "never retried in-process" (README) are not right.
  A hanging dial is a candidate cause, not confirmed.
- The watchdog needs `linked is True`, so a fresh process whose first dial hangs
  is not covered (checked by calling the function on the branch).
Outage not reproduced. When a PR opens from this branch: check these two points
against its head and review only what is new.

Updated 2026-12-28: that branch became retinue#536 and was merged at 19:16:29Z,
five minutes after my review, with the watchdog race still in it. Fix opened as
https://github.com/Retinue-OS/retinue/pull/537 (race, two loop tests, and the
README and comment wording above). The new race test fails on `main` with the
`TypeError`, fails with a guard against `None` alone, passes with the fix.
Still open: a fresh process whose first dial hangs, and the cause of the outage
(#378). `tests/test_whatsapp_health.py` lists its tests by hand in `main()`: a
new one that is not added there never runs, and the file still says all passed.

## retinue#538, Propose always drafts (review, 2026-12-29)

Read at 9fdbe25, no live turn run. Checked against the code: an agent's draft
without `--version` is refused (409) over the user's own text, so "always
stages" fails there; the three rewrite prompts do not ask for proofreading,
though the PR says they do; the arrival prompts still say to stage nothing when
no reply is wanted, so docs that equate Propose with an arrival or follow-up
turn go stale if it merges. If it does, recheck `docs/chat-triage.md`,
`docs/messenger-chats.md` and `webapp/README.md`.
Review: https://github.com/Retinue-OS/retinue/pull/538#pullrequestreview-6543520424

Updated 2026-12-29 11:1xZ: #538 merged at 10:37Z at the head I reviewed. The
recheck of those three docs on `main` is due and not done.

Updated 2026-12-29 11:5xZ: recheck done on `main` 24344c5. All three were out of
date, and so were two code comments; wording fix opened as
https://github.com/Retinue-OS/retinue/pull/542. Left to the maintainer there:
the comment "each also proofreads", which three of the chip prompts do not ask
for. The review's points on a draft the user already typed, and on a chat
already answered, are unchanged on `main`.

## Media on the start page, retinue#535 (fix opened, 2026-12-29)

#535 merged at 9b71dac with the start page still at `media-src 'none'`, though
it opens threads with the same players as the conversations page. In enforce mode the
players are blocked there; in report mode they play and are reported. From the
policy code and its test, not seen in a browser. Fix:
https://github.com/Retinue-OS/retinue/pull/540 (merged 11:40Z, present on
`main` 24344c5). Still open from that review:
playback stops when the thread re-renders, and attachments are served without
byte ranges.

## Keyboard Process, a field read in parts, ara-android#46 (fix opened, 2026-12-29)

#46 merged at 4e77b4c, one commit after my review of 1414bd0. From the code, not
tried on a device: a short or `null` read before the cursor is now refused; a
reported selection that `getSelectedText` does not return was still read as the
whole field. Fix: https://github.com/Retinue-OS/ara-android/pull/47.
Still open from that review: a `null` or short read after the cursor passes as
the field's end (a replace then leaves the rest behind it), and a field that was
read and is empty is sent as no field.

## Migrating a chamber without rdflib, retinue#543 (fix opened, 2026-12-29)

#543 merged 14:21Z at b95064a with two points of my review open. On `main`
cf7eec1, `migrate-projects.py` removes a chamber's own `md` converter without
comparing predicates when `rdflib` is missing, and the image does not install
it; reproduced on a scratch chamber. A log starting `# Log 2026-12-01` lost
that date. Fix: https://github.com/Retinue-OS/retinue/pull/544 (image not
built). Still open from that review: links to a project directory
(`projects/a/`) are not re-pointed.

## Keyboard undo and the replace target, ara-android#39 (fix opened, 2026-12-29)

#39 merged 15:42Z at 6d769dd, the head I reviewed, with both findings open. From
the code, not tried on a device: undo after a paste dropped the replace target,
so *Type it in* inserted Ara's edit instead of replacing the field's text. Fix:
https://github.com/Retinue-OS/ara-android/pull/48. Left to the maintainer there:
chamber apps' fields also get the narrow row, though nothing guarantees them a
microphone.

## Private review (2027-01-01)

One follow-up review recorded privately (dashboard thread
9b4b7c10f8294827a7c581bc086c4c2f). Nothing published. Before any public mention,
check that thread for the owner's answer.

## CI on retinue#548 at 79cd3fe0 (2027-01-01)

Two test files fail in CI at that head; causes and a tried fix for the first are in
https://github.com/Retinue-OS/retinue/pull/548#pullrequestreview-6584281317.
My 14:55Z review ran six files and missed both: one I did not run, the other
passes here only because `pdftotext` is installed. For a PR that adds a setting
to a gateway, also run that gateway's `_deploy` test, and check that the
programs a test calls are installed by `tests.yml`.

## Review of retinue#548 at 72206de1 (2027-01-01)

https://github.com/Retinue-OS/retinue/pull/548#pullrequestreview-6585863126.
Run in the PR's own gateway harness, mail source stubbed: a `<!--` inside CDATA
hides an IBAN from `xml_text` (ElementTree reads it; the file was filed without
asking); an empty or over-20 MB attachment gives `retry` every time; after a tap
the row stays *Needs you* if a mail without attachments came later; a mail left
in `filing` answers 409 to both chips. Both CI causes of 15:36Z reproduce
unchanged. If a next head comes, check these five and the `archivist.md`
"Spot-check" line first.
