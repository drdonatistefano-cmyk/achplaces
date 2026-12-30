import json,time,urllib.request,urllib.parse,sys
UA={'User-Agent':'AchPlaces/1.0 (https://achplaces.com; guida gratuita)','Accept':'application/sparql-results+json'}
def q(s):
    for t in range(4):
        try:
            r=urllib.request.Request('https://query.wikidata.org/sparql',data=urllib.parse.urlencode({'query':s}).encode(),headers=UA)
            return json.load(urllib.request.urlopen(r,timeout=90))['results']['bindings']
        except Exception as e: err=e; time.sleep(8*(t+1))
    print('ERR',err); return None
SEL='''SELECT ?i ?iLabel ?c (SAMPLE(?im) AS ?img) (SAMPLE(?cc) AS ?cat) (SAMPLE(?s) AS ?sito) (SAMPLE(?ist) AS ?istat) (SAMPLE(?cl) AS ?com) (SAMPLE(?fine) AS ?chiuso) WHERE { %s
 ?i wdt:P17 wd:Q38. OPTIONAL{?i wdt:P625 ?c} OPTIONAL{?i wdt:P18 ?im} OPTIONAL{?i wdt:P373 ?cc} OPTIONAL{?i wdt:P856 ?s} OPTIONAL{?i wdt:P576|wdt:P3999 ?fine}
 OPTIONAL{?i wdt:P131 ?m. ?m wdt:P635 ?ist. ?m rdfs:label ?cl. FILTER(lang(?cl)="it")}
 SERVICE wikibase:label{bd:serviceParam wikibase:language "it,en,sc"} } GROUP BY ?i ?iLabel ?c'''
Q={
 'musei':'?i wdt:P31/wdt:P279* wd:Q33506.',
 'nuraghi':'?i wdt:P31/wdt:P279* wd:Q208512.',
 'giganti':'?i wdt:P31/wdt:P279* wd:Q1137365.',
 'etruschi':'?i wdt:P2596 wd:Q17161.',
 'archeo':'?i wdt:P31/wdt:P279* wd:Q839954.',
 'castelli':'?i wdt:P31/wdt:P279* wd:Q23413.',
}
if __name__=='__main__':
    for k,v in Q.items():
        r=q(SEL%v)
        if r is None: continue
        d={}
        for b in r:
            g=lambda x:b.get(x,{}).get('value','')
            d[g('i').split('/')[-1]]={'n':g('iLabel'),'c':g('c'),'img':g('img'),'cat':g('cat'),'sito':g('sito'),'istat':g('istat'),'com':g('com'),'chiuso':g('chiuso')}
        json.dump(d,open(f'wd-{k}.json','w'),ensure_ascii=False); print(k,len(d),'con punto',sum(bool(x['c']) for x in d.values()),'con foto',sum(bool(x['img']) for x in d.values()),list(x['n'] for x in d.values())[:4]); time.sleep(3)
