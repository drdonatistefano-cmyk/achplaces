import json,glob,re,sys
sys.path.insert(0,'/home/claude/lavoro'); import acque1 as A
from urllib.parse import unquote
W=json.load(open('wikidata.json')); O=json.load(open('osm.json')); GW=[(w,x) for w,x in W.items() if x['n']]
import collections; H=collections.defaultdict(list)
for w,x in GW: H[int(x['q'][0]*10),int(x['q'][1]*10)].append((w,x))
OH=collections.defaultdict(list)
for o in O:
    if any(k in o[4] for k in('image','wikimedia_commons','wikidata')): OH[int(o[1]*10),int(o[2]*10)].append(o)
def k(s): return A.sl(s['nome']).replace(' ','-')+'-'+s['istat']
def main(fs):
    C=[]
    for f in fs:
        for l in open(f):
            s=json.loads(l); q=s['q']; f_=cat=''; w=s.get('wd') or ''; x=W.get(w)
            if x and A.km(x['q'],q)>6: x=None; w=''
            if not x:
                c=[(w2,x2) for a in(-1,0,1) for b in(-1,0,1) for w2,x2 in H[int(q[0]*10)+a,int(q[1]*10)+b] if A.km(x2['q'],q)<3 and A.par(x2['n']) and (A.par(x2['n'])==A.par(s['nome']))]
                if c: w,x=min(c,key=lambda z:A.km(z[1]['q'],q))
            if x: f_=unquote(x['img'].split('FilePath/')[-1]) if x['img'] else ''; cat=x['cat']
            for a in(-1,0,1):
                for b in(-1,0,1):
                    for o in OH[int(q[0]*10)+a,int(q[1]*10)+b]:
                        if A.km([o[1],o[2]],q)<2 and A.par(o[4].get('name',''))==A.par(s['nome']) and A.par(s['nome']):
                            v=o[4].get('wikimedia_commons',''); 
                            if v.startswith('Category:') and not cat: cat=v[9:]
                            elif v.startswith('File:') and not f_: f_=v[5:]
                            if not w: w=o[4].get('wikidata','')
            t=s['cat']+s['nome']; r=300 if 'Grott' in t else 1500 if 'Parchi' in t or 'Paesaggi' in t else 700 if 'Lag' in s['nome'] else 400
            C.append({'p':k(s),'n':s['nome'],'com':s['com'].split('/')[0],'xy':q,'r':r,'file':f_,'cat':cat,'q':w})
    return C
if __name__=='__main__':
    C=main(sorted(glob.glob(sys.argv[1]))); print(len(C),len({c['p'] for c in C}),'file',sum(bool(c['file']) for c in C),'cat',sum(bool(c['cat']) for c in C)); json.dump(C,open('/home/claude/acqwt/acque/coda.json','w'),ensure_ascii=False)
