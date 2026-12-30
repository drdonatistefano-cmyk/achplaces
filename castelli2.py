import json,sys,collections,re
sys.path[:0]=['/home/claude/lavoro']; import acque1 as A
P={f['properties']['com_istat_code']:f['properties'] for f in json.load(open('comuni.geojson'))['features']}
FAM=[('c',r'\b(castell\w*|castel|rocc\w*|fort\w*|maniero|bastion\w*|cassero|schloss|burg|cittadella|torrione|chateau)\b'),('p',r'\b(palazz\w*|villa|reggia|casa|broletto|ca)\b'),('t',r'\b(torr\w*|campanile)\b'),('m',r'\b(mura|porta|cinta)\b')]
STO=set('visconteo sforzesco scaligero estense malatestiana svevo aragonese normanno angioino medievale ducale comunale antico antica vecchio vecchia nuovo nuova borgo ruderi resti rovine museo musei civici civico centro storico parco area complesso san santa santo ex chiesa'.split())
def scomp(n,com):
    s=A.sl(n);f={k for k,r in FAM if re.search(r,s)}
    w=A.par(re.sub('|'.join(r for _,r in FAM),' ',s));cw=A.par(com or '')|{'comune'}
    return f,{x for x in w if x not in cw},{x for x in w if x not in cw and x not in STO}
def stesso(n,q,com):
    f,w,k=scomp(n,com)
    for d,g in A.vicini(q,6):
        f2,w2,k2=scomp(g[1],com)
        if f&f2:
            if d<.35 or (k and k&k2) or ((not k or not k2) and d<1.6): return g
        if k and k<=k2 and d<1: return g
        if not f2 and d<.08: return g
        if f&f2=={} : pass
    return A.gia(n,q)
if __name__=='__main__':
    L=json.load(open('castelli-mancanti.json'));C=collections.defaultdict(collections.Counter);O=[]
    for x in L:
        if not x['istat']: C[x['t']]['senza comune']+=1;continue
        p=P.get(x['istat'][0])
        if not p: continue
        if stesso(x['n'],x['q'],p['name']): C[x['t']]['già nella guida']+=1;continue
        x['com']=p['name'];x['pv']=p['prov_acr'];im=bool(x['img'] or x['cat']);C[x['t']]['manca']+=1;C[x['t']]['manca con foto']+=im;C[x['t']]['foto+voce']+=bool(im and x['wp']);O.append(x)
    json.dump(O,open('castelli-veri.json','w'),ensure_ascii=False)
    for k,v in C.items(): print(k,dict(v))
    X=[x for x in O if x['t'] in('castello','rocca','fortezza') and x['wp'] and (x['img'] or x['cat'])];X.sort(key=lambda x:-x['sl']);print(len(X),'comuni',len({x['istat'][0] for x in X}));print([(x['n'],x['com'],x['sl']) for x in X[:110]])
    print(collections.Counter(P[x['istat'][0]]['reg_name'] for x in X))
