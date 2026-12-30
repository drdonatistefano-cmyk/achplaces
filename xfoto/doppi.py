import json,glob,math,re,sys
sys.path[:0]=['/home/claude/lavoro/acque','/home/claude/lavoro']
import controlla as K
I=K.I;P=json.load(open('/home/claude/pub/sorgenti/data/coord-luoghi.json'))
STOP=set("di del della dei delle degli il la lo le i gli e a al alla ai da san santa santo sant in ed museo castello torre torri villa palazzo chiesa porta rocca borgo ponte pieve parco giardino giardini teatro piazza casa santuario d l s nuraghe monte valle centro storico necropoli abbazia forte fortezza dell all sul suo sua suoi con".split())
V=set(json.load(open('via.json')));n=lambda s:set(I.slugify(s).split('-'))-STOP
for f in sorted(glob.glob('/home/claude/lavoro/acque/schede-orig/x*.jsonl')):
    for l in open(f):
        s=json.loads(l)
        if s['k'] in V: continue
        a=n(s['nome'])-n(s['com']) or n(s['nome']);r=[]
        for i,q in P.items():
            d=math.hypot((q[0]-s['q'][0])*111320,(q[1]-s['q'][1])*111320*math.cos(math.radians(s['q'][0])))
            if d>9000: continue
            t=i.split('--')[-1];b=n(t)
            if d<45 and (q[2:3]!=['m'] ) or a and a<=b and d<4000 or b and len(b)>0 and b<=a and d<1500: r.append((round(d),i))
        if r: print(f[-9:-6],s['k'],s['nome'],s['com'],s['cat'],sorted(r)[:4],sep=' | ')
