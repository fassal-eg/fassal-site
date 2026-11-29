"""Appends a (date, price) point to data/history.json when a product is new or its verified price changed."""
import json, os, datetime as dt, zoneinfo
today = dt.datetime.now(zoneinfo.ZoneInfo("Africa/Cairo")).date().isoformat()
H = json.load(open("data/history.json")) if os.path.exists("data/history.json") else {}
for r in json.load(open("data/verified.json")):
    h = H.setdefault(r["id"], [])
    if not h or h[-1][1] != r["price"]: h.append([today, r["price"]])
json.dump(H, open("data/history.json", "w"), separators=(",", ":"))
