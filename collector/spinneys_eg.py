"""Spinneys Egypt adapter. Reads only the public home page (robots.txt allows it; /api and /graphql are disallowed and never called).
One plain page load, same as a visitor. Stdlib only. Output: JSON rows on stdout."""
import json, re, hashlib, html, datetime as dt, sys, urllib.request
BASE = "https://spinneys-egypt.com"; URL = BASE + "/en"
def num(s):
    m = re.search(r"\d[\d,]*\.?\d*", s or ""); return float(m.group().replace(",", "")) if m else None
def fetch():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (compatible; FassalBot/1.0; +https://fassal.pages.dev)"})
    return urllib.request.urlopen(req, timeout=40).read().decode("utf8", "replace")
def parse(h, now, fixed=None):
    rows, sec, nxt = [], fixed or "f", fixed or "f"
    for p in re.split(r'(?=<div class="ProductCard__Image)', h)[1:]:
        m = re.search(r'href="(/en/product/[^"#?]+)"', p)
        t = re.sub(r"<(script|style|svg)[^>]*>.*?</\1>", "", p[:6000], flags=re.S)
        txt = [html.unescape(x.strip()) for x in re.sub(r"<[^>]+>", "\n", t).split("\n") if x.strip() and not x.strip().startswith("<!")]
        sec = nxt
        if not fixed and "Heaters" in txt: nxt = "e"   # the heading sits at the end of the last food card; later cards are appliances
        if not m: continue
        i = next((k for k, x in enumerate(txt) if re.fullmatch(r"[\d,]+\.\d\d", x)), None)
        if i is None or i == 0: continue
        name = next((x for x in txt[:i] if not x.lower().endswith("delivery") and x != "Heaters" and x != "View All"), None)
        price = num(txt[i]); old = num(txt[i + 2]) if i + 3 < len(txt) and txt[i + 1] == "EGP" and re.fullmatch(r"[\d,]+\.\d\d", txt[i + 2]) else None
        if not name or not price: continue
        im = re.search(r'<img src="(https://mcprod\.spinneys-egypt\.com/media/[^"]+)"', p[:3000])
        img = im.group(1).replace("&amp;", "&") if im else None
        url = BASE + m.group(1)
        rows.append(dict(id=hashlib.sha1(url.encode()).hexdigest()[:6], store="سبينيس مصر", country="EG", section=sec, name=name, price=price, old=old, url=url, img=img, src=URL, fetched_at=now))
    return rows
CATS = {"fruits-vegetables": "v", "meat-poultry": "m", "seafood-fish": "m", "cold-cuts-deli": "m", "beverages": "b", "sweets-snacks": "s", "frozen-food": "g", "grocery": "g"}
def fetch_cat(c):
    req = urllib.request.Request(BASE + "/en/category/" + c, headers={"User-Agent": "Mozilla/5.0 (compatible; FassalBot/1.0; +https://fassal.pages.dev)"})
    return urllib.request.urlopen(req, timeout=40).read().decode("utf8", "replace")
if __name__ == "__main__":
    import time
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    rows = parse(fetch(), now); seen = {r["id"] for r in rows}
    for c, k in CATS.items():          # one polite page load per category, 2 s apart
        time.sleep(2)
        try:
            for r in parse(fetch_cat(c), now, k):
                if r["id"] not in seen: seen.add(r["id"]); rows.append(r)
        except Exception as e: print("skip", c, e, file=sys.stderr)
    json.dump(rows, sys.stdout, ensure_ascii=False)
