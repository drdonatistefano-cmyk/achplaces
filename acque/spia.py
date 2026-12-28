import requests, re
H = {'User-Agent': 'AchsPlacesGuide/1.0 (https://achplaces.com; info@achplaces.com)'}
for u in ('https://www.lombardiabeniculturali.it/robots.txt', 'https://www.lombardiabeniculturali.it/architetture/', 'https://www.lombardiabeniculturali.it/architetture/schede/', 'https://www.lombardiabeniculturali.it/architetture/province/', 'https://www.lombardiabeniculturali.it/architetture/schede/BG020-00001/'):
    try:
        r = requests.get(u, headers=H, timeout=60); print('==', u, r.status_code, r.url, len(r.text)); print(r.text[:1200] if 'robots' in u else sorted({a for a in re.findall(r'href=["\']([^"\'#]+)', r.text)})[:70]); print(re.sub(r'<[^>]+>|\s+', ' ', r.text)[:500])
    except Exception as e: print('==', u, repr(e)[:300])
