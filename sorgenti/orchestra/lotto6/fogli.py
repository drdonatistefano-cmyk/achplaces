"""Scarica le foto trovate dal ramo e fa i fogli, con sotto il NOME VERO del file. Uso: python3 fogli.py RAMO CARTELLA"""
import json,glob,os,sys,subprocess,collections
from PIL import Image,ImageDraw,ImageFont
B,L=sys.argv[1:3];os.makedirs(L,exist_ok=True);os.chdir(L);M={}
for i in range(5):
    if subprocess.run(['git','-C','/tmp/lotto','fetch','-q','origin',f'{B}-foto-{i}'],capture_output=True).returncode: continue
    os.makedirs(f'x{i}',exist_ok=True);subprocess.run(f'git -C /tmp/lotto archive FETCH_HEAD | tar x -C x{i}; cp -rn x{i}/img x{i}/grande . ',shell=True)
    for f in glob.glob(f'x{i}/meta*.json'): M.update(json.load(open(f)))
subprocess.run('rm -rf x?',shell=True);json.dump(M,open('M.json','w'));G=collections.defaultdict(list)
for a in M:G[a.split('~')[0]].append(a)
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11);it=[(g,j,a) for g in G for j,a in enumerate(G[g],1)];W,H,C,R=250,222,7,6
for p in range(0,len(it),C*R):
    im=Image.new('RGB',(W*C,H*R),'white');d=ImageDraw.Draw(im)
    for n,(g,j,a) in enumerate(it[p:p+C*R]):
        x,y=n%C*W,n//C*H;t=Image.open('img/'+M[a][0]).convert('RGB');t.thumbnail((W-6,170));im.paste(t,(x+3,y+3))
        d.text((x+3,y+176),f'{g[:32]} {j}',fill='black',font=F);d.text((x+3,y+190),M[a][5][:38],fill='blue',font=F);d.text((x+3,y+204),M[a][5][38:76],fill='blue',font=F)
    im.save(f'foglio{p//(C*R)}.jpg',quality=80)
print(len(M),len(G),len(glob.glob('foglio*.jpg')))
