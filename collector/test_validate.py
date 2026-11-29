import datetime as dt, validate as v
now=dt.datetime(2026,11,29,12,tzinfo=dt.timezone.utc); f=now.isoformat()
good=dict(id="a",store="سبينيس مصر",price=599,old=710,src="https://spinneys-egypt.com/",fetched_at=f)
cases={"good":good,"noold":{**good,"old":None},"inverted":{**good,"price":800},"bigdisc":{**good,"price":100},"fake store":{**good,"store":"x"},"bad domain":{**good,"src":"https://akhbar.today/x"},"stale":{**good,"fetched_at":(now-dt.timedelta(days=2)).isoformat()}}
for k,r in cases.items(): print(k, v.check(r,{},now))
print("jump", v.check(good,{"a":{"price":200}},now))
