#!/usr/bin/env python3
"""Keep lib/channel_aliases.json current from StellarTunerLog's lineup-change feed.

Runs in .github/workflows/update-channels.yml right after build_channels_sxm.py, so
lib/channels.json already holds the new lineup. Ticker downloads the result from GitHub Pages
(plugin.py ALIASES_URL), so a SiriusXM rename needs no plugin release.

What it does (renames only; removals and number moves carry no unambiguous replacement):
  1. For every "renamed" event in the feed (14-day window), find the station in channels.json
     by its id and add  old name -> current name.  The CURRENT catalog name is always the
     target, so rename flip-flops (A->B->A) resolve correctly.
  2. Repoint existing aliases whose target is a name the station no longer has, except
     number-style keys ("siriusxm 145") unless the number is the station's own (e.g. "kelly clarkson connection" -> "The Kelly Clarkson Connection" becomes -> "SiriusXM 12").

  3. For "removed" events (STL does not say what replaced a removed channel), look the old number up
     in the CURRENT catalog: if exactly one channel holds it now, and that channel held the same
     number in the catalog's git history BEFORE the removed channel first arrived there (the
     seasonal "original comes back" pattern), add  removed name -> that channel.  A different
     channel that merely reuses the number (Howard 101 -> Radio Andy) does not qualify. Needs the
     git history (actions/checkout fetch-depth: 0); without it, step 3 is skipped.

Guarantees:
  - never deletes an alias and never changes one whose target is still a current channel name
    (hand-made entries win);
  - never adds an alias whose key is itself a current channel name (it would rename that channel
    in build_channels_sxm.py);
  - never writes a target that is not in channels.json;
  - does nothing if the feed is unreachable/empty/malformed, or proposes more than MAX_NEW new
    entries (a damaged feed must not flood the file).

Usage:  python scripts/update_aliases.py [--dry-run]
"""
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHANNELS_JSON = ROOT / "lib" / "channels.json"
ALIASES_JSON = ROOT / "lib" / "channel_aliases.json"
CHANGES_URL = "https://api.stellartunerlog.com/v1/lineup/changes"
UA = "Ticker-Aliases/1.0 (github.com/jstevenscl/ticker)"
MAX_NEW = 40


def norm(name: str) -> str:
    """Comparison key: lowercase letters and digits only."""
    return re.sub(r"[^a-z0-9]", "", (name or "").lower())


def fetch_events():
    req = urllib.request.Request(CHANGES_URL, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        data = json.loads(r.read())
    events = data.get("events")
    if not isinstance(events, list):
        raise ValueError("no events list in feed")
    return events


def load_history(max_commits=250):
    """Past catalogs as [{number: {names}}], oldest first, from git history of lib/channels.json.
    Empty list if git history is unavailable."""
    try:
        shas = subprocess.run(["git", "log", f"-n{max_commits}", "--format=%H", "--", "lib/channels.json"],
                              cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
        snaps = []
        for sha in reversed(shas):
            raw = subprocess.run(["git", "show", f"{sha}:lib/channels.json"], cwd=ROOT,
                                 capture_output=True, check=True).stdout
            snap = {}
            for c in json.loads(raw.decode("utf-8")).values():
                if c.get("sxm_number") is not None:
                    snap.setdefault(c["sxm_number"], set()).add(c["name"])
            snaps.append(snap)
        return snaps
    except Exception as e:
        print(f"git history unavailable ({e}) -- skipping removed-channel inference")
        return []


def held_slot_before(history, number, removed_name, successor):
    """True if `successor` held `number` in a snapshot older than the first one where
    `removed_name` held it."""
    first = next((i for i, snap in enumerate(history) if removed_name in snap.get(number, ())), None)
    if not first:  # never seen, or already there in the oldest snapshot: cannot tell
        return False
    return any(successor in snap.get(number, ()) for snap in history[:first])


def compute(aliases: dict, channels: dict, events: list, history=()):
    """Return (new_aliases, added, repointed). Pure function, no I/O."""
    by_id, number_of = {}, {}
    for c in channels.values():
        number_of[c["name"]] = c.get("sxm_number")
        for k in ("sxm_entity_id", "lookaround_channel_id"):
            if c.get(k):
                by_id[str(c[k])] = c["name"]
    current_names = {c["name"] for c in channels.values()}
    current_lower = {n.lower() for n in current_names}
    current_norm = {norm(n) for n in current_names}

    former = {}  # current station name -> set of old names seen in renamed events
    for e in events:
        if e.get("change_type") != "renamed" or not e.get("old_name") or not e.get("channel_id"):
            continue
        cur = by_id.get(str(e["channel_id"]))
        if cur and norm(e["old_name"]) != norm(cur):
            former.setdefault(cur, set()).add(e["old_name"].strip())

    out = dict(aliases)
    added, repointed = [], []

    # 2. repoint stale targets first
    old_to_cur = {norm(o): cur for cur, olds in former.items() for o in olds}
    for key, target in aliases.items():
        if target in current_names:
            continue
        cur = old_to_cur.get(norm(target))
        m = re.fullmatch(r"(?:sirius\s*xm|xm|sirius)\s*(\d+)", key.strip())
        if m and int(m.group(1)) != number_of.get(cur):
            continue  # a number-style name ("siriusxm 145") points at a slot, not at this station
        if cur and cur in current_names:
            out[key] = cur
            repointed.append((key, target, cur))

    # 1. add old name -> current name
    for cur, olds in sorted(former.items()):
        for old in sorted(olds):
            key = old.lower()
            if key in out or key in current_lower or norm(old) in current_norm:
                continue
            out[key] = cur
            added.append((key, cur))
    inferred = {}
    # 3. removed channel whose slot is now held by a channel that used to hold it
    holders = {}
    for c in channels.values():
        if c.get("sxm_number") is not None:
            holders.setdefault(c["sxm_number"], []).append(c["name"])
    for e in events:
        if e.get("change_type") != "removed" or not e.get("old_name") or e.get("old_channel_number") is None:
            continue
        old, num = e["old_name"].strip(), e["old_channel_number"]
        key = old.lower()
        if old in current_names or key in out or key in current_lower or norm(old) in current_norm:
            continue
        who = holders.get(num, [])
        if len(who) != 1 or not held_slot_before(history, num, old, who[0]):
            continue
        out[key] = who[0]
        added.append((key, who[0]))
        inferred[key] = who[0]

    # aliases that pointed at a removed channel now follow its successor
    for key, target in aliases.items():
        succ = inferred.get(target.lower())
        if succ and target not in current_names and out.get(key) == target:
            out[key] = succ
            repointed.append((key, target, succ))
    return out, added, repointed


def main():
    dry = "--dry-run" in sys.argv
    try:
        events = fetch_events()
    except Exception as e:
        print(f"lineup feed unavailable ({e}) -- aliases left unchanged")
        return 0
    if not events:
        print("lineup feed has no events -- aliases left unchanged")
        return 0

    raw = ALIASES_JSON.read_text(encoding="utf-8")
    aliases = json.loads(raw)
    channels = json.loads(CHANNELS_JSON.read_text(encoding="utf-8"))
    out, added, repointed = compute(aliases, channels, events, load_history())

    for key, old, new in repointed:
        print(f"  repoint: {key!r}: {old!r} -> {new!r}")
    for key, cur in added:
        print(f"  add:     {key!r} -> {cur!r}")
    if len(added) > MAX_NEW:
        print(f"refusing: {len(added)} new aliases exceeds the limit of {MAX_NEW} -- check the feed by hand")
        return 1
    if out == aliases:
        print("aliases already current -- nothing to do")
        return 0
    if dry:
        print("dry run -- file not written")
        return 0
    text = json.dumps(out, indent=2, ensure_ascii=False) + ("\n" if raw.endswith("\n") else "")
    ALIASES_JSON.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {len(out)} aliases ({len(added)} added, {len(repointed)} repointed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
