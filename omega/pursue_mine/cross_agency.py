"""Cross-agency release map + PURSUE novelty test.

1. Novelty: for every PURSUE document, what fraction of its word 5-gram shingles already appear in
   documents the agencies had released before PURSUE (third-party archive.org mirrors of the CIA
   reading room, FBI Vault, DIA, NSA, AARO, Navy, NASA, ODNI, Congress, and the pre-PURSUE part of
   the DoD mirror). Files in the mirrors that are themselves PURSUE files are excluded by name.
   Positive control: the 37 AAWSAP DIRDs (DIA released them in 2022). Negative control: the 2020s
   CENTCOM mission reports (first published by PURSUE).
2. Release map: every document (PURSUE + mirrors) gets an agency, a document year where one can be
   read, and a topic from one NMF fitted jointly on all of them. Output: agency x decade and
   agency x topic counts, and the PURSUE share of each cell.
usage: cross_agency.py <scratch dir>
"""
import json, re, os, sys, collections, hashlib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer, ENGLISH_STOP_WORDS
from sklearn.decomposition import NMF
from scipy.optimize import linear_sum_assignment

S = sys.argv[1]
PURSUE_ID = re.compile(r'(DOW|DOD|CIA|FBI|NASA|DOE|DOS|USG|EOP|LLE|ODNI|ICA)-UAP-|059UAP000|DOD_1116|DOD_1117|DOD_1118|DOD_1119|DOD_1121|video_2605')
tok = lambda t: re.findall(r'[a-z]+', t.lower())

pursue = [json.loads(l) for l in open(f'{S}/corpus.jsonl')]
feat = {d['id']: d for d in json.load(open(f'{S}/doc_features.json'))}
mirrors = [json.loads(l) for l in open(f'{S}/mirrors/index.jsonl')]
AG = {'curiositiescat-cia-v1': 'CIA', 'curiositiescat-fbi-v1': 'FBI', 'curiositiescat-dia-v1': 'DIA',
      'curiositiescat-nsa-v1': 'NSA', 'curiositiescat-aaro-v1': 'AARO', 'curiositiescat-navy-v1': 'Navy',
      'curiositiescat-nasa-v1': 'NASA', 'curiositiescat-odni-v1': 'ODNI', 'curiositiescat-congress-v1': 'Congress',
      'curiositiescat-dod-v1': 'DoD', 'dia-ufo-files-1960-1996': 'DIA'}
normn = lambda x: re.sub(r'[^a-z0-9]', '', x.lower())
pnames = {normn(d['id']): d['id'] for d in pursue}
prior = []; copies = []
for m in mirrors:
    nm = os.path.basename(m['original'])
    base = re.sub(r'^[0-9a-f]{16}_', '', nm).replace('_djvu.xml', '')
    if normn(base) in pnames:      # the mirror re-hosts a PURSUE file under its own name: calibration pair
        copies.append({'pursue_id': pnames[normn(base)], 'txt': m['txt']}); continue
    if PURSUE_ID.search(nm):
        continue
    t = open(m['txt'], errors='ignore').read()
    yr = None
    if m.get('date'):
        yr = int(m['date'][:4])
    else:
        ys = [int(y) for y in re.findall(r'(?<!\d)(19[4-9]\d|20[0-2]\d)(?!\d)', nm)]
        if not ys:
            ys = [int(y) for y in re.findall(r'(?<!\d)(19[4-9]\d|20[0-2]\d)(?!\d)', t[:4000])]
        yr = ys[0] if ys else None
    prior.append({'id': m['item'] + '/' + nm, 'agency': AG[m['item']], 'year': yr, 'text': t,
                  'title': m.get('title') or nm})

# ---- vocabulary for shingling: words seen in >=3 docs across everything (drops most OCR junk)
dfc = collections.Counter()
for d in pursue + prior:
    dfc.update(set(tok(d['text'])))
vocab = {w for w, c in dfc.items() if c >= 3 and len(w) >= 2}

def shingles(t, k=5):
    w = [x for x in tok(t) if x in vocab]
    return {hashlib.blake2b(' '.join(w[i:i + k]).encode(), digest_size=8).digest() for i in range(len(w) - k + 1)}

idx = collections.defaultdict(set)
psh = []
for j, d in enumerate(prior):
    s = shingles(d['text']); psh.append(s)
    for h in s:
        idx[h].add(j)
common = {h for h, v in idx.items() if len(v) > 20}  # boilerplate

ptext = {d['id']: d['text'] for d in pursue}
calib = []
for c in copies:
    a = shingles(ptext[c['pursue_id']]) - common; b = shingles(open(c['txt'], errors='ignore').read())
    if len(a) >= 100:
        calib.append({'id': c['pursue_id'], 'n': len(a), 'contained_same_pdf_reocr': round(len(a & b) / len(a), 4),
                      'ocr_q': feat[c['pursue_id']]['ocr_q']})
nov = []
for d in pursue:
    s = shingles(d['text']) - common
    if len(s) < 100:
        nov.append({'id': d['id'], 'n_shingles': len(s), 'contained': None}); continue
    hit = collections.Counter()
    tot = 0
    for h in s:
        if h in idx:
            tot += 1
            for j in idx[h]:
                hit[j] += 1
    best = hit.most_common(3)
    nov.append({'id': d['id'], 'n_shingles': len(s), 'contained': round(tot / len(s), 4),
                'best': [{'doc': prior[j]['id'], 'agency': prior[j]['agency'], 'year': prior[j]['year'],
                          'frac': round(c / len(s), 4)} for j, c in best]})

def grp(i):
    f = feat[i]
    if 'AAWSAP-DIRD' in i or 'AAWSA-DIRD' in i:
        return 'DIRDs (positive control)'
    if re.search(r'DOW-UAP-D\d+[-_ ,]*Mission-Report', i) or re.search(r'Mission-Report', i) and (f['year_in_name'] or 0) >= 2019:
        return '2020s mission reports (negative control)'
    return f['agency2']

g = collections.defaultdict(list)
for n in nov:
    if n['contained'] is not None:
        g[grp(n['id'])].append(n['contained'])
summary = {k: {'docs': len(v), 'median_contained': float(np.median(v)), 'n_over_0.5': int(sum(x > 0.5 for x in v)),
               'n_under_0.05': int(sum(x < 0.05 for x in v))} for k, v in sorted(g.items(), key=lambda x: -len(x[1]))}

# ---- joint topic model for the release map
STOP = set(ENGLISH_STOP_WORDS) | set('''page pages said would also one two may could see time line report reports date
subject mr dr none file files copy approved release declassified unclassified secret confidential classified
classification redacted information fbi cia dod dow uap ufo ufos nsa dia aaro'''.split())
alld = [{'id': d['id'], 'agency': 'PURSUE', 'sub': feat[d['id']]['agency2'], 'year': feat[d['id']]['year_in_name'],
         'text': d['text']} for d in pursue] + \
       [{'id': d['id'], 'agency': d['agency'], 'sub': d['agency'], 'year': d['year'], 'text': d['text']} for d in prior]
docs_txt = []
keep = []
for i, d in enumerate(alld):
    w = [x for x in tok(d['text']) if x in vocab and x not in STOP and len(x) >= 3]
    if len(w) >= 80:
        docs_txt.append(' '.join(w[:30000])); keep.append(i)
vec = TfidfVectorizer(min_df=4, max_df=0.4, sublinear_tf=True, max_features=25000)
X = vec.fit_transform(docs_txt); terms = np.array(vec.get_feature_names_out())

def tops(m):
    return [set(terms[np.argsort(-r)[:15]]) for r in m.components_]
stab = {}
for k in (12, 16, 20):
    T = [tops(NMF(k, init='random', random_state=s, max_iter=600).fit(X)) for s in (1, 2, 3)]
    sc = []
    for a in range(3):
        for b in range(a + 1, 3):
            M = np.array([[len(x & y) / len(x | y) for y in T[b]] for x in T[a]])
            r, c = linear_sum_assignment(-M); sc.append(M[r, c].mean())
    stab[k] = float(np.mean(sc))
K = max([k for k in stab if stab[k] >= 0.75] or [max(stab, key=stab.get)])
nm = NMF(K, init='nndsvd', random_state=0, max_iter=800); Wd = nm.fit_transform(X)
topics = [{'id': t, 'top_terms': terms[np.argsort(-nm.components_[t])[:12]].tolist()} for t in range(K)]
for r, i in enumerate(keep):
    alld[i]['topic'] = int(Wd[r].argmax()) if Wd[r].sum() > 0 else None

def dec(y):
    return f'{(y // 10) * 10}s' if y and 1940 <= y <= 2026 else 'undated'
by_dec = collections.defaultdict(collections.Counter); by_top = collections.defaultdict(collections.Counter)
for d in alld:
    by_dec[d['agency']][dec(d['year'])] += 1
    if d.get('topic') is not None:
        by_top[d['agency']][d['topic']] += 1
# NRO footprint: documents that mention the NRO at all, by collection
nro = collections.Counter()
for d in alld:
    if re.search(r'National Reconnaissance Office|\bNRO\b', d['text']):
        nro[d['agency']] += 1
json.dump({'calibration_same_pdf_two_ocr_runs': calib, 'novelty_summary': summary, 'novelty': nov, 'prior_docs': len(prior),
           'prior_by_agency': collections.Counter(d['agency'] for d in prior),
           'topic_stability': stab, 'K': K, 'topics': topics,
           'agency_by_decade': {k: dict(v) for k, v in by_dec.items()},
           'agency_by_topic': {k: dict(v) for k, v in by_top.items()},
           'nro_mentions_by_collection': dict(nro),
           'docs': [{k: d.get(k) for k in ('id', 'agency', 'sub', 'year', 'topic')} for d in alld]},
          open(f'{S}/cross_agency.json', 'w'), indent=1, default=int)
cv = sorted(x['contained_same_pdf_reocr'] for x in calib)
print('calibration: same PDF, two OCR runs: n', len(cv), 'min', cv[:3], 'median', cv[len(cv)//2] if cv else None)
print('prior docs', len(prior), collections.Counter(d['agency'] for d in prior))
for k, v in summary.items():
    print(f'{k:45s}', v)
print('K', K, stab)
for t in topics:
    print(t['id'], ' '.join(t['top_terms'][:9]))
print('NRO mentions', dict(nro))
