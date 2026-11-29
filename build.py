import json,hashlib,re
src=open('/downloads/site/gen3.py').read()
pre,tpl=src.split("html='''",1)
tpl=tpl.split("'''\nopen(",1)[0]
ns={}
exec(pre,ns)
O=[r for r in ns['O'] if r['g']=='A']  # official sources only
for r in O:
    r['c']='EG'; r['id']=hashlib.sha1((r['s']+r['n']).encode()).hexdigest()[:6]
    r['src']=r['u']; r['u']='/go/'+r['id']
json.dump([{k:v for k,v in r.items() if k!='u'} for r in O],open('data/offers.json','w'),ensure_ascii=False,indent=1)
pub=[{k:v for k,v in r.items() if k!='src'} for r in O]
CSS='''.cb{position:fixed;bottom:18px;left:18px;z-index:20;background:var(--ink);color:var(--paper);border:0;font:inherit;font-family:"Reem Kufi";font-size:18px;padding:10px 20px;box-shadow:4px 4px 0 var(--red);cursor:pointer;transform:rotate(-1.5deg)}
.cp{position:fixed;bottom:76px;left:18px;width:340px;max-width:calc(100vw - 36px);height:430px;max-height:calc(100vh - 100px);background:#fffdf6;border:2px solid var(--ink);box-shadow:5px 5px 0 var(--ink);z-index:20;display:none;flex-direction:column}.cp.on{display:flex}
.ch{padding:10px 14px;border-bottom:2px solid var(--ink);font-family:"Reem Kufi";font-size:19px;display:flex;justify-content:space-between}.ch button{background:none;border:0;font-size:20px;cursor:pointer}
.cm{flex:1;overflow:auto;padding:12px;font-size:14.5px}.m{margin:0 0 10px;padding:8px 10px;max-width:92%}.m.b{background:var(--paper2)}.m.u{background:var(--ink);color:var(--paper);margin-inline-start:auto}.m a{color:var(--red)}
.cf{display:flex;border-top:2px solid var(--ink)}.cf input{flex:1;border:0;padding:10px;font:inherit;background:none;outline:0}.cf button{border:0;background:var(--red);color:#fff;font:inherit;padding:0 16px;cursor:pointer}
.aff{margin-top:12px}.cn{display:flex;gap:6px;margin-inline-start:18px}.cn button{background:none;border:1.5px solid var(--ink);font:inherit;font-size:13px;padding:0 12px;cursor:pointer;color:var(--ink)}.cn button.on{background:var(--ink);color:var(--paper)}.empty{padding:34px 8px;border-bottom:1px dashed var(--ink);color:var(--mu)}'''
CHAT_HTML='''<button class="cb" id="cb">اسأل فصال</button><div class="cp" id="cp"><div class="ch"><span>اسأل فصال</span><button id="cx" aria-label="إغلاق">×</button></div><div class="cm" id="cm"><div class="m b">أهلا! قولي عايز إيه (مثلا: حفاضات، غلاية، مناديل) وأنا أدورلك على أحسن عرض وأقولك موثّق قد إيه.</div></div><form class="cf" id="cf"><input id="ci" placeholder="اكتب هنا..." autocomplete="off"><button>ابعت</button></form></div>'''
CHAT_JS='''
const norm=s=>s.replace(/[\\u064B-\\u0652\\u0640]/g,'').replace(/[أإآ]/g,'ا').replace(/ة/g,'ه').replace(/ى/g,'ي').toLowerCase();
function localFind(q){const w=norm(q).split(/\\s+/).filter(x=>x.length>1);return D.map(x=>({x,s:w.filter(t=>norm(x.n).includes(t)).length})).filter(r=>r.s).sort((a,b)=>b.s-a.s||b.x.pc-a.x.pc).slice(0,4).map(r=>r.x)}
const cm=document.getElementById('cm');function add(h,c){const d=document.createElement('div');d.className='m '+c;d.innerHTML=h;cm.appendChild(d);cm.scrollTop=1e9}
const esc=s=>s.replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
const card=x=>`<a href="${x.u}" rel="nofollow sponsored noopener">${esc(x.n)}</a> · ${f(x.p)} ج.م بدل ${f(x.o)} (${x.pc}%) · ${L[x.g]} · ${x.s}`;
document.getElementById('cb').onclick=()=>document.getElementById('cp').classList.toggle('on');document.getElementById('cx').onclick=()=>document.getElementById('cp').classList.remove('on');
document.getElementById('cf').onsubmit=async e=>{e.preventDefault();const i=document.getElementById('ci'),q=i.value.trim();if(!q)return;i.value='';add(esc(q),'u');let r;try{const res=await fetch('/api/chat',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({q})});if(!res.ok)throw 0;r=await res.json()}catch(_){const m=localFind(q);r={reply:m.length?'دي أقرب عروض لقيتها:':'مالقتش عرض بالاسم ده دلوقتي.',ids:m.map(x=>x.id)}}
add(esc(r.reply)+(r.ids&&r.ids.length?'<br>'+r.ids.map(id=>D.find(x=>x.id==id)).filter(Boolean).map(card).join('<br>'):''),'b')};'''
t=tpl.replace('</style>',CSS+'</style>',1)
t=t.replace('<footer>','<p class="note" style="max-width:1040px;margin:30px auto 0;padding:0 22px">إفصاح: بعض الروابط ممكن تكون روابط عمولة، وده بيساعدنا نكمّل من غير ما يفرق في سعرك. الأسعار بتظهر زي ما هي على مواقع الماركتات.</p><footer>',1)
t=t.replace('<span class="mini">فصال</span>','<span class="mini">فصال</span><span class="cn" id="cn"><button class="on" data-c="EG">مصر</button><button data-c="SA">السعودية</button><button data-c="AE">الإمارات</button></span>',1)
t=t.replace('</body>',CHAT_HTML+'</body>',1)
t=t.replace("R();\n</script>","R();"+CHAT_JS+"\n</script>",1)
t=t.replace('href="${x.u}" rel="nofollow noopener" style="color:inherit"','href="${x.u}" rel="nofollow sponsored noopener" style="color:inherit"')
t=t.replace("let S='',G='',O='d';","const CUR={EG:'ج.م',SA:'ر.س',AE:'د.إ'};const NAME={EG:'مصر',SA:'السعودية',AE:'الإمارات'};let C='EG',S='',G='',O='d';")
t=t.replace("let a=D.filter(x=>(!S||x.s==S)","let a=D.filter(x=>x.c==C&&(!S||x.s==S)")
t=t.replace("||'<p>مفيش نتايج.</p>'","||`<div class=\"empty\">${D.some(x=>x.c==C)?'مفيش نتايج.':'عروض '+NAME[C]+' لسه مش متاحة. مبنعرضش غير الأسعار اللي اتأكدنا منها من المواقع الرسمية، وهنفتح القسم أول ما نوثّقها.'}</div>`")
t=t.replace("<em>ج.م</em>","<em>${CUR[C]}</em>").replace("${f(x.o)} ج.م</s>","${f(x.o)} ${CUR[C]}</s>")
t=t.replace("const tp=D.reduce((a,b)=>b.pc>a.pc?b:a);","function TP(){const A=D.filter(x=>x.c==C);const T=document.getElementById('t1');if(!A.length){T.textContent='—';['t2','t3','t4'].forEach(i=>document.getElementById(i).textContent='');return}const tp=A.reduce((a,b)=>b.pc>a.pc?b:a);")
t=t.replace("document.getElementById('t4').textContent='كان '+f(tp.o)+' ج.م · '+tp.s;","document.getElementById('t4').textContent='كان '+f(tp.o)+' '+CUR[C]+' · '+tp.s}TP();document.querySelectorAll('#cn button').forEach(b=>b.onclick=()=>{C=b.dataset.c;S='';document.querySelectorAll('#cn button').forEach(c=>c.classList.toggle('on',c==b));document.querySelectorAll('.bar button[data-s]').forEach((c,i)=>c.classList.toggle('on',i==0));document.getElementById('cmpsec').style.display=C=='EG'?'':'none';TP();R()});")
t=t.replace('<section class="sec" id="compare">','<section class="sec" id="cmpsec"><span id="compare"></span>',1)
t=t.replace("const card=x=>","const card=x=>").replace("function localFind(q){const w=norm(q).split(/\\s+/).filter(x=>x.length>1);return D.map","function localFind(q){const w=norm(q).split(/\\s+/).filter(x=>x.length>1);return D.filter(x=>x.c==C).map")
t=t.replace('__DATA__',json.dumps(pub,ensure_ascii=False))
open('dist/index.html','w').write(t)
open('dist/offers.json','w').write(json.dumps(O,ensure_ascii=False))
print(len(O),'offers; links like',O[0]['u'])
