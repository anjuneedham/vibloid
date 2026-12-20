"""Source public-domain (Met Open Access, CC0) images for the Sumer video. Writes stock/met/*.jpg and stock/manifest.json.
Every item records source_url, rights_status, attribution (project hard rule 3). Images stay out of git (see .gitignore)."""
import json, os, time, urllib.request, urllib.parse, urllib.error
UA = {'User-Agent': 'vibloid-research-bot/1.0'}
API = 'https://collectionapi.metmuseum.org/public/collection/v1.1'
def get(u):
    err = None
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40) as r: return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404: raise
            err = e; time.sleep(2 * (i + 1))
        except Exception as e: err = e; time.sleep(2 * (i + 1))
    raise err
QUERIES = {
    'schoolboy': ['school tablet', 'lexical list tablet', 'cuneiform tablet Old Babylonian'],
    'proverbs':  ['proverbs tablet', 'literary tablet Sumerian'],
    'shuruppak': ['Shuruppak', 'Fara Early Dynastic'],
    'lagash':    ['Lagash', 'Girsu', 'Enmetena', 'Gudea', 'Umma'],
    'puabi':     ['Ur royal cemetery headdress', 'Ur gold', 'Ur lapis carnelian necklace', 'Ur cylinder seal'],
    'ur':        ['Ur Ur III', 'Ur-Namma', 'Ningal', 'Ur ziggurat'],
    'kinglist':  ['Isin Larsa tablet', 'king list'],
    'seal':      ['cylinder seal Early Dynastic', 'cylinder seal Akkadian'],
}
os.makedirs('stock/met', exist_ok=True)
man_p = 'stock/manifest.json'
man = json.load(open(man_p)) if os.path.exists(man_p) else []
have = {m['id'] for m in man}
for sec, qs in QUERIES.items():
    n_sec = 0
    for q in qs:
        try: ids = json.loads(get(f'{API}/search?' + urllib.parse.urlencode({'q': q, 'hasImages': 'true', 'limit': 15}))).get('objectIDs') or []
        except Exception as e: print('search failed', q, e); continue
        for oid in ids:
            if n_sec >= 6: break
            mid = f'met-{oid}'
            if mid in have: continue
            try: o = json.loads(get(f'https://collectionapi.metmuseum.org/public/collection/v1/objects/{oid}'))
            except Exception: continue
            if not o.get('isPublicDomain') or not o.get('primaryImage') or o.get('department') not in ('Ancient West Asian Art', 'Ancient Near Eastern Art'): continue
            fn = f'stock/met/{oid}.jpg'
            try: open(fn, 'wb').write(get(o['primaryImage']))
            except Exception: continue
            man.append(dict(id=mid, section=sec, file=fn, title=o.get('title'), date=o.get('objectDate'), culture=o.get('culture'),
                            find=', '.join(x for x in [o.get('excavation'), o.get('city'), o.get('region')] if x),
                            source_url=o.get('objectURL'), rights_status='licensed',
                            license='Public domain (CC0), The Met Open Access',
                            attribution=(o.get('creditLine') or '') + ' · The Metropolitan Museum of Art'))
            have.add(mid); n_sec += 1
            print(sec, oid, o.get('title'), '|', o.get('objectDate'), flush=True)
            json.dump(man, open(man_p, 'w'), indent=1)
        time.sleep(0.5)
print(len(man), 'items')
