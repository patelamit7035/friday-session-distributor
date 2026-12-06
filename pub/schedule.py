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

Usage:
  python3 pub/schedule.py --type short --count 10            # print the next 10 free slots (JSON)
  python3 pub/schedule.py --type long --count 4 --now 2026-12-12T01:30:00+05:30
  python3 pub/schedule.py record ITEM.json                    # append items to the ledger

ITEM.json for `record` is a list of objects:
  {"id": "2026-12-11/reel03", "type": "short", "publishAt": "...+05:30",
   "youtube": {"postId": "...", "videoId": "..."}, "instagram": {"postId": "..."}}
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


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "record":
        led = load()
        items = json.load(open(sys.argv[2]))
        ids = {i["id"] for i in led["items"]}
        for it in items:
            if it["id"] in ids:
                sys.exit(f"duplicate id in ledger: {it['id']}")
        led["items"].extend(items)
        json.dump(led, open(LEDGER, "w"), indent=1, ensure_ascii=False)
        print(f"recorded {len(items)} items, ledger now {len(led['items'])}")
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
