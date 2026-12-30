import json,glob,re,os,sys
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ThreadPoolExecutor
Q='/home/claude/lavoro/xfoto/'; M={}
for f in glob.glob(Q+'meta-*.json'): M.update(json.load(open(f)))
S=[json.loads(l) for f in sorted(glob.glob('/home/claude/lavoro/acque/schede-orig/x*.jsonl')) for l in open(f) if l.strip()]
N=json.load(open(Q+'scelta.json')) if os.path.exists(Q+'scelta.json') else {}
C=[]
for s in S:
    a=[f"{s['k']}~{i}" for i in range(4) if f"{s['k']}~{i}" in M]
    if a: C.append((s['k'],N.get(s['k'],a[0]),s['nome'],s['com'],len(a)))
    else: print('senza foto',s['k'],s['nome'])
json.dump(C,open(Q+'prime.json','w'),ensure_ascii=False); os.makedirs(Q+'fogli',exist_ok=True); F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12)
def g(k):
    t=Image.open([p for p in glob.glob(Q+'grande/'+M[k][0])][0]); t.thumbnail((236,170)); return t.convert('RGB')
def foglio(z):
    P=C[z:z+56]; im=Image.new('RGB',(8*240,7*205),'white'); d=ImageDraw.Draw(im)
    for i,(k,m,n,c,a) in enumerate(P):
        x,y=i%8*240,i//8*205; im.paste(g(m),(x,y)); d.text((x,y+172),f'{z+i}'+('' if M[m][6]=='acque-P18' else '*')+f' {n[:28]}',fill='black',font=F); d.text((x,y+187),c[:30],fill='#666',font=F)
    im.save(f'{Q}fogli/{z//56:02d}.jpg',quality=84)
for z in range(0,len(C),56): foglio(z)
print(len(S),len(C))
