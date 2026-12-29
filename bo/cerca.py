import json,re,sys,time,html,requests,os,unicodedata
from io import BytesIO
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
K=int(sys.argv[1]);S=requests.Session();S.headers['User-Agent']="AchsPlacesGuide/1.0 (https://achplaces.com; info@achplaces.com)"
C='https://commons.wikimedia.org/w/api.php';W='https://www.wikidata.org/w/api.php';os.makedirs('out',exist_ok=True)
FATTI=set(json.load(open('bo/fatti.json')))
Q=[x for i,x in enumerate(json.load(open('bo/coda.json'))) if (0 if x[2]=='Bologna' else 1+i%3)==K and x[0] not in FATTI]
def g(u,p):
    for t in range(6):
        try:r=S.get(u,params={**p,'format':'json'},timeout=50)
        except Exception:time.sleep(4);continue
        if r.status_code==200:
            j=r.json()
            if 'error' not in j:return j
        print('  attesa',r.status_code,r.text[:80].replace(chr(10),' '),r.headers.get('retry-after'),flush=True)
        time.sleep(min(60,int(r.headers.get('retry-after') or 5*(t+1))))
    return {}
P=lambda s:re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',s or ''))).strip()
n=lambda s:re.sub(r'[^a-z0-9]+',' ',''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c)))
NO=re.compile(r'stemma|mappa|\bmap\b|logo|coat of arms|\.svg|\.pdf|\.tiff?$|\.ogg|\.webm|\.djvu|cartolina|manifesto|poster|portrait|ritratto|planimetr|pianta|diagram|signature|incision|engrav|quadreria|dipint|painting|affresc',re.I)
STOP=set('di del della dei delle degli e la il lo le i gli d l a al alla in con sul sulla da dal dalla san santa santo museo palazzo chiesa basilica collezione galleria via'.split())
def info(ts):
    o=[]
    for i in range(0,len(ts),20):
        j=g(C,{'action':'query','titles':'|'.join(ts[i:i+20]),'prop':'imageinfo','iiprop':'url|size|extmetadata|mime','iiurlwidth':330})
        for p in (j.get('query',{}).get('pages') or {}).values():
            ii=(p.get('imageinfo') or [None])[0]
            if not ii or ii.get('mime')not in('image/jpeg','image/png','image/webp') or ii['width']<700:continue
            m=ii.get('extmetadata',{});l=P(m.get('LicenseShortName',{}).get('value'))
            if not re.search(r'^(cc|public|pd|no restr|attribution|fal|gfdl|copyrighted free)',l,re.I) or re.search('nc|nd',l.lower().replace('and','').replace('found','')) and 'cc' in l.lower() and re.search(r'-(nc|nd)',l.lower()):continue
            o.append({'t':p['title'],'u':ii.get('thumburl'),'w':ii['width'],'h':ii['height'],'l':l,'a':P(m.get('Artist',{}).get('value'))[:90],'d':P(m.get('ImageDescription',{}).get('value'))[:140],'pg':ii.get('descriptionurl')})
    return {x['t']:x for x in o}
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17);R={};fila=[];nf=0
def scrivi():
    global fila,nf
    if not fila:return
    I=Image.new('RGB',(1640,205*len(fila)),'white');d=ImageDraw.Draw(I)
    for r,(i,x,cc) in enumerate(fila):
        d.text((6,205*r+3),f"{i}  {x[1]} — {x[2]} ({x[3]})",fill='black',font=F)
        for c,(q,im) in enumerate(cc):I.paste(im,(6+163*c,205*r+26));d.text((9+163*c,205*r+28),str(c),fill='red',font=F)
    I.save(f'out/f{K}-{nf:02d}.jpg',quality=80);nf+=1;fila=[]
def thumb(u):
    for t in range(5):
        try:
            r=S.get(u,timeout=40)
            if r.status_code==200:
                time.sleep(.15);i=Image.open(BytesIO(r.content)).convert('RGB');i.thumbnail((160,170));return i
            print('  foto',r.status_code,r.headers.get('retry-after'),flush=True)
        except Exception as x:print('  foto',str(x)[:60],flush=True)
        time.sleep(min(30,int(r.headers.get('retry-after') or 3*(t+1))))
for i,x in enumerate(Q):
    pid,nome,com,pv,la,lo,vero=x;base=re.split(r' [–(]|[«:]',nome)[0].strip();parti=[base]+[p.strip() for p in re.split(r' e | – ',nome) if len(p)>8][:3];T=[]
    for q in dict.fromkeys(parti):
        j=g(W,{'action':'wbsearchentities','search':q,'language':'it','limit':4});ids=[e['id'] for e in j.get('search',[])]
        if ids:
            e=g(W,{'action':'wbgetentities','ids':'|'.join(ids),'props':'claims'}).get('entities',{})
            for v in e.values():
                c=v.get('claims',{});
                try:
                    p=c['P625'][0]['mainsnak']['datavalue']['value']
                    if abs(p['latitude']-la)>.12 or abs(p['longitude']-lo)>.16:continue
                    T+=['File:'+z['mainsnak']['datavalue']['value'] for z in c.get('P18',[])]
                    for z in c.get('P373',[]):
                        T+=[m['title'] for m in g(C,{'action':'query','list':'categorymembers','cmtitle':'Category:'+z['mainsnak']['datavalue']['value'],'cmtype':'file','cmlimit':14}).get('query',{}).get('categorymembers',[])]
                except KeyError:pass
        T+=[m['title'] for m in g(C,{'action':'query','list':'search','srsearch':f'{q} {com}','srnamespace':6,'srlimit':9}).get('query',{}).get('search',[])]
    if vero:T+=[m['title'] for m in g(C,{'action':'query','list':'geosearch','gscoord':f'{la}|{lo}','gsradius':90 if com=='Bologna' else 250,'gsnamespace':6,'gslimit':14}).get('query',{}).get('geosearch',[])]
    T=[t for t in dict.fromkeys(T) if not NO.search(t)][:45];D=info(T);w=set(n(nome).split())-STOP-set(n(com).split())
    L=[D[t] for t in T if t in D];L.sort(key=lambda q:-len(w&set(n(q['t']+' '+q['d']).split()))*3-(q['w']>=q['h']))
    L=L[:10]
    with ThreadPoolExecutor(2) as ex:ims=list(ex.map(lambda q:thumb(q['u']),L))
    L=[(q,m) for q,m in zip(L,ims) if m][:20];R[pid]=[q for q,_ in L];print(K,i,nome,len(L),flush=True)
    for z in range(0,max(1,len(L)),10):fila.append((pid+('' if z==0 else ' +10'),x,L[z:z+10]))
    if len(fila)>=8:scrivi()
    json.dump(R,open(f'out/r{K}.json','w'),ensure_ascii=False)
scrivi()
