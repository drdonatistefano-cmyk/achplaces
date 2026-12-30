import json,glob,sys,os,collections
from PIL import Image,ImageDraw,ImageFont
D='/home/claude/lavoro/acque/foto'; M=json.load(open(D+'/tutte.json')); P=collections.defaultdict(list)
for k in M: P[k.split('~')[0]].append(k)
import re; sys.path.insert(0,'/home/claude/lavoro'); import acque1 as A
S={}
for f in sorted(glob.glob('/home/claude/lavoro/acque/schede/*.jsonl')):
    for l in open(f): s=json.loads(l); S[A.sl(s['nome']).replace(' ','-')+'-'+s['istat']]=s
fatti=json.load(open(D+'/fogliati.json')) if os.path.exists(D+'/fogliati.json') else []
L=[p for p in S if p in P and p not in fatti]; F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15); os.makedirs(D+'/fogli',exist_ok=True); n0=len(glob.glob(D+'/fogli/*.jpg')); idx=json.load(open(D+'/indice.json')) if os.path.exists(D+'/indice.json') else {}
for z in range(0,len(L),8):
    im=Image.new('RGB',(6*262,8*205),'white'); d=ImageDraw.Draw(im); g=[]
    for r,p in enumerate(L[z:z+8]):
        s=S[p]; num=len(fatti)+z+r+1; idx[str(num)]=p; d.text((4,r*205+2),f"{num}. {s['nome']} ({s['com']}) — {s['cat'].split('/')[1]}",fill='black',font=F)
        for c,k in enumerate(sorted(P[p],key=lambda k:int(k.split('~')[1]))):
            t=Image.open(D+'/grande/'+M[k][0]); t.thumbnail((258,162)); im.paste(t,(c*262,r*205+22)); d.text((c*262+3,r*205+185),f"{chr(97+c)} {M[k][5][:27]}",fill='#444',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11))
    im.save(f'{D}/fogli/f{n0+z//8:03d}.jpg',quality=82)
json.dump(fatti+L,open(D+'/fogliati.json','w')); json.dump(idx,open(D+'/indice.json','w')); print(len(L),'luoghi,',len(glob.glob(D+'/fogli/*.jpg')),'fogli')
