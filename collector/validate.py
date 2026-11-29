"""Verification gate. A row is shown only if every rule passes. Rejections are logged, never shown."""
import json, sys, datetime as dt
OFFICIAL = {  # store -> (country, allowed source domains)
    "سبينيس مصر": ("EG", ("spinneys-egypt.com",)),
}
def check(row, prev, now):
    why = []
    c = OFFICIAL.get(row.get("store"))
    if not c: return ["store not on the official list"]
    if not any(row.get("src","").split("/")[2].endswith(d) for d in c[1] if row.get("src","").startswith("http")): why.append("source not on official domain")
    p, o = row.get("price"), row.get("old")
    elec = row.get("section") in ("e","v","m","b","s","g")   # appliances and category items may show an official price with no old price (no discount claimed)
    if elec and isinstance(p,(int,float)) and p > 0 and o is None: pass
    elif not (isinstance(p,(int,float)) and isinstance(o,(int,float))): why.append("missing price or old price")
    elif not (0 < p < o): why.append("old price must be higher than price")
    elif (o - p) / o > 0.7: why.append("discount over 70 percent, needs a human look")
    u = row.get("url", row.get("src",""))
    if not (u.startswith("https://") and any(u.split("/")[2].endswith(d) for d in c[1])): why.append("product link not on official domain")
    im = row.get("img")
    if im and not im.startswith("https://mcprod.spinneys-egypt.com/"): why.append("image not on official domain")
    age = now - dt.datetime.fromisoformat(row.get("fetched_at","1970-01-01T00:00:00+00:00"))
    if age > dt.timedelta(hours=36): why.append("stale")
    pv = prev.get(row.get("id"))
    if pv and isinstance(p,(int,float)) and pv["price"] and abs(p-pv["price"])/pv["price"] > 0.6: why.append("price moved over 60 percent since last run")
    return why
def run(rows, prev_rows, now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    prev = {r["id"]: r for r in prev_rows}
    ok, bad = [], []
    for r in rows:
        w = check(r, prev, now)
        (bad if w else ok).append((r, w) if w else r)
    return ok, bad
if __name__ == "__main__":
    rows = json.load(open(sys.argv[1])); prev = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else []
    ok, bad = run(rows, prev)
    json.dump(ok, open("data/verified.json","w"), ensure_ascii=False, indent=1)
    for r, w in bad: print("REJECT", r.get("id"), w, file=sys.stderr)
    print(len(ok), "verified,", len(bad), "rejected")
    if rows and len(ok) < 0.5*len(rows): sys.exit("more than half rejected: keep yesterday's data and alert")
