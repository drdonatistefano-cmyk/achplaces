import sys,re,statistics,json
src=open('sorgenti/scorri/prova_blocco_apertura.py',encoding='utf-8').read()
pre=src[:src.index('def giro(b):')]
exec(pre)
DOM="""()=>{const t=performance.now();for(let k=0;k<6;k++){const d=document.createElement('div');let h='';for(let i=0;i<1500;i++)h+='<article class="c'+i%7+'"><h3>Luogo '+i+'</h3><p>Testo <b>breve</b> di prova</p></article>';d.innerHTML=h;document.body.appendChild(d);d.offsetHeight;d.querySelectorAll('h3').forEach(x=>x.textContent+=' a');d.offsetHeight;d.remove()}return performance.now()-t}"""
JS="""()=>{const t=performance.now();const a=[];for(let i=0;i<30000;i++)a.push({id:'comune-'+i,n:i,t:'testo di prova '+i});const s=JSON.stringify(a);for(let k=0;k<3;k++)JSON.parse(s);return performance.now()-t}"""
with sync_playwright() as p:
    b=p.chromium.launch(); out=[]
    for lento in (1,2.5,4,5.5,7):
        v=[];cal={}
        for _ in range(5):
            c=b.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True,locale="it-IT");g=c.new_page()
            c.route("**/*",lambda r:r.continue_() if "127.0.0.1" in r.request.url else r.abort())
            g.goto("about:blank")
            if lento==1:
                for n,q in(("conto",CONTO),("dom",DOM),("json",JS)): cal.setdefault(n,[]).append(min(g.evaluate(q) for _ in range(5)))
            c.new_cdp_session(g).send("Emulation.setCPUThrottlingRate",{"rate":lento});g.add_init_script(ASCOLTA)
            g.goto(f"http://127.0.0.1:{s.server_address[1]}/scorri/");g.wait_for_selector("html.pronta",state="attached",timeout=60000);g.wait_for_timeout(4500)
            l=g.evaluate("__l");v.append((round(sum(max(0,d-50) for d in l)),round(sum(l))));c.close()
        print("RIGA",json.dumps({"lento":lento,"blocco":statistics.median(x[0] for x in v),"somma":statistics.median(x[1] for x in v),"v":[x[0] for x in v],**{k:round(statistics.median(x),1) for k,x in cal.items()}}),flush=True)
