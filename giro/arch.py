import json,requests,time,urllib.parse as U
out={}
for u in json.load(open('giro/morti.json')):
    for k in range(4):
        try:
            r=requests.get('https://archive.org/wayback/available',params={'url':u,'timestamp':'20251001'},headers={'User-Agent':'AchsPlacesGuide/1.0 (https://achplaces.com)'},timeout=40)
            if r.status_code==200: c=(r.json().get('archived_snapshots') or {}).get('closest') or {}; out[u]=c.get('url') if c.get('status')=='200' else None; break
        except Exception as e: out[u]='err '+type(e).__name__
        time.sleep(4*(k+1))
    if not out.get(u):
        try:
            r=requests.get('https://web.archive.org/cdx/search/cdx',params={'url':u,'output':'json','filter':'statuscode:200','limit':-1},timeout=60); j=r.json(); out[u]=f'https://web.archive.org/web/{j[-1][1]}/{j[-1][2]}' if len(j)>1 else None
        except Exception as e: out.setdefault(u,None)
    time.sleep(1)
json.dump(out,open('esito-arch.json','w'))
