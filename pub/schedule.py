#!/usr/bin/env python3
"""Pick publish slots for new videos from pub/ledger.json, following Amit's rule.

Rule (applied separately to shorts/reels and to long videos), all times IST:
  * Daily, Saturday included. 1 video per day per type (slot 1).
  * Start from the first free day after now and fill slot 1 until 30 days ahead are covered.
  * Only when every day in the next 30 days has a slot-1 video, add a 2nd slot per day,
    starting from the nearest day.
  * If both slots are full for the next 30 days, continue slot 1 after day 30.
  * Shorts:  slot 1 = 10:00, slot 2 = 18:00.  (Instagram reels go at the same time as the Short.)
  * Long:    slot 1 = 20:00, slot 2 = 13:00.
  * A slot must start at least 2 hours from now.

Cover and thumbnail (mandatory, 7 Dec 2026 rule):
  * Every short needs a designed cover attached on YouTube and set as the Instagram Reel cover
    at upload time. Every long needs a custom YouTube thumbnail.
  * When you `record`, each item must include a `cover` object (see below). If the file or the
    platform image id is missing, or status is already "missing", record it with cover.status
    "missing" and exit 2. The run is not complete.
  * `python3 pub/schedule.py check items.json` exits 1 if any item in that file has no cover
    object, status "missing", or is missing required ids. With no file, ledger rows that have
    no cover object are skipped unless you pass --strict (those are posts already scheduled).

Usage:
  python3 pub/schedule.py --type short --count 10            # print the next 10 free slots (JSON)
  python3 pub/schedule.py --type long --count 4 --now 2026-12-12T01:30:00+05:30
  python3 pub/schedule.py record ITEM.json                    # append items to the ledger
  python3 pub/schedule.py check [ITEM.json] [--strict]        # flag missing covers, exit 1 if any

ITEM.json for `record` is a list of objects:
  {"id": "2026-12-11/reel03", "type": "short", "publishAt": "...+05:30",
   "youtube": {"postId": "...", "videoId": "..."}, "instagram": {"postId": "..."},
   "cover": {"file": "output/thumbnails/reel03.png", "youtubeImageId": "...",
             "instagramCoverId": "...", "status": "attached"}}
  Long items omit instagram and instagramCoverId, but must have youtubeImageId when attached.
Ledger keys: items[].type is "short" or "long"; items[].publishAt is ISO with +05:30.
"""
import argparse, datetime as dt, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
LEDGER = os.path.join(HERE, "ledger.json")
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
SLOTS = {"short": [(10, 0), (18, 0)], "long": [(20, 0), (13, 0)]}
HORIZON_DAYS = 30


def load():
    return json.load(open(LEDGER))


def taken(ledger, typ):
    out = set()
    for it in ledger.get("items", []):
        if it.get("type") != typ or not it.get("publishAt"):
            continue
        t = dt.datetime.fromisoformat(it["publishAt"]).astimezone(IST)
        out.add((t.date(), (t.hour, t.minute)))
    return out


def next_slots(ledger, typ, count, now):
    now = now.astimezone(IST)
    earliest = now + dt.timedelta(hours=2)
    occ = taken(ledger, typ)
    s1, s2 = SLOTS[typ]
    res = []

    def at(day, hm):
        return dt.datetime(day.year, day.month, day.day, hm[0], hm[1], tzinfo=IST)

    def ok(day, hm):
        return (day, hm) not in occ and at(day, hm) >= earliest

    today = now.date()
    horizon = today + dt.timedelta(days=HORIZON_DAYS)
    day_n = 0
    while len(res) < count:
        # pass 1: slot 1 inside the horizon
        days = [today + dt.timedelta(days=i) for i in range((horizon - today).days + 1)]
        picked = False
        for d in days:
            if ok(d, s1):
                occ.add((d, s1)); res.append(at(d, s1)); picked = True
                break
        if picked:
            continue
        # pass 2: slot 2 from the nearest day
        for d in days:
            if ok(d, s2):
                occ.add((d, s2)); res.append(at(d, s2)); picked = True
                break
        if picked:
            continue
        # pass 3: beyond the horizon, slot 1 then slot 2
        horizon += dt.timedelta(days=1)
        day_n += 1
        if day_n > 400:
            sys.exit("no slots found")
    return [r.isoformat() for r in res]


def normalize_cover(it):
    """Fill cover.status from the fields that are present. Mutates and returns the item."""
    typ = it.get("type")
    cov = dict(it.get("cover") or {})
    has_file = bool(cov.get("file"))
    has_yt = bool(cov.get("youtubeImageId"))
    has_ig = bool(cov.get("instagramCoverId") or (it.get("instagram") or {}).get("coverId"))
    if typ == "long":
        ok = has_file and has_yt
    elif typ == "short":
        needs_ig = bool(it.get("instagram"))
        ok = has_file and has_yt and (has_ig if needs_ig else True)
    else:
        ok = False
    # An explicit "missing" stays missing, even if some ids were filled in.
    if cov.get("status") == "missing" or not ok:
        cov["status"] = "missing"
    else:
        cov["status"] = "attached"
    it["cover"] = cov
    return it


def cover_problems(items, strict=False):
    problems = []
    for it in items:
        ident = it.get("id", "?")
        if "cover" not in it:
            if strict:
                problems.append(f"{ident}: cover object missing")
            continue
        typ = it.get("type")
        cov = it.get("cover") or {}
        if typ not in ("short", "long"):
            problems.append(f"{ident}: type must be short or long to check cover")
            continue
        if not cov.get("file"):
            problems.append(f"{ident}: cover.file missing")
        if not cov.get("youtubeImageId"):
            problems.append(f"{ident}: cover.youtubeImageId missing")
        if typ == "short" and it.get("instagram") and not (
            cov.get("instagramCoverId") or (it.get("instagram") or {}).get("coverId")
        ):
            problems.append(f"{ident}: Instagram Reel cover id missing")
        if cov.get("status") == "missing":
            problems.append(f"{ident}: cover.status is missing")
    return problems


def record(path):
    led = load()
    items = json.load(open(path))
    ids = {i["id"] for i in led["items"]}
    for it in items:
        if it["id"] in ids:
            sys.exit(f"duplicate id in ledger: {it['id']}")
        normalize_cover(it)
    led["items"].extend(items)
    missing = [it["id"] for it in items if (it.get("cover") or {}).get("status") == "missing"]
    json.dump(led, open(LEDGER, "w"), indent=1, ensure_ascii=False)
    print(f"recorded {len(items)} items, ledger now {len(led['items'])}")
    if missing:
        print("COVER MISSING (run is not complete): " + ", ".join(missing))
        sys.exit(2)


def check(path, strict):
    if path:
        items = json.load(open(path))
        source = path
        # The file is the posts just recorded, not the historical ledger.
        problems = cover_problems(items, strict=True)
    else:
        items = load().get("items", [])
        source = LEDGER
        problems = cover_problems(items, strict=strict)
    if problems:
        print(f"cover check failed ({source}):")
        for p in problems:
            print(" - " + p)
        sys.exit(1)
    if path:
        checked = items
    else:
        checked = [it for it in items if strict or "cover" in it]
    print(f"cover check ok: {len(checked)} item(s) with cover data in {source}")


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "record":
        if len(sys.argv) < 3:
            sys.exit("usage: pub/schedule.py record ITEM.json")
        record(sys.argv[2])
        return
    if len(sys.argv) > 1 and sys.argv[1] == "check":
        ap = argparse.ArgumentParser(prog="schedule.py check")
        ap.add_argument("items", nargs="?", help="items JSON (default: whole ledger)")
        ap.add_argument("--strict", action="store_true",
                        help="also flag legacy ledger rows that have no cover object")
        a = ap.parse_args(sys.argv[2:])
        check(a.items, a.strict)
        return
    ap = argparse.ArgumentParser()
    ap.add_argument("--type", choices=["short", "long"], required=True)
    ap.add_argument("--count", type=int, required=True)
    ap.add_argument("--now")
    a = ap.parse_args()
    now = dt.datetime.fromisoformat(a.now) if a.now else dt.datetime.now(IST)
    print(json.dumps(next_slots(load(), a.type, a.count, now), indent=1))


if __name__ == "__main__":
    main()
