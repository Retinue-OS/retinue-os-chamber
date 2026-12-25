#!/usr/bin/env python3
"""Bluesky calls that reuse one session, because logins are limited.

Bluesky allows this account 10 logins (createSession) per 24 h, and every
wake-up used to spend one. The session is kept outside this repository, readable
by this user only, and renewed with its refresh token, which has a far higher
limit. A new login happens only when there is no usable refresh token.

    python3 -B tools/bsky.py check     # notifications, DMs, followers

To post or follow, import it (never print the session):

    import sys; sys.path.insert(0, "tools"); import bsky
    bsky.call("com.atproto.repo.createRecord", {"repo": bsky.did(), ...})
"""
import fcntl
import json
import os
import sys
import urllib.error
import urllib.request

HOST = "https://bsky.social/xrpc/"
DIR = "/root/.retinue/aros-bsky"
CACHE = os.path.join(DIR, "session.json")


def _request(method, token=None, body=None, post=False, headers=None):
    head = {"Content-Type": "application/json"} if body is not None else {}
    if token:
        head["Authorization"] = "Bearer " + token
    head.update(headers or {})
    data = json.dumps(body).encode() if body is not None else (b"" if post else None)
    req = urllib.request.Request(HOST + method, data=data, headers=head)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read() or b"{}")


def _error(exc):
    try:
        return json.loads(exc.read()).get("error", "")
    except ValueError:
        return ""


def _load():
    try:
        with open(CACHE) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _save(session):
    keep = {k: session[k] for k in ("did", "accessJwt", "refreshJwt")}
    tmp = CACHE + ".tmp"
    with os.fdopen(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f:
        json.dump(keep, f)
    os.replace(tmp, CACHE)
    return keep


def _session(stale=None):
    """The cached session; renewed if its access token is the one called stale."""
    os.makedirs(DIR, mode=0o700, exist_ok=True)
    with open(os.path.join(DIR, "lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)  # two wake-ups can overlap
        cached = _load()
        if cached and cached["accessJwt"] != stale:
            return cached
        if cached:
            try:
                return _save(_request("com.atproto.server.refreshSession",
                                      cached["refreshJwt"], post=True))
            except urllib.error.HTTPError as exc:
                # Anything else (429, 5xx) must not cost a login.
                if _error(exc) not in ("ExpiredToken", "InvalidToken"):
                    raise
        print("bsky: new login (limit 10 per 24 h)", file=sys.stderr)
        return _save(_request("com.atproto.server.createSession", body={
            "identifier": os.environ["BSKY_EMAIL"],
            "password": os.environ["BSKY_PASSWORD"]}))


def did():
    return _session()["did"]


def call(method, body=None, headers=None):
    """GET without a body, POST with one."""
    session = _session()
    try:
        return _request(method, session["accessJwt"], body, headers=headers)
    except urllib.error.HTTPError as exc:
        name = _error(exc)
        if name not in ("ExpiredToken", "InvalidToken"):
            raise RuntimeError(f"{method}: HTTP {exc.code} {name}") from None
    return _request(method, _session(session["accessJwt"])["accessJwt"], body,
                    headers=headers)


def check():
    print("followers:", call("app.bsky.actor.getProfile?actor=" + did())["followersCount"])
    for n in call("app.bsky.notification.listNotifications?limit=10")["notifications"]:
        print(n["indexedAt"], n["reason"], n["author"]["handle"], n["uri"])
    convos = call("chat.bsky.convo.listConvos",
                  headers={"Atproto-Proxy": "did:web:api.bsky.chat#bsky_chat"})["convos"]
    print("DM conversations:", len(convos), "unread:", sum(c["unreadCount"] for c in convos))


if __name__ == "__main__":
    if sys.argv[1:] != ["check"]:
        sys.exit(__doc__)
    check()
