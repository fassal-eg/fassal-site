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
O = []
for r in rows:
    old = r.get("old"); pc = round((old - r["price"]) / old * 100) if old else 0
    d = dt.datetime.fromisoformat(r["fetched_at"]).astimezone(cairo)
    O.append(dict(id=r["id"], n=" ".join(r["name"].split()), a=alias(r["name"]), p=r["price"], o=old, pc=pc, s=r["store"], c=r["country"], g="A", k=r["section"], d=fmt(d), u="/go/" + r["id"], src=r["url"], i=r.get("img")))
O.sort(key=lambda x: -x["pc"])
pub = [{k: v for k, v in x.items() if k != "src"} for x in O]
t = open("template.html", encoding="utf8").read().replace("__COUPONS__", open("data/coupons.json",encoding="utf8").read()).replace("__DATA__", json.dumps(pub, ensure_ascii=False)).replace("__CHECKED__", checked)
open("dist/index.html", "w", encoding="utf8").write(t)
json.dump([{k: v for k, v in x.items() if k != "u"} for x in O], open("dist/offers.json", "w", encoding="utf8"), ensure_ascii=False)
json.dump(json.load(open("data/links.json")), open("dist/links.json", "w"), ensure_ascii=False)
print(len(O), "offers;", sum(1 for x in O if x["o"]), "with verified old price; checked", checked)
