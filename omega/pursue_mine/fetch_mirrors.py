"""Fetch archive.org OCR text (DjVuTXT derivatives) for third-party agency UFO mirrors, plus
CIA reading-room item metadata (dates, titles). Text only: no PDFs. Writes mirrors/<item>/*.txt
and mirrors/index.jsonl."""
import json, os, sys, urllib.parse, urllib.request, concurrent.futures as cf, time
OUT = sys.argv[1]; META = sys.argv[2]
ITEMS = ['curiositiescat-cia-v1', 'curiositiescat-fbi-v1', 'curiositiescat-dia-v1', 'curiositiescat-nsa-v1',
         'curiositiescat-aaro-v1', 'curiositiescat-navy-v1', 'curiositiescat-nasa-v1', 'curiositiescat-odni-v1',
         'curiositiescat-congress-v1', 'curiositiescat-dod-v1', 'dia-ufo-files-1960-1996']
def get(url, tries=4):
    for t in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return r.read()
        except Exception as e:
            err = e; time.sleep(3 * (t + 1))
    raise err
jobs = []
for it in ITEMS:
    d = json.load(open(f'{META}/m_{it}.json'))
    os.makedirs(f'{OUT}/{it}', exist_ok=True)
    for f in d['files']:
        if f.get('format') == 'DjVuTXT':
            jobs.append((it, f['name'], f.get('original')))
def one(j):
    it, name, orig = j
    p = f'{OUT}/{it}/' + name.replace('/', '__')
    if not os.path.exists(p):
        b = get(f'https://archive.org/cors/{it}/' + urllib.parse.quote(name))
        open(p, 'wb').write(b)
    return {'item': it, 'txt': p, 'original': orig, 'bytes': os.path.getsize(p)}
idx = []
with cf.ThreadPoolExecutor(8) as ex:
    for r in ex.map(lambda j: (lambda: one(j))() if True else None, jobs):
        idx.append(r)
# CIA reading-room metadata for the CIA mirror's doc ids
def rr_id(orig):
    b = os.path.splitext(os.path.basename(orig))[0].split('_', 1)[1].removesuffix('_djvu')
    return 'cia-readingroom-document-' + (b[4:] if b.startswith('DOC_') else b.lower())
cia = [r for r in idx if r['item'] == 'curiositiescat-cia-v1']
ids = [rr_id(r['original']) for r in cia]
meta = {}
for k in range(0, len(ids), 25):
    q = 'identifier:(' + ' OR '.join('"%s"' % i for i in ids[k:k + 25]) + ')'
    u = 'https://archive.org/advancedsearch.php?' + urllib.parse.urlencode(
        [('q', q), ('fl[]', 'identifier'), ('fl[]', 'title'), ('fl[]', 'date'), ('rows', '200'), ('output', 'json')])
    try:
        for x in json.loads(get(u, tries=2))['response']['docs']:
            meta[x['identifier']] = x
    except Exception as e:
        print('metadata batch failed', k, e)
for r, i in zip(cia, ids):
    m = meta.get(i, {}); r['rr_id'] = i; r['title'] = m.get('title'); r['date'] = m.get('date')
with open(f'{OUT}/index.jsonl', 'w') as f:
    for r in idx:
        f.write(json.dumps(r) + '\n')
print(len(idx), 'texts;', sum(1 for r in cia if r.get('date')), 'of', len(cia), 'CIA docs dated')
