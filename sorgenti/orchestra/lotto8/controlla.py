import json,re,sys,glob
sys.path[:0]=['/home/claude/lavoro','/home/claude/ristoranti-archivio/strumenti']
import acque1 as A, luoghi_da_portali as L
CF=L.Confini('/home/claude/lavoro/comuni.geojson'); I=L.abbinatore('/home/claude/pub'); G,CG=I.leggi_guida('/home/claude/pub/sorgenti'); IST={c['istat']:c for c in L.comuni_archivio('/home/claude/pub')}
CAT={'sacro/Cimiteri monumentali','sacro/Complessi monumentali','locale/Mercati storici','locale/Artigianato','locale/Motori','natura/Mare e spiagge','natura/Laghi e fiumi','natura/Parchi e riserve naturali','natura/Grotte e geositi',"natura/Paesaggi e zone d'interesse",'locale/Angoli nascosti','locale/Terme','storia/Archeologia','storia/Borghi','storia/Borghi abbandonati','natura/Giardini botanici','natura/Parchi urbani','natura/Montagna','musei/Archeologici','storia/Castelli e fortezze','storia/Torri','storia/Palazzi e ville','storia/Teatri storici','storia/Piazze e centro storico','storia/Monumenti e memoriali','sacro/Chiese e pievi','sacro/Santuari','sacro/Abbazie e monasteri','sacro/Cattedrali e duomi','sacro/Basiliche','musei/Tematici','musei/Arte antica','musei/Arte moderna','musei/Case museo','musei/Scienza e università','musei/Storia della città','natura/Colline e sentieri','locale/Enogastronomia'}
NOD=re.compile(r'wikipedia|tripadvisor|google|booking|airbnb|facebook|instagram|youtube|blog|wordpress|sardegnainblog|paradisola|holiday|hotel|camping|bbplanet|repubblica|corriere\.it|ilgiornale|siviaggia|viaggiamo|weekendpremium|getyourguide|viator|spiagge\.it|trovaspiagge|musement|beachatlas|outdooractive|komoot|alltrails|wikiloc|pinterest|quotidiano|skyscanner|expedia|lonelyplanet|michelin',re.I)
VIET=re.compile(r'imperdibil|mozzafiato|paradis|da sogno|gioiell|incantevol|vi aspett|ti aspett|un must|magic[oaih]|suggestiv[oaie]+ e |perfett[oaei] per chi|cuore pulsante|vero e proprio|—|–',re.I)
def nuovo(istat,com): return not any(k==istat or A.sl(v[0])==A.sl(com) for k,v in CG.items())
def fonti_testo(z):
    T={}
    for f in glob.glob('/home/claude/lavoro/acque/pacchi/*-candidati.json') if z=='tutte' else [f'/home/claude/lavoro/acque/pacchi/{z}-candidati.json']:
        for x in json.load(open(f)):
            for y in x['fonti']: T[y['u']]=T.get(y['u'],'')+' '+y['x']
    return T
def main(z,muto=False):
    E=[];AV=[];S=[];T=fonti_testo(z); nl={}
    for n,l in enumerate(open(f'/home/claude/lavoro/acque/schede/{z}.jsonl'),1):
        if not l.strip(): continue
        try: s=json.loads(l)
        except Exception as e: E.append(f'riga {n}: JSON {e}'); continue
        S.append(s); k=s.get('nome','?'); e=lambda t:E.append(f'{k}: {t}'); a=lambda t:AV.append(f'{k}: {t}')
        m=[c for c in('nome','com','istat','pv','cat','dur','prezzo','desc','perche','ind','q','p','fonti','en') if not s.get(c)]
        if m: e(f'mancano {m}'); continue
        for c in('nome','desc','perche','ind','note','lede','prezzo'):
            if re.search(r'[|;^\n]',s.get(c) or ''): e(f'segno vietato in {c}')
        if s['cat'] not in CAT: e('categoria '+s['cat'])
        if s['dur'] not in('short','mid','long'): e('durata')
        if set(s.get('flag') or '')-set('vuwb'): e('flag')
        if ('w' in (s.get('flag') or ''))!=bool(s.get('note')): e('w e note vanno insieme')
        if not 200<=len(s['desc'])<=520: e(f"desc di {len(s['desc'])} caratteri")
        if not 20<=len(s['perche'])<=100: e(f"perche di {len(s['perche'])} caratteri")
        if len(s['nome'])>60: e('nome lungo')
        for c in('desc','perche','lede'):
            v=VIET.search(s.get(c) or ''); 
            if v: e(f'parola vietata in {c}: {v.group(0)}')
            if s.get(c) and not (s['en'].get(c) or '').strip(): e(f'manca en.{c}')
        if s.get('note') and not s['en'].get('note'): e('manca en.note')
        if s['en'].get('desc') and not .6<len(s['en']['desc'])/len(s['desc'])<1.5: a('inglese di lunghezza strana')
        for y in s['fonti']:
            if not y['u'].startswith('https://') or NOD.search(y['u'].split('/')[2]) or re.search(r'[|;^ ]',y['u']): e('fonte non ammessa '+y['u'])
            if not y.get('t') or re.search(r'[|;^]',y['t']): e('titolo della fonte')
        c=IST.get(s['istat'])
        if not c: e('istat sconosciuto '+str(s['istat']))
        q=s['q']; d=None
        for r in(0,.005,.012,.025,.04):
            for i,j in((0,0),(r,0),(-r,0),(0,r),(0,-r),(r,r),(-r,-r),(r,-r),(-r,r)):
                d=CF.dentro(q[0]+i*.8,q[1]+j)
                if d: break
            if d: break
        if not d: e(f'punto {q} lontano dalla terra')
        elif d[2]!=s['istat'] and A.sl(d[0])!=A.sl(s['com']): (e if r<.03 else a)(f"il punto cade a {d[0]} ({d[1]}, istat {d[2]}), non a {s['com']}")
        g=A.gia(s['nome'],q)
        if g: e(f'già in guida: {g}')
        for o in S[:-1]:
            if A.km(o['q'],q)<.05: a(f"stesso punto di {o['nome']}")
            if A.sl(o['nome'])==A.sl(s['nome']) and A.km(o['q'],q)<15: e('doppione nel file')
            if o['perche']==s['perche']: e('perche ripetuto')
        if nuovo(s['istat'],s['com']):
            nl.setdefault(s['com'],[]).append(s)
        t=' '.join(T.get(y['u'],'') for y in s['fonti']); 
        if t:
            w=A.sl(s['desc']).split(); tt=' '+A.sl(t)+' '
            for i in range(len(w)-8):
                if ' '+' '.join(w[i:i+9])+' ' in tt: e('frase copiata: «'+' '.join(w[i:i+9])+'»'); break
            if len(t)>1500 or len(s['fonti'])==1:
                nt=re.sub(r'\D+',' ',t).split()
                for x in re.findall(r'\d[\d.,]*',s['desc']):
                    if not set(re.findall(r'\d+',x))<=set(nt): a(f'numero {x} non trovato nel testo pronto della fonte')
    for c,v in nl.items():
        if not any(s.get('lede') for s in v): E.append(f"comune nuovo {c}: serve lede (e en.lede) in una scheda ({v[0]['nome']})")
        for s in v:
            if s.get('lede') and not 90<=len(s['lede'])<=300: E.append(f"{s['nome']}: lede di {len(s['lede'])} caratteri")
    if not muto: print(len(S),'schede;',len(E),'ERRORI'); print('\n'.join(E)); print(len(AV),'avvisi'); print('\n'.join(AV))
    return S,E,AV
if __name__=='__main__': main(sys.argv[1])
