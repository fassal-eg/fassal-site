"""Builds dist/ from data/verified.json (rows that passed collector/validate.py). Nothing else feeds the site."""
import json, datetime as dt, zoneinfo
ALIAS = {  # Arabic search words for the English catalog names (search only, never shown as a claim)
 "pampers":"بامبرز حفاضات بامبيرز","chicken":"فراخ دجاج بانيه ستربس","tissue":"مناديل ورق","wipes":"مناديل مبللة","sanitary":"فوط صحية نسائية","cotton":"قطن ازالة مكياج",
 "shampoo":"شامبو شعر","conditioner":"بلسم شعر","cola":"كولا مشروب غازي","heater":"دفاية سخان تدفئة","oil":"زيت","fan":"مروحة","halogen":"هالوجين","quartz":"كوارتز","ceramic":"سيراميك",
 "delonghi":"ديلونجي","black":"بلاك","decker":"ديكر","fresh":"فريش","tornado":"تورنادو","media tech":"ميديا تك","sonai":"سوناي","duru":"دورو","white":"وايت","sofy":"سوفي","cinderella":"سندريلا"}
def alias(n):
    l = n.lower(); return " ".join(v for k, v in ALIAS.items() if k in l)
rows = json.load(open("data/verified.json"))
cairo = zoneinfo.ZoneInfo("Africa/Cairo")
newest = max(dt.datetime.fromisoformat(r["fetched_at"]) for r in rows).astimezone(cairo)
AR = "يناير فبراير مارس أبريل مايو يونيو يوليو أغسطس سبتمبر أكتوبر نوفمبر ديسمبر".split()
fmt = lambda d: f"{d.day} {AR[d.month-1]} {d.year}"
checked = f"{fmt(newest)}، {newest:%H:%M} بتوقيت القاهرة"
import os
HIST = json.load(open("data/history.json")) if os.path.exists("data/history.json") else {}
O = []
for r in rows:
    old = r.get("old"); pc = round((old - r["price"]) / old * 100) if old else 0
    d = dt.datetime.fromisoformat(r["fetched_at"]).astimezone(cairo)
    O.append(dict(id=r["id"], n=" ".join(r["name"].split()), a=alias(r["name"]), p=r["price"], o=old, pc=pc, s=r["store"], c=r["country"], g="A", k=r["section"], d=fmt(d), u="/go/" + r["id"], src=r["url"], i=r.get("img"), h=(HIST.get(r["id"]) if len(HIST.get(r["id"],[]))>1 else None)))
O.sort(key=lambda x: -x["pc"])
pub = [{k: v for k, v in x.items() if k != "src"} for x in O]
t = open("template.html", encoding="utf8").read().replace("__COUPONS__", open("data/coupons.json",encoding="utf8").read()).replace("__DATA__", json.dumps(pub, ensure_ascii=False)).replace("__CHECKED__", checked)
open("dist/index.html", "w", encoding="utf8").write(t)
json.dump([{k: v for k, v in x.items() if k != "u"} for x in O], open("dist/offers.json", "w", encoding="utf8"), ensure_ascii=False)
json.dump(json.load(open("data/links.json")), open("dist/links.json", "w"), ensure_ascii=False)
for src, dst in (("how.html","how"),("card.html","card")):
    os.makedirs("dist/"+dst, exist_ok=True)
    open(f"dist/{dst}/index.html","w",encoding="utf8").write(open(src,encoding="utf8").read().replace("__CHECKED__", checked))
BASE = "https://fassal.pages.dev"
SL = {"f":("today","عروض النهارده من سبينيس مصر"),"v":("fruits-vegetables","أسعار الخضار والفاكهة في مصر"),"m":("meat-poultry-seafood","أسعار اللحوم والفراخ والأسماك في مصر"),"b":("beverages","أسعار المشروبات في مصر"),"s":("sweets-snacks","أسعار الحلويات والسناكس في مصر"),"g":("grocery-frozen","أسعار البقالة والمجمدات في مصر"),"e":("electronics","أسعار الأجهزة والدفايات في مصر")}
import html as H2
urls = [BASE + "/", BASE + "/how/"]
for k, (slug, title) in SL.items():
    items = sorted([x for x in O if x["k"] == k], key=lambda x: -x["pc"])[:150]
    if not items: continue
    li = "".join(f'<li><a href="/go/{x["id"]}" rel="nofollow">{H2.escape(x["n"])}</a> · {x["p"]} ج.م' + (f' (كان {x["o"]} ج.م، خصم {x["pc"]}%)' if x["o"] else "") + "</li>" for x in items)
    ld = json.dumps({"@context":"https://schema.org","@type":"ItemList","name":title,"itemListElement":[{"@type":"ListItem","position":i+1,"name":x["n"]} for i,x in enumerate(items[:50])]}, ensure_ascii=False)
    page = f'''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} | فصال</title><meta name="description" content="{title}: أسعار رسمية موثّقة من سبينيس مصر وخصم حقيقي بالسعر القديم. اتحدّث {checked}."><link rel="canonical" href="{BASE}/{slug}/"><meta property="og:title" content="{title} | فصال"><meta property="og:type" content="website"><script type="application/ld+json">{ld}</script><style>body{{font-family:system-ui,"IBM Plex Sans Arabic",sans-serif;background:#f2e9d6;color:#1c1a16;max-width:860px;margin:0 auto;padding:20px;line-height:1.9}}a{{color:#1c1a16}}li{{margin:4px 0}}</style></head><body><p><a href="/#k={k}">فصال ← افتح القسم بالصور والبحث</a></p><h1>{title}</h1><p>الأسعار من الموقع الرسمي لسبينيس مصر، اتحدّثت {checked}. مفيش سعر بيتعرض من غير مصدر.</p><ul>{li}</ul></body></html>'''
    os.makedirs(f"dist/{slug}", exist_ok=True)
    open(f"dist/{slug}/index.html", "w", encoding="utf8").write(page)
    urls.append(f"{BASE}/{slug}/")
d = checked and dt.datetime.now(cairo).date().isoformat()
open("dist/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{u}</loc><lastmod>{d}</lastmod></url>" for u in urls) + "</urlset>")
open("dist/robots.txt", "w").write(f"User-agent: *\nAllow: /\nDisallow: /go/\nDisallow: /api/\nDisallow: /p/\nDisallow: /card/\nSitemap: {BASE}/sitemap.xml\n")
print(len(O), "offers;", sum(1 for x in O if x["o"]), "with verified old price; checked", checked)
