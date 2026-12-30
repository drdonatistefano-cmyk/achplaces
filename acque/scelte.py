import json,glob,sys
from PIL import Image,ImageDraw,ImageFont
D='/home/claude/lavoro/acque/foto'; M=json.load(open(D+'/tutte.json')); I=json.load(open(D+'/indice.json')); V=json.load(open(D+'/vie.json')) if glob.glob(D+'/vie.json') else []
C={}
for f in sorted(glob.glob(D+'/scelte-*.txt')):
    for l in open(f):
        a=l.split()
        if len(a)==2 and a[1]!='-' and a[0] not in V:
            k=I[a[0]]+'~'+str(ord(a[1])-97)
            if k in M: C[a[0]]=k
            else: print('manca',l.strip())
json.dump(C,open(D+'/scelte.json','w')); print(len(C),'righe',sum(1 for f in glob.glob(D+'/scelte-*.txt') for l in open(f)))
u={}
for n,k in C.items(): u.setdefault(M[k][5],[]).append(n)
print('stesso file per più luoghi',[v for v in u.values() if len(v)>1])
if '-m' in sys.argv:
    F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',10); L=list(C.items())
    for z in range(0,len(L),110):
        im=Image.new('RGB',(11*150,10*128),'white'); d=ImageDraw.Draw(im)
        for i,(n,k) in enumerate(L[z:z+110]):
            t=Image.open(D+'/grande/'+M[k][0]); t.thumbnail((147,100)); x,y=i%11*150,i//11*128; im.paste(t,(x,y)); d.text((x,y+101),n+' '+I[n][:20],fill='black',font=F); d.text((x,y+113),M[k][5][:23],fill='#555',font=F)
        im.save(f'{D}/m{z//110}.jpg',quality=85)
