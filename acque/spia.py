import requests, re
H = {'User-Agent': 'AchsPlacesGuide/1.0 (https://achplaces.com; info@achplaces.com)'}; B='https://www.lombardiabeniculturali.it'; S=requests.Session(); S.headers.update(H)
base=set(re.findall(r'href=["\']([^"\'#]+)', S.get(B+'/architetture/').text)); u='/architetture/luoghi/'
for i in range(5):
    r=S.get(B+u if u[0]=='/' else u,timeout=60); L=[a for a in dict.fromkeys(re.findall(r'href=["\']([^"\'#]+)', r.text)) if a not in base]
    print('==',u,r.status_code,len(L),L[:40],L[-12:]); 
    if '/schede/' in u: print(re.sub(r'<[^>]+>|\s+',' ',r.text)[:6000]); print([r.text[m.start()-60:m.end()+90] for m in re.finditer(r'(?i)latlng|latitud|maps',r.text)][:6]); break
    n=[a for a in L if '/schede/' in a and 'stampa' not in a] or [a for a in L if 'architetture' in a and a!=u]
    if not n: print(r.text[8000:12000]); break
    u=n[0]
