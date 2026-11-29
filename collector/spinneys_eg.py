"""Spinneys Egypt adapter. Reads only the public home page deals section (robots.txt allows it; it disallows /api and /graphql, so we do not call those).
Needs: pip install playwright && playwright install chromium. Output: JSON rows on stdout."""
import json, re, hashlib, datetime as dt, sys
from playwright.sync_api import sync_playwright
URL = "https://spinneys-egypt.com/"
def num(s):
    m = re.search(r"\d[\d,]*\.?\d*", s or ""); return float(m.group().replace(",","")) if m else None
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(); pg.goto(URL, wait_until="networkidle", timeout=60000)
    tiles = pg.evaluate("""() => [...document.querySelectorAll('img[alt]')].map(i => { const c = i.closest('a,div'); const box = i.parentElement?.parentElement?.parentElement; return {name: i.alt, text: (box?.innerText||'')}; })""")
    b.close()
now = dt.datetime.now(dt.timezone.utc).isoformat(); rows = []
for t in tiles:
    nums = [num(x) for x in t["text"].split("\n") if re.fullmatch(r"\s*\d[\d,]*\.?\d*\s*(EGP)?\s*", x)]
    if len(nums) >= 2 and t["name"]:
        rows.append(dict(id=hashlib.sha1(("سبينيس مصر"+t["name"]).encode()).hexdigest()[:6], store="سبينيس مصر", country="EG", name=t["name"], price=nums[0], old=nums[1], src=URL, fetched_at=now))
json.dump(rows, sys.stdout, ensure_ascii=False)
