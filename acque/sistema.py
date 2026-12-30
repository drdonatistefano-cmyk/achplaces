import json,glob,os,sys
sys.path.insert(0,'/home/claude/lavoro'); import acque1 as A
R={}
VIA={'Borgo di Talamone','Borgo di Valcasotto','Borgo di Usseaux','Parco Storico di Bricherasio','Borgo vecchio di Balestrino','Parco Regionale dell\'Appia Antica'}|set(json.load(open('doppi.json')))
TOLTE=set(json.load(open('/home/claude/lavoro/quinto/tolte.json')))
T=[]; usati=set()
for f in sorted(glob.glob('schede-orig/*.jsonl')):
    o=[]
    for l in open(f):
        if not l.strip(): continue
        s=json.loads(l)
        if s.get('k') in TOLTE: continue
        if s['nome'] in VIA: usati.add(s['nome']); continue
        if s['nome'] in R: usati.add(s['nome']); s['nome']=R[s['nome']]
        s.update(json.load(open('correzioni.json')).get(s['nome'],{}) if os.path.exists('correzioni.json') else {})
        o.append(s); s['z']=os.path.basename(f)
    T+=o; open('schede/'+os.path.basename(f),'w').write(''.join(json.dumps(s,ensure_ascii=False)+'\n' for s in o))
print(len(T),'non trovati',set(R)|VIA-usati and '')
if '-v' in sys.argv:
    for s in T:
        for d,g in sorted(A.vicini(s['q'],.35),key=lambda x:x[0])[:3]:
            if g[3]==3 or str(g[5]).lower() and __import__('re').search('spiagg|lago|parco|riserv|cala|grott|cascat|oasi|gol[ae]|isola|faragl|punta|terme',g[1],2): print(s['z'][:2],s['nome'],'·',s['com'],'≈',g[1],round(d*1000),g[0])
