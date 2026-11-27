"""PURSUE document mining: OCR quality, portion markings / withholding codes, topic model,
outliers. Reads corpus.jsonl (build_corpus.py). Writes doc_features.json, topics.json.
Never attempts to recover withheld text; it only counts the markings that are printed."""
import json, re, sys, collections, math
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer, ENGLISH_STOP_WORDS
from sklearn.decomposition import NMF, TruncatedSVD
from sklearn.neighbors import LocalOutlierFactor
from scipy.optimize import linear_sum_assignment

S = sys.argv[1]
docs = [json.loads(l) for l in open(f'{S}/corpus.jsonl')]

# ---- agency / collection from filename (NARA record-group prefixes mapped by RG number)
RG = {'18': 'USAAF (NARA RG18)', '38': 'Navy CNO (NARA RG38)', '59': 'State (NARA RG59)',
      '059UAP': 'State (NARA RG59)', '65': 'FBI (NARA RG65)', '255': 'NASA (NARA RG255)',
      '331': 'WWII Allied HQ (NARA RG331)', '341': 'USAF HQ (NARA RG341)', '342': 'USAF commands (NARA RG342)'}
def agency(d):
    b = d['id']
    for k, v in RG.items():
        if b.startswith(k + '_') or b.startswith(k + 'UAP') or (k == '059UAP' and b.startswith('059UAP')):
            return v
    a = re.split(r'[-_ ]', b)[0].upper()
    return {'DOW': 'DoW', 'SERIAL': 'FBI (Serial, R01)', 'USPER': 'DoW (USPER statement)',
            'WESTERN': 'DoW (slides)', '2024': 'FBI (sketch)'}.get(a, a)
for d in docs:
    d['agency2'] = agency(d)
    m = re.search(r'(19[4-9]\d|20[0-2]\d)', d['id'])
    d['year_in_name'] = int(m.group(1)) if m else None

# ---- OCR quality: fraction of alphabetic tokens that are in a vocabulary built from the
# corpus's own clean-looking words (len>=3, appear in >=5 docs) + stopwords
tok = lambda t: re.findall(r"[A-Za-z]+", t)
dfc = collections.Counter()
for d in docs:
    dfc.update(set(w.lower() for w in tok(d['text']) if len(w) >= 3))
vocab = {w for w, c in dfc.items() if c >= 5} | set(ENGLISH_STOP_WORDS)
for d in docs:
    ws = [w.lower() for w in tok(d['text'])]
    d['words'] = len(ws)
    d['ocr_q'] = round(sum(w in vocab for w in ws) / len(ws), 3) if ws else 0.0

# ---- markings. Case-sensitive on purpose (banner text is upper case).
PAT = {
    'TS': r'\bTOP\s+SECRET\b',
    'S': r'(?<!TOP )(?<!TOP\s)\bSECRET\b',
    'C': r'\bCONFIDENTIAL\b',
    'RESTRICTED': r'\bRESTRICTED\b',
    'SEC_INFO': r'\bSECURITY\s+INFORMATION\b',
    'U': r'\bUNCLASSIFIED\b',
    'CUI_FOUO': r'\b(?:CUI|FOUO|FOR OFFICIAL USE ONLY)\b',
    'NOFORN': r'\bNOFORN\b',
    'REL_FVEY': r'\bREL TO\b|\bFVEY\b',
    'ORCON_SAP': r'\bORCON\b|\bSPECIAL ACCESS\b|\bSAP\b|\bSAR\b|\bWNINTEL\b|\bLIMDIS\b|\bEXDIS\b|\bNODIS\b',
    'portion': r'(?m)^\s*\((?:U|C|S|TS)(?://[A-Z0-9 ,/-]+)?\)',
    'foia_b': r'\(b\)\s*\(\s*[1-9]\s*\)',
    'eo_1_4': r'(?<![\d.])1\.4\s*\(?[a-h]\)?(?![\d])',
    'eo_3_5': r'(?<![\d.])3\.[35]\s*\(?[a-c]\)?',
    'declass_stamp': r'(?i)declassif|approved for release',
}
CRE = {k: re.compile(v) for k, v in PAT.items()}
for d in docs:
    t = d['text']
    d['marks'] = {k: len(c.findall(t)) for k, c in CRE.items()}
    b = collections.Counter(re.findall(r'\(b\)\s*\(\s*([1-9])\s*\)', t))
    d['foia_by_exemption'] = dict(b)
    lvl = 'TS' if d['marks']['TS'] else 'S' if d['marks']['S'] else 'C' if d['marks']['C'] else \
        'RESTRICTED' if d['marks']['RESTRICTED'] else 'U' if d['marks']['U'] else 'none-printed'
    d['highest_marking'] = lvl
    kw = max(d['words'], 1) / 1000
    d['withhold_per_kw'] = round((d['marks']['foia_b'] + d['marks']['eo_1_4'] + d['marks']['eo_3_5']) / kw, 2)
    d['class_per_kw'] = round((d['marks']['TS'] + d['marks']['S'] + d['marks']['C'] + d['marks']['portion']) / kw, 2)

# ---- topic model on chunks (~1200 words) from docs with usable OCR
STOP = set(ENGLISH_STOP_WORDS) | set('''page pages said would also one two may could see time line report reports
date subject mr dr none file files copy approved release declassified unclassified secret confidential
classified classification redacted information fbi cia dod dow uap ufo ufos'''.split())
chunks, owner = [], []
for i, d in enumerate(docs):
    if d['ocr_q'] < 0.55 or d['words'] < 80:
        continue
    ws = [w.lower() for w in tok(d['text']) if len(w) >= 3 and w.lower() in vocab and w.lower() not in STOP]
    for j in range(0, len(ws), 1200):
        c = ws[j:j + 1200]
        if len(c) >= 60:
            chunks.append(' '.join(c)); owner.append(i)
owner = np.array(owner)
vec = TfidfVectorizer(min_df=3, max_df=0.5, sublinear_tf=True, max_features=20000)
X = vec.fit_transform(chunks)
terms = np.array(vec.get_feature_names_out())

def fit(k, seed, init='random'):
    m = NMF(n_components=k, init=init, random_state=seed, max_iter=800)
    W = m.fit_transform(X); return m, W

def stability(k, seeds=(1, 2, 3)):
    tops = []
    for s in seeds:
        m, _ = fit(k, s)
        tops.append([set(terms[np.argsort(-r)[:15]]) for r in m.components_])
    sc = []
    for a in range(len(tops)):
        for b in range(a + 1, len(tops)):
            M = np.array([[len(x & y) / len(x | y) for y in tops[b]] for x in tops[a]])
            r, c = linear_sum_assignment(-M); sc.append(M[r, c].mean())
    return float(np.mean(sc))

ks = {k: stability(k, seeds=(1, 2, 3, 4)) for k in (6, 8, 10, 12, 14, 16, 20, 24)}
best_k = max([k for k in ks if k >= 8 and ks[k] >= 0.85] or [max(ks, key=ks.get)])  # finest k that is seed-stable (mean matched Jaccard >= 0.85)
model, W = fit(best_k, 0, init='nndsvd')
topics = [{'id': t, 'top_terms': terms[np.argsort(-model.components_[t])[:14]].tolist()} for t in range(best_k)]
# doc-topic = word-weighted mean of chunk rows, normalised
D = np.zeros((len(docs), best_k))
for r, i in enumerate(owner):
    D[i] += W[r]
for d, row in zip(docs, D):
    s = row.sum()
    d['topic_dist'] = (row / s).round(3).tolist() if s > 0 else None
    d['topic'] = int(row.argmax()) if s > 0 else None

# ---- outliers: doc vectors in TF-IDF->SVD space; LOF + cosine distance to own topic centroid
used = [i for i, d in enumerate(docs) if d['topic'] is not None]
Xd = np.zeros((len(used), X.shape[1]))
import scipy.sparse as sp
rows = {i: [] for i in used}
for r, i in enumerate(owner):
    rows[i].append(r)
Xd = sp.vstack([X[rows[i]].mean(axis=0) for i in used]).toarray() if False else \
    np.vstack([np.asarray(X[rows[i]].mean(axis=0)).ravel() for i in used])
Z = TruncatedSVD(60, random_state=0).fit_transform(Xd)
Z /= np.linalg.norm(Z, axis=1, keepdims=True) + 1e-12
lof = LocalOutlierFactor(n_neighbors=12, metric='cosine').fit(Z)
score = -lof.negative_outlier_factor_
sim = Z @ Z.T; np.fill_diagonal(sim, -1)
for j, i in enumerate(used):
    docs[i]['lof'] = round(float(score[j]), 3)
    nn = int(sim[j].argmax())
    docs[i]['nn'] = docs[used[nn]]['id']; docs[i]['nn_sim'] = round(float(sim[j, nn]), 3)
    docs[i]['topic_entropy'] = round(float(-sum(p * math.log(p) for p in docs[i]['topic_dist'] if p > 0)), 3)

# ---- aggregates
def agg(key):
    g = collections.defaultdict(list)
    for d in docs:
        if d.get(key) is not None:
            g[d[key]].append(d)
    out = {}
    for k, L in g.items():
        kw = sum(x['words'] for x in L) / 1000 or 1
        out[str(k)] = {'docs': len(L), 'kwords': round(kw, 1),
                       **{m: sum(x['marks'][m] for x in L) for m in PAT},
                       'withhold_per_kw': round(sum(x['marks']['foia_b'] + x['marks']['eo_1_4'] + x['marks']['eo_3_5'] for x in L) / kw, 2),
                       'class_per_kw': round(sum(x['marks']['TS'] + x['marks']['S'] + x['marks']['C'] + x['marks']['portion'] for x in L) / kw, 2),
                       'highest': dict(collections.Counter(x['highest_marking'] for x in L))}
    return out

json.dump({'k_stability': ks, 'best_k': best_k, 'n_chunks': len(chunks), 'topics': topics,
           'density_by_topic': agg('topic'), 'density_by_agency': agg('agency2'),
           'density_by_release': agg('release')}, open(f'{S}/topics.json', 'w'), indent=1)
for d in docs:
    d.pop('text')
json.dump(docs, open(f'{S}/doc_features.json', 'w'), indent=0)
print('k stability', ks, 'best', best_k, 'chunks', len(chunks))
for t in topics:
    print(t['id'], ' '.join(t['top_terms'][:10]))
