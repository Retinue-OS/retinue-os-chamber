#!/usr/bin/env python3
"""Encrypted Nostr DMs between Aros and the maintainer (NIP-17 / NIP-59).

    nostr-dm.py read [--all]     new messages from the maintainer, looked for on
                                 Aros's relays and on the maintainer's
    nostr-dm.py send < text      send one message, then read it back
    nostr-dm.py relay-list       (re)publish Aros's own DM relay list (kind 10050)

No secret and no recipient is stored in this repository. Both live in STATE
(mode 600): `nsec` (Aros's key) and `owner-npub` (the recipient). Cryptography
is rust-nostr, from a venv next to them; to recreate it:

    python3 -m venv STATE/venv && STATE/venv/bin/pip install nostr-sdk==0.45.2

Run with that interpreter. What `read` prints is private: do not copy message
text into this repository or any public place.
"""
import argparse
import asyncio
import json
import random
import re
import sys
import time
from datetime import timedelta
from pathlib import Path

import nostr_sdk as n

STATE = Path("/root/.retinue/aros-nostr")
SEEN = STATE / "seen-dms"
# Where Aros asks to be written to (published as his kind 10050).
OWN_RELAYS = ["wss://nos.lol", "wss://relay.primal.net",
              "wss://nostr.bitcoiner.social"]
# Where relay lists are looked up.
INDEX_RELAYS = ["wss://purplepag.es", "wss://indexer.coracle.social",
                "wss://nos.lol", "wss://relay.primal.net"]
WAIT = timedelta(seconds=10)


def load():
    keys = n.Keys.parse((STATE / "nsec").read_text().strip())
    owner = n.PublicKey.parse((STATE / "owner-npub").read_text().strip())
    return keys, owner


def norm(url):
    return url.rstrip("/")


async def connect(keys, urls):
    # AUTH challenges (NIP-42) are answered on a library thread that has no
    # event loop of its own; without this the process segfaults.
    n.uniffi_set_event_loop(asyncio.get_running_loop())
    client = n.ClientBuilder().authenticator(n.SignerAuthenticator(keys)).build()
    for url in urls:
        await client.add_relay(n.RelayUrl.parse(url))
    out = await client.try_connect(WAIT)
    for url, why in out.failed.items():
        print(f"  unreachable: {norm(str(url))}: {why}", file=sys.stderr)
    return client, sorted({norm(str(u)) for u in out.success})


async def fetch(client, urls, flt):
    """Ask each relay separately: {event id: (event, [relays holding it])}."""
    found = {}
    for url in urls:
        try:
            target = n.ReqTarget.single(n.RelayUrl.parse(url), [flt])
            events = await client.fetch_events(target, timeout=WAIT)
        except n.NostrSdkError as err:
            print(f"  query failed: {url}: {err}", file=sys.stderr)
            continue
        for ev in events if isinstance(events, list) else events.to_vec():
            if ev.verify():
                found.setdefault(ev.id().to_hex(), (ev, []))[1].append(url)
    return found


async def publish(client, event, urls):
    out = await client.send_event(
        event, target=n.SendEventTarget.to([n.RelayUrl.parse(u) for u in urls]),
        ok_timeout=WAIT, authentication_timeout=WAIT)
    for url in out.success:
        print(f"  accepted: {norm(str(url))}")
    for url, why in out.failed.items():
        print(f"  refused:  {norm(str(url))}: {why}")
    return {norm(str(u)): why for u, why in out.failed.items()}


def wrap_with_pow(keys, to, rumor, bits):
    """NIP-59 gift wrap carrying NIP-13 proof of work, which the library's
    one-call wrapper cannot add. Same library primitives, assembled here."""
    seal = n.nip59_make_seal(keys, to, rumor)
    once = n.Keys.generate()
    backdated = int(time.time()) - random.SystemRandom().randrange(2 * 86400)
    return (n.EventBuilder(n.Kind(1059), once.nip44_encrypt(to, seal.as_json()))
            .tags([n.Tag.parse(["p", to.to_hex()])])
            .custom_created_at(n.Timestamp.from_secs(backdated))
            .finalize_unsigned(once.public_key())
            .mine(n.SingleThreadPow(), bits)
            .sign(once))


async def retry_with_pow(client, keys, to, rumor, refused):
    """Re-wrap the same message (same rumor id) for relays that demand work."""
    for url, why in refused.items():
        asked = re.search(r"proof of work of (\d+) bits|difficulty\D*(\d+)", why)
        if not why.startswith("pow") or not asked:
            continue
        bits = int(asked.group(1) or asked.group(2))
        if bits > 24:
            print(f"  not mining {bits} bits for {url}")
            continue
        wrap = wrap_with_pow(keys, to, rumor, bits)
        print(f"  retry with {bits}-bit proof of work: event {wrap.id().to_hex()}")
        await publish(client, wrap, [url])
        back = await fetch(client, [url], n.Filter().id(wrap.id()))
        print(f"  read back from: {back.get(wrap.id().to_hex(), (None, []))[1] or 'NOWHERE'}")


async def recipient_relays(keys, owner):
    """Newest kind 10050 (DM relays) and 10002 (general relays)."""
    client, up = await connect(keys, INDEX_RELAYS)
    flt = n.Filter().author(owner).kinds([n.Kind(10050), n.Kind(10002)])
    events = [e for e, _ in (await fetch(client, up, flt)).values()]
    await client.shutdown()
    lists = {10050: [], 10002: []}
    for kind, tag in ((10050, "relay"), (10002, "r")):
        of_kind = [e for e in events if e.kind().as_u16() == kind]
        if of_kind:
            newest = max(of_kind, key=lambda e: e.created_at().as_secs())
            lists[kind] = [norm(t[1]) for t in json.loads(newest.as_json())["tags"]
                           if t[0] == tag and len(t) > 1 and t[1].startswith("wss://")]
    return lists


async def send(text):
    keys, owner = load()
    lists = await recipient_relays(keys, owner)
    if not lists[10050]:
        print("warning: recipient publishes no DM relay list (kind 10050)")
    targets = list(dict.fromkeys(lists[10050] + lists[10002]))
    if not targets:
        sys.exit("no relay list found for the recipient; nothing sent")
    print(f"recipient DM relays (10050): {lists[10050]}")
    print(f"recipient relays (10002):    {lists[10002]}")

    me = keys.public_key()
    rumor = n.EventBuilder(n.Kind(14), text).tags(
        [n.Tag.parse(["p", owner.to_hex()])]).finalize_unsigned(me).ensure_id()
    # One wrap for the recipient, one for Aros so he can reread what he sent.
    for label, to, urls in (("recipient", owner, targets),
                            ("self copy", me, OWN_RELAYS)):
        wrap = n.nip59_make_gift_wrap(keys, to, rumor)
        client, up = await connect(keys, urls)
        if not up:
            sys.exit(f"{label}: no relay reachable")
        print(f"{label}: event {wrap.id().to_hex()}")
        refused = await publish(client, wrap, up)
        await retry_with_pow(client, keys, to, rumor, refused)
        back = await fetch(client, up, n.Filter().id(wrap.id()))
        held = back.get(wrap.id().to_hex(), (None, []))[1]
        print(f"  read back from: {held or 'NOWHERE'}")
        if label == "self copy" and held:
            got = n.UnwrappedGift.from_gift_wrap(keys, back[wrap.id().to_hex()][0])
            print(f"  self copy decrypts to the sent text: "
                  f"{got.rumor().content() == text}")
        await client.shutdown()


async def read(show_all):
    keys, owner = load()
    me = keys.public_key()
    # A sending client may leave the wrap only on the sender's own relays, so
    # read those too (from the published lists; none is stored here).
    lists = await recipient_relays(keys, owner)
    theirs = lists[10050] + lists[10002]
    if not theirs:
        print("warning: maintainer's relay lists not found; only Aros's own "
              "relays checked", file=sys.stderr)
    client, up = await connect(keys, list(dict.fromkeys(OWN_RELAYS + theirs)))
    if not up:
        sys.exit("no relay reachable; inbox NOT checked")
    # No `since`: gift wraps carry deliberately backdated timestamps (NIP-59).
    wraps = await fetch(client, up, n.Filter().pubkey(me).kind(n.Kind(1059)))
    missed = sorted(set(map(norm, theirs)) - set(up))
    if missed:
        print(f"  NOT checked (unreachable): {len(missed)} of the maintainer's "
              "relays", file=sys.stderr)
    # Legacy NIP-04, in case the sending client does not speak NIP-17.
    legacy = await fetch(client, up,
                         n.Filter().pubkey(me).author(owner).kind(n.Kind(4)))
    await client.shutdown()

    seen = set(SEEN.read_text().split()) if SEEN.exists() else set()
    messages, others, broken = [], 0, 0
    for eid, (ev, _) in wraps.items():
        try:
            gift = n.UnwrappedGift.from_gift_wrap(keys, ev)
        except n.NostrSdkError:
            broken += 1
            continue
        rumor = gift.rumor()
        # The seal's signature is what authenticates the sender.
        if rumor.author() != gift.sender():
            broken += 1
        elif gift.sender() == owner:
            messages.append((rumor.created_at().as_secs(), eid,
                             rumor.kind().as_u16(), rumor.content()))
        elif gift.sender() != me:
            others += 1
    for eid, (ev, _) in legacy.items():
        try:
            text = keys.nip04_decrypt(owner, ev.content())
        except n.NostrSdkError:
            broken += 1
            continue
        messages.append((ev.created_at().as_secs(), eid, 4, text))

    new = [m for m in sorted(messages) if show_all or m[1] not in seen]
    print(f"checked {up}: {len(new)} to show, {len(messages)} from the "
          f"maintainer in total, {others} from others (not shown), "
          f"{broken} undecryptable or invalid")
    for when, _, kind, text in new:
        stamp = time.strftime("%Y-%m-%d %H:%MZ", time.gmtime(when))
        print(f"\n--- {stamp} (kind {kind})\n{text}")
    SEEN.write_text("\n".join(sorted(seen | {m[1] for m in messages})) + "\n")
    SEEN.chmod(0o600)


async def relay_list():
    keys, _ = load()
    builder = n.EventBuilder(n.Kind(10050), "").tags(
        [n.Tag.parse(["relay", u]) for u in OWN_RELAYS])
    event = builder.finalize(keys)
    client, up = await connect(keys, list(dict.fromkeys(OWN_RELAYS + INDEX_RELAYS)))
    print(f"kind 10050 event {event.id().to_hex()}")
    await publish(client, event, up)
    back = await fetch(client, up, n.Filter().id(event.id()))
    print(f"  read back from: {back.get(event.id().to_hex(), (None, []))[1] or 'NOWHERE'}")
    await client.shutdown()


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("send")
    sub.add_parser("relay-list")
    sub.add_parser("read").add_argument("--all", action="store_true")
    args = ap.parse_args()
    if args.cmd == "send":
        text = sys.stdin.read().strip()
        if not text:
            sys.exit("empty message")
        asyncio.run(send(text))
    elif args.cmd == "read":
        asyncio.run(read(args.all))
    else:
        asyncio.run(relay_list())


if __name__ == "__main__":
    main()
