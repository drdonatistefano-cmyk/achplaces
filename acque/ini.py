import requests,json,time
S=requests.Session();S.headers['User-Agent']='AchsPlacesGuide/1.0 (https://achplaces.com; info@achplaces.com)'
for i,f,g in json.load(open('acque/ini.json')):
    for px,su in ((960,''),)+(((1920,'-g'),) if g else ()):
        for q in (px,1280,500) if su else (px,500):
            for t in range(5):
                r=S.get('https://upload.wikimedia.org/wikipedia/commons/thumb/'+f.replace('/500px-',f'/{q}px-'),timeout=60)
                if r.status_code!=429: break
                time.sleep(15*(t+1))
            if r.status_code==200: open(f'out/{i}{su}.jpg','wb').write(r.content); break
        print(r.status_code,q,i+su,flush=True); time.sleep(1.5)
