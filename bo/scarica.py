import json, sys
src = open('acque/foto4.py').read(); sys.argv = ['x', '0/1']; exec(src[:src.index("k, n = map(int")]); import os
os.makedirs('out/img', exist_ok=True); os.makedirs('out/grande', exist_ok=True); M = {}
for x in json.load(open('bo/scelte.json')):
    j = ask(**II, titles=x['t']); g = j['query']['pages'][0]; i = g['imageinfo'][0]; e = {k: pul(z.get('value')) for k, z in (i.get('extmetadata') or {}).items()}
    for z in range(4):
        b = S.get(i['thumburl'], timeout=60)
        if b.ok: break
        time.sleep(15)
    if not LIB.search(e.get('LicenseShortName', '')) and e.get('LicenseShortName') != 'Attribution': print('licenza', x); continue
    im = Image.open(io.BytesIO(b.content)).convert('RGB'); key = x['p']; h = hashlib.md5(key.encode()).hexdigest()[:16] + '.webp'; im.thumbnail((800, 800)); im.save('out/grande/' + h, quality=82); l = min(im.size); a, c = im.size
    im.crop(((a - l) // 2, (c - l) // 2, (a + l) // 2, (c + l) // 2)).resize((168, 168), Image.LANCZOS).save('out/img/' + h, quality=78)
    M[key] = [h, (e.get('Artist') or 'Wikimedia Commons')[:120], e['LicenseShortName'], i['descriptionurl'], '#%02x%02x%02x' % im.resize((1, 1)).getpixel((0, 0)), g['title'][5:], 'scelta', '', '']; print(key, e['LicenseShortName'], flush=True); time.sleep(.5)
json.dump(M, open('out/meta-s.json', 'w'), ensure_ascii=False)
