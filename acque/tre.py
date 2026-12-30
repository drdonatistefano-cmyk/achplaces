import json,os,glob
R={'naz-sciaves-bz--biotopo-sommersurs':'naz-sciaves-bz--biotopo-sommers-rs','ollomont-ao--lago-fenetre':'ollomont-ao--lago-fen-tre','riva-di-solto-bg--bogn-di-riva-di-solto':'riva-di-solto-bg--b-gn-di-riva-di-solto'}
f='sorgenti/data/coord-luoghi.json'; P=json.load(open(f)); 
for a,b in R.items():
    if a in P: P[b]=P.pop(a)
    for d in('f','g','c'):
        if os.path.exists(f'{d}/{a}.webp'): os.rename(f'{d}/{a}.webp',f'{d}/{b}.webp')
json.dump(P,open(f,'w'),ensure_ascii=False,separators=(',',':'))
import hashlib
m=json.load(open('manifest.json')); F=json.load(open(m['foto']))
for a,b in R.items():
    if a in F: F[b]=F.pop(a)
b=json.dumps(dict(sorted(F.items())),ensure_ascii=False,separators=(',',':')).encode(); n=f"foto.{hashlib.sha256(b).hexdigest()[:10]}.json"
if n!=m['foto']: open(n,'wb').write(b); os.remove(m['foto']); m['foto']=n; json.dump(m,open('manifest.json','w'),ensure_ascii=False)
f='sorgenti/scorri/carboncini.json'; c=json.load(open(f)); json.dump(sorted(R.get(x,x) for x in c),open(f,'w'),ensure_ascii=False,separators=(',',':'))
b=json.load(open('/home/claude/lavoro/acque/buone.json'))
for s in b: s['pid']=R.get(s['pid'],s['pid'])
json.dump(b,open('/home/claude/lavoro/acque/buone.json','w'),ensure_ascii=False); print('ok')
