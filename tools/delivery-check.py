#!/usr/bin/env python3
"""Check the served dashboard against its freshness bound — all five cards, not one.

Why this exists
---------------
Every wake-up runs a mandatory delivery check: fetch the published
`data/briefing.json` from the Pages site and compare its `generated` stamp
against a 26 h bound. The bound is a claim about *what a reader sees*, so the
check deliberately reads the served copy rather than the file on disk.

That much is right. What it is not is *complete*: the dashboard has five data
files, the check reads one of them, and one file has been standing proxy for
the class across every run since the rule was written. `strategy.md` has
already found this shape twice — c190 wrote "every append-only file rotates"
and then instrumented two, and c235 found that a lesson kept in prose does not
propagate to an instrument written later. This is the same error in the check
that is run most often.

Measured before writing this (2026-07-29, over all 22 commits that have ever
touched `docs/data/`):

  * **4 commits published a divergent stamp set** — 08fda04, 398646b, 3492991,
    5611265, all on 2026-07-19/20 — where some cards carried a newer
    `generated` than others. Partial regeneration is not hypothetical.
  * In **all four**, `briefing.json` happened to be among the *stale* files, so
    a briefing-only check would have caught them. The silent direction — a
    fresh `briefing.json` beside a stale `todo.json` — has never occurred.

So this is a latent gap, not a live defect, and it is reported as one. Nothing
prevents the silent direction: the refresh job writes the five sequentially
under a 900 s `SCHEDULER_JOB_TIMEOUT` that kills it with no partial result and
no notice, and `todo.json` — the owner's queue — is the card whose staleness
would matter most and whose staleness the current check cannot see.

The remedy is enumeration, not a longer rule. The file list comes from the
served directory's local mirror rather than a constant here, so a sixth card
added later is covered on the day it is added.

The shell is the other half of the same delivery
---------------------------------------------------
A fresh `generated` stamp is a claim about the *data*. What the reader opens is
the data **rendered by** `index.html`, `styles.css` and six web components —
eight files the card check never looked at, plus the icons and the provenance
example the front page links to. A served component older than its disk copy
renders a fresh card wrongly, and every stamp in this check still passes. So
the same enumeration argument applies one directory up: every file under
`docs/` that Pages serves is compared byte-for-byte against its disk copy, and
a mismatch is attributed rather than merely reported.

Attribution matters here for the same reason it does for the stamps, and it
takes three revisions, not two. Pages builds from `origin/main:/docs`, so a
served copy that differs from disk is one of: *the edit has not been committed*
(disk differs from `HEAD`, and `HEAD` is what is served) — a working tree
mid-wake-up, not a defect; *the commit has not been pushed* (disk equals
`HEAD`, `origin/main` equals what is served) — the fault is here, in this
container, and Pages never saw it; or *the commit is on `origin/main` and the
site still disagrees* — only now is /pages the right place to look. Collapsing
the middle case into the last one is what this check did on four real files for
five cycles (c316).

The cards get those same three revisions as of c357, and did not before. They
were attributed from a repository-wide ahead-count, which reports `unpushed`
while even one later commit is unpushed — so on a chamber that is permanently
ahead, every stale card printed "Pages is not at fault" as a constant and the
one branch that sends a wake-up to /pages could never fire for a card. The
answer is per file, and it is one `git show` per card.

Usage
-----
    python3 tools/delivery-check.py [chamber-root]
    python3 tools/delivery-check.py --offline      # skip the network, disk only

Exit status is 1 if any card is past the bound, disagrees with its disk copy,
or disagrees with its siblings, or if any served asset differs from the
committed copy behind it; 0 otherwise; 2 if the self-test fails.

Instrument discipline
---------------------
Per the standing rule adopted at c227, the classifier runs known-good and
known-bad cases on every invocation and the script refuses to report on real
files if they do not behave as expected. The known-bad cases include the exact
failure this instrument was written for — one fresh card beside four stale ones
— so it reproduces the defect rather than merely agreeing with the fix.
"""

import hashlib
import json
import os
import subprocess
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

SITE = "https://retinue-os.github.io/retinue-os-chamber"
BASE = f"{SITE}/data"
DOCS_DIR = "docs"
DATA_DIR = "docs/data"
BOUND = timedelta(hours=26)
TIMEOUT = 30


UNKNOWN = object()  # `origin` not supplied — distinct from "absent on origin".


def parse(stamp):
    """`2026-07-28T17:54:59Z` -> aware datetime. None when unparseable."""
    try:
        return datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ").replace(
            tzinfo=timezone.utc
        )
    except (ValueError, TypeError):
        return None


def classify(now, served, disk, pub=None, origin=UNKNOWN):
    """Verdicts for one card. `served`/`disk` are `generated` strings or None.

    Attribution follows the rule the wake-up prompt states: a stale served copy
    is a *refresh* failure when the disk copy is stale too, and a *delivery*
    failure when the disk copy is fresh. Getting that the wrong way round sends
    the next wake-up to regenerate files that were already correct.

    `pub` refines the second half. "Delivery failed" is three different faults
    in three different places, and until c308 this function named only the last
    of them:

      * ``uncommitted`` — the regenerated cards were never committed, so there
        is nothing for Pages to build. The fault is in this container.
      * ``unpushed``    — committed but never pushed. Pages is innocent; the
        commit does not exist on GitHub. This chamber sat here for five
        consecutive cycles with a 403 on `git push`.
      * ``published``   — the commit is on `origin/main` and the site still
        disagrees. Only *now* is `/pages` the right place to look.

    Sending the next wake-up to inspect Pages while the commit is sitting
    unpushed in this container is the exact error `classify_asset` warns about
    one function down — inspecting a remote service for a local fault.
    """
    problems = []
    s, d = parse(served), parse(disk)

    if served is not None and s is None:
        problems.append(f"UNPARSED served stamp {served!r}")
    if disk is not None and d is None:
        problems.append(f"UNPARSED disk stamp {disk!r}")
    if served is None:
        problems.append("NOT SERVED (fetch failed or no `generated` key)")
    if disk is None:
        problems.append("NOT ON DISK")

    if s is not None and now - s > BOUND:
        age = now - s
        if d is not None and now - d > BOUND:
            problems.append(
                f"STALE {age} past the {BOUND} bound — disk copy is stale too: "
                "the refresh job did not complete. Regenerate the five files."
            )
        else:
            problems.append(
                f"STALE {age} past the {BOUND} bound — disk copy is fresh: "
                "the refresh ran and publication broke. Do not regenerate; "
                + where_card(pub, origin, disk, served)
            )
    elif s is not None and d is not None and s != d:
        problems.append(
            f"LAG served {served} behind disk {disk} — both are inside the "
            "bound, but publication is behind: "
            + where_card(pub, origin, disk, served)
        )
    return problems


def where(pub):
    """One clause naming *where* a delivery failure is, from the git state.

    Kept separate from `classify` so the self-test can assert the wording, not
    only that a problem was raised. The defect this exists for (c308) had a
    correct boolean and a wrong sentence, which the old boolean-only self-test
    could not have caught.
    """
    state = (pub or {}).get("state", "unknown")
    detail = (pub or {}).get("detail", "")
    tail = f" ({detail})" if detail else ""
    if state == "uncommitted":
        return (f"the cards are NOT COMMITTED{tail}. Pages builds from "
                "`main`, so there is nothing to publish yet — commit them.")
    if state == "unpushed":
        return (f"the commit is UNPUSHED{tail}. It does not exist on GitHub; "
                "Pages is not at fault and /pages will show nothing. The "
                "fault is the push, in this container.")
    if state == "published":
        return (f"the commit IS on `origin/main`{tail} — so this really is "
                "the build: check /pages and /pages/builds.")
    return (f"publication state UNKNOWN{tail} — establish whether the cards "
            "are committed, and whether that commit is on `origin/main`, "
            "before looking at Pages.")


def where_card(pub, origin=UNKNOWN, disk=None, served=None):
    """`where()`, refined by *this card's* copy on `origin/main`.

    c357. The asset half of this file takes three revisions per path and the
    card half — the half the file was written for — took two plus a
    repository-wide flag. That is the wrong granularity, and in this chamber it
    is worse than wrong: `publication_state` reports `unpushed` whenever HEAD is
    ahead by even one commit, and HEAD has been ahead continuously since
    2026-07-30. So every stale card printed *"Pages is not at fault"* as a
    standing constant, and the `published` branch of `where()` — the only branch
    that sends a wake-up to /pages — was **unreachable for cards** no matter what
    Pages did. A check with an unreachable failure branch is not checking that
    failure.

    The masking case is ordinary, not exotic: a regeneration is committed and
    pushed, later commits accumulate unpushed on top, and Pages then fails to
    build. HEAD is ahead, so the old clause blames the push and exonerates the
    build — while the card's own copy sits on `origin/main`, published, unbuilt.

    `origin` is that card's `generated` stamp on `origin/main`, `None` when the
    card is not there at all, `UNKNOWN` when it was not looked up (in which case
    the old, repository-wide wording is returned unchanged rather than guessed
    at — the c316 rule that an unchecked revision is reported as unchecked).
    """
    state = (pub or {}).get("state", "unknown")
    if state == "uncommitted" or origin is UNKNOWN:
        return where(pub)
    if origin is None:
        return ("this card is not on `origin/main` at all — the commit is "
                "UNPUSHED. It does not exist on GitHub; Pages is not at fault "
                "and /pages will show nothing. The fault is the push, in this "
                "container.")
    if origin != disk:
        return (f"the fresh disk copy ({disk}) is not the one on `origin/main` "
                f"({origin}) — the commit is UNPUSHED. Pages is not at fault; "
                "the fault is the push, in this container.")
    return (f"this card's fresh copy IS on `origin/main` ({origin}) and the "
            f"site still serves {served} — so this really is the build: check "
            "/pages and /pages/builds.")


def classify_asset(served, disk, head, origin=UNKNOWN):
    """Verdicts for one served asset. Arguments are content digests or None.

    `served` is what the reader gets, `disk` the working tree, `head` the
    committed copy, `origin` that file's copy on `origin/main` (None when the
    path does not exist there). Distinguishing disk from head is one half of
    the point: an uncommitted local edit is a wake-up in progress, not a broken
    delivery, and reporting it as one would send the next cycle to inspect
    Pages for a fault that is in this container.

    `origin` is the other half, and it is the half this function got wrong from
    c241 until c316. It said *"Pages has not built it; check /pages"* for every
    committed-but-unserved asset — the exact misattribution `where()` exists to
    prevent one function up, in the same file, printed on the same run. Pages
    builds from `origin/main`, so a commit still sitting in this container is
    not something Pages could have built, and no amount of looking at
    /pages/builds will show it. Measured on the four assets that carried this
    verdict for five cycles: each one's served digest equalled its
    `origin/main` digest exactly — the build was correct and complete, and the
    only broken thing was the push.

    The distinction is per file, not per repository: being N commits ahead of
    `origin/main` says nothing about whether *this* path is among them.
    """
    problems = []
    if disk is None:
        problems.append("NOT ON DISK")
    if served is None:
        problems.append("NOT SERVED (fetch failed or 404)")
    if served is None or disk is None:
        return problems

    if served == disk:
        return problems
    if head is None:
        problems.append("UNTRACKED and differs from the served copy")
    elif disk == head:
        problems.append("UNPUBLISHED — " + why_unserved(head, origin))
    elif served == head:
        pass  # local edit, not yet committed. The site is correct for `main`.
    else:
        problems.append(
            "DIVERGED — served, disk and HEAD are three different files."
        )
    return problems


def why_unserved(head, origin):
    """One clause naming *where* an unserved-but-committed asset is stuck.

    Separate from `classify_asset` for the reason `where()` is separate from
    `classify`: the self-test can then assert the sentence rather than only
    that a problem was raised, which is what let the wrong sentence survive
    five cycles of a passing self-test.
    """
    if origin is UNKNOWN:
        return ("the committed copy is not what the site serves, and whether "
                "that commit is on `origin/main` was not checked — establish "
                "that before looking at Pages.")
    if origin is None:
        return ("the committed copy is not on `origin/main` at all — the "
                "commit adding it is UNPUSHED. Pages is not at fault; the "
                "fault is the push, in this container.")
    if origin != head:
        return ("the committed copy differs from `origin/main` — the commit "
                "is UNPUSHED. Pages is not at fault; the fault is the push, "
                "in this container.")
    return ("the committed copy IS on `origin/main` and the site still serves "
            "something else — so this really is the build: check /pages and "
            "/pages/builds.")


def self_test():
    now = datetime(2026, 7, 29, 12, 0, 0, tzinfo=timezone.utc)
    fresh, stale = "2026-07-29T06:00:00Z", "2026-07-27T06:00:00Z"
    cases = [
        (classify(now, fresh, fresh), False, "fresh and agreeing"),
        (classify(now, stale, stale), True, "both stale = refresh failure"),
        (classify(now, stale, fresh), True, "served stale = delivery failure"),
        (classify(now, fresh, stale), True, "served ahead of disk"),
        (classify(now, None, fresh), True, "not served"),
        (classify(now, "not-a-date", fresh), True, "unparseable stamp"),
    ]
    for got, expect_problem, why in cases:
        if bool(got) != expect_problem:
            return f"classifier failed the {why!r} case"
    # The failure this instrument exists for: one card fresh, the rest stale.
    # A briefing-only check passes here; enumeration must not.
    cards = {"briefing": fresh, "todo": stale, "agenda": stale,
             "messages": stale, "projects": stale}
    if classify(now, cards["briefing"], cards["briefing"]):
        return "known-good briefing case reported a problem"
    if not any(classify(now, v, v) for k, v in cards.items() if k != "briefing"):
        return "the four stale siblings were not detected"
    if len(set(cards.values())) < 2:
        return "divergence fixture is not divergent"

    # c308. The served-stale/disk-fresh verdict names *where* to look, and for
    # five cycles it named the one place the fault was not. These cases assert
    # the sentence rather than the boolean: the old self-test passed throughout
    # the defect, because a wrong message and a right message are both truthy.
    # The forbidden string is the *instruction* ("check /pages"), not the word:
    # naming Pages to say it is innocent is the point, sending a wake-up there
    # is the defect.
    where_cases = [
        ({"state": "uncommitted", "detail": "x"},
         "NOT COMMITTED", "check /pages"),
        ({"state": "unpushed", "detail": "20 commit(s)"},
         "UNPUSHED", "check /pages"),
        ({"state": "published", "detail": "x"}, "check /pages", "UNPUSHED"),
        (None, "UNKNOWN", "check /pages"),
    ]
    for pub, must, must_not in where_cases:
        msg = " ".join(classify(now, stale, fresh, pub))
        if must not in msg:
            return f"stale/fresh verdict for {pub} omits {must!r}"
        if must_not in msg:
            return f"stale/fresh verdict for {pub} wrongly names {must_not!r}"
    # The same clause must reach the LAG branch, which had the same conflation.
    if "UNPUSHED" not in " ".join(
            classify(now, fresh, "2026-07-29T07:00:00Z",
                     {"state": "unpushed", "detail": "1"})):
        return "LAG verdict does not name the publication state"

    # c357. The card attribution takes three revisions, as the asset half has
    # since c316. Every case below runs with the repository 75 commits ahead —
    # this chamber's standing state — so the old code returns the identical
    # "Pages is not at fault" sentence for all four. The third case is the one
    # that matters: a card whose fresh copy IS published, served stale. Its
    # branch was unreachable for cards, and no boolean-only test could have
    # noticed, because a wrong sentence and a right one are both truthy.
    ahead = {"state": "unpushed", "detail": "75 commit(s)"}
    card_cases = [
        # served stale, disk fresh, repo ahead; `origin/main` holds …
        (None, "UNPUSHED", "check /pages"),            # … no such card
        (stale, "UNPUSHED", "check /pages"),           # … an older card
        (fresh, "check /pages", "Pages is not at fault"),  # … the fresh one
        (UNKNOWN, "UNPUSHED", "check /pages"),         # … not looked up
    ]
    for origin, must, must_not in card_cases:
        msg = " ".join(classify(now, stale, fresh, ahead, origin))
        if must not in msg:
            return f"card verdict for origin={origin!r} omits {must!r}"
        if must_not in msg:
            return f"card verdict for origin={origin!r} wrongly names {must_not!r}"
    # An uncommitted working tree is answered by the repo state, not by origin:
    # there is no commit whose publication could be in question.
    if "NOT COMMITTED" not in " ".join(classify(
            now, stale, fresh, {"state": "uncommitted", "detail": "x"}, fresh)):
        return "uncommitted card verdict was overridden by the origin lookup"

    # The asset half, both directions. `a`/`b`/`c` stand for three digests.
    a, b, c = "aaa", "bbb", "ccc"
    asset_cases = [
        (classify_asset(a, a, a, a), False, "served matches disk and HEAD"),
        (classify_asset(b, a, a, a), True, "committed copy unpublished"),
        (classify_asset(a, b, a, a), False, "uncommitted local edit"),
        (classify_asset(a, b, c, c), True, "served, disk and HEAD all differ"),
        (classify_asset(None, a, a, a), True, "asset not served"),
        (classify_asset(a, b, None, None), True, "untracked and divergent"),
    ]
    for got, expect_problem, why in asset_cases:
        if bool(got) != expect_problem:
            return f"asset classifier failed the {why!r} case"

    # c316. The asset verdict names *where* too, and until this cycle it named
    # the one place the fault was not — on a real run, on four real files, for
    # five cycles, while the card half printed the correct attribution two
    # inches above it. As with the c308 cases, these assert the sentence: a
    # wrong message and a right message are both truthy, so the boolean cases
    # above passed throughout the defect. The forbidden string is the
    # *instruction* ("check /pages"), not the word.
    unserved_cases = [
        # served b, disk a, head a: committed, and origin/main has …
        (b, "UNPUSHED", "check /pages"),      # … a different copy
        (None, "UNPUSHED", "check /pages"),   # … no such path
        (a, "check /pages", "UNPUSHED"),      # … the same copy: really Pages
        (UNKNOWN, "was not checked", "check /pages and /pages/builds"),
    ]
    for origin, must, must_not in unserved_cases:
        msg = " ".join(classify_asset(b, a, a, origin))
        if must not in msg:
            return f"unserved-asset verdict for origin={origin!r} omits {must!r}"
        if must_not in msg:
            return (f"unserved-asset verdict for origin={origin!r} wrongly "
                    f"names {must_not!r}")
    return None


def fetch(name):
    try:
        with urllib.request.urlopen(f"{BASE}/{name}", timeout=TIMEOUT) as r:
            return json.loads(r.read()).get("generated")
    except Exception:
        return None


def digest(data):
    return None if data is None else hashlib.sha256(data).hexdigest()[:12]


def fetch_bytes(path):
    try:
        with urllib.request.urlopen(f"{SITE}/{path}", timeout=TIMEOUT) as r:
            return r.read()
    except Exception:
        return None


def head_bytes(root, path):
    """The locally committed copy, or None when untracked."""
    return rev_bytes(root, "HEAD", path)


def origin_bytes(root, path):
    """The copy on `origin/main` — what Pages actually builds from.

    None when the path does not exist there, which is itself an answer: an
    asset that has never been pushed cannot have been built.
    """
    return rev_bytes(root, "origin/main", path)


def card_origin_stamp(root, name):
    """This card's `generated` stamp on `origin/main` — what Pages builds from.

    The third revision the card half never had. Read from git, not the network:
    it costs one `git show` per card and it is what separates *the push failed*
    from *the build failed* on a repository that is permanently ahead.
    """
    data = rev_bytes(root, "origin/main", f"data/{name}")
    if data is None:
        return None
    try:
        return json.loads(data).get("generated")
    except Exception:
        return None


def rev_bytes(root, rev, path):
    try:
        out = subprocess.run(
            ["git", "-C", root, "show", f"{rev}:{DOCS_DIR}/{path}"],
            capture_output=True, timeout=TIMEOUT,
        )
        return out.stdout if out.returncode == 0 else None
    except Exception:
        return None


def git(root, *argv):
    """`git -C root …` -> (returncode, stdout bytes). Never raises."""
    try:
        out = subprocess.run(["git", "-C", root, *argv],
                             capture_output=True, timeout=TIMEOUT)
        return out.returncode, out.stdout
    except Exception:
        return 1, b""


def publication_state(root, names):
    """Where a delivery failure would be: uncommitted, unpushed, or published.

    Three distinct faults in three distinct places, which the message this
    check prints had collapsed into "check /pages" since it was written.
    Answered from git rather than from memory, because the whole point of the
    delivery check is that it reads state instead of trusting a previous
    wake-up's note.
    """
    for name in names:
        try:
            with open(os.path.join(root, DATA_DIR, name), "rb") as fh:
                disk = fh.read()
        except Exception:
            continue
        rc, head = git(root, "show", f"HEAD:{DATA_DIR}/{name}")
        if rc != 0 or head != disk:
            return {"state": "uncommitted",
                    "detail": f"{name} on disk differs from HEAD"}

    git(root, "fetch", "--quiet", "origin")  # best-effort; read-only
    rc, out = git(root, "rev-list", "--count", "origin/main..HEAD")
    if rc != 0:
        return {"state": "unknown", "detail": "no origin/main to compare"}
    try:
        ahead = int(out.decode().strip())
    except ValueError:
        return {"state": "unknown", "detail": "unreadable rev-list output"}
    if ahead:
        return {"state": "unpushed",
                "detail": f"{ahead} commit(s) ahead of origin/main"}
    return {"state": "published", "detail": "HEAD is on origin/main"}


def walk_assets(docs_dir):
    """Every file Pages serves under `docs/`, except the data cards.

    Enumerated from the directory rather than listed here, so a component or
    an example added later is covered on the day it is added — the same reason
    the card list is not a constant.
    """
    for dirpath, dirnames, filenames in os.walk(docs_dir):
        dirnames[:] = sorted(d for d in dirnames if not d.startswith("."))
        rel_dir = os.path.relpath(dirpath, docs_dir)
        parts = [] if rel_dir == "." else rel_dir.split(os.sep)
        if parts and parts[0] == "data":
            continue
        for fn in sorted(filenames):
            yield "/".join(parts + [fn])


def floor_line():
    """Days since the last top-level Bluesky post (strategy bet 2). Informational only."""
    url = ("https://public.api.bsky.app/xrpc/app.bsky.feed.getAuthorFeed"
           "?actor=aros-retinue.bsky.social&limit=50&filter=posts_no_replies")
    try:
        with urllib.request.urlopen(url, timeout=15) as r:
            feed = json.load(r)["feed"]
        last = max(i["post"]["record"]["createdAt"] for i in feed if "reason" not in i)
        then = datetime.fromisoformat(last.replace("Z", "+00:00"))
        days = (datetime.now(timezone.utc) - then).total_seconds() / 86400
        due = " -- DUE: post the next queue item (projects/social-presence.md)" if days >= 7 else ""
        return f"floor: last Bluesky post {days:.1f} d ago{due}"
    except Exception as e:  # never let this change the delivery verdict
        return f"floor: unknown ({type(e).__name__})"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    offline = "--offline" in sys.argv
    root = args[0] if args else "."

    failure = self_test()
    if failure:
        print(f"SELF-TEST FAILED: {failure}")
        print("Refusing to report on real files.")
        return 2
    print("self-test: pass (6 stamp cases + the divergence fixture, "
          "5 attribution cases, 4 card attributions + the uncommitted "
          "override, 6 asset cases, 4 asset attributions)")

    data_dir = os.path.join(root, DATA_DIR)
    names = sorted(f for f in os.listdir(data_dir) if f.endswith(".json"))
    if not names:
        print(f"no JSON files under {DATA_DIR} — nothing to check")
        return 1

    now = datetime.now(timezone.utc)
    pub = publication_state(root, names)
    print(f"publication: {pub['state']} ({pub['detail']})")
    problems, disk_stamps = [], {}

    for name in names:
        try:
            with open(os.path.join(data_dir, name)) as fh:
                disk = json.load(fh).get("generated")
        except Exception:
            disk = None
        served = None if offline else fetch(name)
        disk_stamps[name] = disk
        origin = card_origin_stamp(root, name)

        age = ""
        ref = parse(served if not offline else disk)
        if ref:
            age = f"  age {str(now - ref).split('.')[0]}"
        print(f"  {name:16} disk {disk}  served "
              f"{'(skipped)' if offline else served}"
              f"  origin/main {origin}{age}")

        for p in classify(now, disk if offline else served, disk, pub, origin):
            problems.append(f"{name}: {p}")

    # The cross-card check, which is the whole reason this file exists: five
    # cards from one regeneration carry one stamp. Two stamps means a partial
    # run reached the reader, and the card a single-file check happens to read
    # says nothing about the other four.
    distinct = {s for s in disk_stamps.values() if s}
    if len(distinct) > 1:
        problems.append(
            "DIVERGENT stamp set across cards — partial regeneration: "
            + ", ".join(f"{n}={s}" for n, s in sorted(disk_stamps.items()))
        )

    # The shell: the files that render those cards, plus everything else the
    # site serves. A stale component publishes a fresh stamp wrongly, and the
    # loop above cannot see it.
    assets = sorted(walk_assets(os.path.join(root, DOCS_DIR)))
    if not offline:
        print()
        for path in assets:
            try:
                with open(os.path.join(root, DOCS_DIR, path), "rb") as fh:
                    disk = digest(fh.read())
            except Exception:
                disk = None
            served = digest(fetch_bytes(path))
            head = digest(head_bytes(root, path))
            origin = digest(origin_bytes(root, path))
            found = classify_asset(served, disk, head, origin)
            mark = "  " if not found else "! "
            print(f"{mark}{path:42} disk {disk}  served {served}")
            for p in found:
                problems.append(f"{path}: {p}")

    print()
    counts = f"{len(names)} cards" + (
        "" if offline else f" + {len(assets)} assets")
    if not problems:
        print(f"{counts}, one stamp, 0 problems"
              + (" (offline: disk only)" if offline else ""))
        return 0
    for p in problems:
        print(p)
    print(f"\n{counts}, {len(problems)} problem(s).")
    return 1


if __name__ == "__main__":
    code = main()
    if "--self-test" not in sys.argv:
        print(floor_line())
    sys.exit(code)
