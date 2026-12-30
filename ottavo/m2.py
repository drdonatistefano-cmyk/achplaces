import json,sys,re
sys.path.insert(0,'/home/claude/lavoro'); import acque1 as A
D=json.load(open('/home/claude/lavoro/ottavo/etr.json'))
for i in sys.argv[2].split(','):
    y=D[i]; v=[f"{g[1]} {d:.1f}km" for d,g in sorted(A.vicini(y['q'],2.5))[:5]]
    print(f"[{i}] {y['n']} | {y['z'][:3]} {[round(a,5) for a in y['q']]} foto:{bool(y['img'])} VICINI {v}")
    for s,u,t,x in y['f'][:2]: 
        x=re.sub(r'\s+',' ',x); m=x.lower().find(max(y['w'],key=len)); print('  ',u,'|',t,'\n    ',x[max(0,m-150):][:int(sys.argv[1])])
