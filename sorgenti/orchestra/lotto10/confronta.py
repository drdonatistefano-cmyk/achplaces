import json,re,unicodedata
L=json.load(open('/tmp/l8/mt.json'))
N=lambda s:''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c))
for r in open('/tmp/l8/lotto10/n.txt'):
    f=r.rstrip('\n').split('|');x=L[int(f[0])]
    src=N(' '.join(s.get('titolo','')+' '+s.get('x','') for s in x['fonti'])+' '+x['com']+' '+x['n'])
    t=' '.join([f[6],f[7],f[8]]+([f[11]] if len(f)>11 else []))
    w=[a for a in re.findall(r"[a-z0-9ªàèéìòù]+",N(t)) if (len(a)>4 or a.isdigit())]
    m=[];[m.append(a) for a in w if a[:max(4,len(a)-2)] not in src and a not in m]
    print(f"#{f[0]} {f[1]} [{x['com']}] len{len(src)}: {' '.join(m)}")
