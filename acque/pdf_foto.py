import requests,time,re,urllib.parse,json
esiti={}
for i,u in enumerate(open('acque/pdf-foto.txt').read().split()):
    nome=urllib.parse.unquote(u.split('/')[-2]); fatto=0
    for w in (1280,960,500):
        v=re.sub(r'/\d+px-',f'/{w}px-',u)
        for k in range(3):
            r=requests.get(v,headers={'User-Agent':'AchPlaces/1.0 (https://achplaces.com; info@achplaces.com)'},timeout=60)
            if r.status_code==200: open(f'out/{i:02d}.jpg','wb').write(r.content); fatto=w; break
            time.sleep(5)
        if fatto: break
    esiti[i]=[nome,fatto]; time.sleep(1)
json.dump(esiti,open('out/esiti.json','w'),ensure_ascii=False,indent=0); print(esiti)
