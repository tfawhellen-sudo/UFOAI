"""Entity knowledge graph over the PURSUE corpus. spaCy en_core_web_sm NER (PERSON, ORG, GPE, LOC,
FAC, NORP), then a document co-occurrence graph. An entity is kept only if it appears in >=2
documents from >=2 distinct document series (so one long file cannot manufacture a hub), and an
edge only if the pair shares >=2 documents. Communities: Louvain (seed 0). Output entity_graph.json."""
import json, re, sys, collections, itertools
import spacy, networkx as nx

S = sys.argv[1]
codenames = None
if len(sys.argv) > 2:
    _c = json.load(open(sys.argv[2]))['codenames']
    codenames = [{'name': k, 'tier': v.get('tier')} for k, v in _c.items()]
feat = {d['id']: d for d in json.load(open(f'{S}/doc_features.json'))}
docs = [json.loads(l) for l in open(f'{S}/corpus.jsonl')]
docs = [d for d in docs if feat[d['id']]['ocr_q'] >= 0.55 and feat[d['id']]['words'] >= 40]
nlp = spacy.load('en_core_web_sm', disable=['lemmatizer'])
KEEP = {'PERSON', 'ORG', 'GPE', 'LOC', 'FAC', 'NORP'}
JUNK = set('''the a an and of mr mrs dr gen col maj capt lt sgt usaf usn page subject date unclassified
secret confidential foia tel fbi director bureau'''.split())

def series(i):  # document series: FBI 62-HQ-83894 sections are one series, etc.
    m = re.match(r'(65_HS1-\d+|[A-Z]+-UAP|CIA-UAP|\d+_\d+|[A-Za-z]+)', i)
    return m.group(1) if m else i

def norm(t):
    t = re.sub(r'\s+', ' ', t).strip(" .,;:'\"-()[]")
    t = re.sub(r"^(the|The|THE)\s+", '', t)
    t = re.sub(r"'s$", '', t)
    return t

def ok(t):
    if len(t) < 3 or len(t) > 48 or len(t.split()) > 5:
        return False
    letters = sum(c.isalpha() for c in t)
    if letters / len(t) < 0.8 or t.lower() in JUNK:
        return False
    if re.search(r'(.)\1\1', t):  # OCR stutter
        return False
    if sum(c.isupper() for c in t) > 0.7 * letters and len(t) > 12:  # long all-caps runs are mostly banner/OCR noise
        return False
    return True

def pieces(text, n=90000):
    for j in range(0, len(text), n):
        yield text[j:j + n]

mentions = collections.defaultdict(collections.Counter)  # (label,name) -> doc -> count
texts, owners = [], []
for d in docs:
    for p in pieces(d['text']):
        texts.append(p); owners.append(d['id'])
for owner, doc in zip(owners, nlp.pipe(texts, batch_size=8, n_process=4)):
    for e in doc.ents:
        if e.label_ in KEEP:
            t = norm(e.text)
            if ok(t):
                lab = 'PLACE' if e.label_ in ('GPE', 'LOC', 'FAC') else e.label_
                mentions[(lab, t.title() if t.isupper() else t)][owner] += 1

ents = {}
for (lab, t), dc in mentions.items():
    ser = {series(x) for x in dc}
    if len(dc) >= 2 and len(ser) >= 2:
        ents[f'{lab}:{t}'] = {'label': lab, 'name': t, 'docs': sorted(dc), 'n_docs': len(dc),
                              'mentions': sum(dc.values()), 'series': sorted(ser)}
doc2e = collections.defaultdict(set)
for k, e in ents.items():
    for x in e['docs']:
        doc2e[x].add(k)
pair = collections.Counter()
for x, es in doc2e.items():
    if len(es) > 400:  # very long docs: only use their top-mentioned 400 entities for edges
        es = set(sorted(es, key=lambda k: -mentions[(ents[k]['label'], ents[k]['name'])][x])[:400])
    for a, b in itertools.combinations(sorted(es), 2):
        pair[(a, b)] += 1
G = nx.Graph()
for k, e in ents.items():
    G.add_node(k, **{kk: e[kk] for kk in ('label', 'name', 'n_docs', 'mentions')})
for (a, b), w in pair.items():
    if w >= 2:
        G.add_edge(a, b, weight=w)
G.remove_nodes_from([n for n in list(G) if G.degree(n) == 0])
comms = nx.community.louvain_communities(G, weight='weight', seed=0, resolution=1.0)
comms = sorted(comms, key=len, reverse=True)
pr = nx.pagerank(G, weight='weight')
btw = nx.betweenness_centrality(G, k=min(500, len(G)), weight=None, seed=0)
for ci, c in enumerate(comms):
    for n in c:
        G.nodes[n]['community'] = ci
out_c = []
for ci, c in enumerate(comms[:25]):
    top = sorted(c, key=lambda n: -pr[n])[:15]
    dc = collections.Counter(x for n in c for x in ents[n]['docs'])
    topic = collections.Counter(feat[x]['topic'] for x, _ in dc.most_common(30) if feat[x]['topic'] is not None)
    out_c.append({'id': ci, 'size': len(c), 'top_entities': [ents[n]['name'] + f" [{ents[n]['label']}]" for n in top],
                  'top_docs': [x for x, _ in dc.most_common(8)], 'dominant_topics': topic.most_common(3)})
# bridges: high betweenness, entities whose documents span >=3 topics
bridges = []
for n in sorted(G, key=lambda n: -btw[n])[:40]:
    tps = {feat[x]['topic'] for x in ents[n]['docs'] if feat[x]['topic'] is not None}
    bridges.append({'entity': ents[n]['name'], 'label': ents[n]['label'], 'betweenness': round(btw[n], 4),
                    'n_docs': ents[n]['n_docs'], 'topics_spanned': len(tps), 'series': ents[n]['series'][:8]})
# codename cross-reference (exact, case-insensitive whole word over raw text, not NER)
cx = []
if codenames:
    cl = codenames if isinstance(codenames, list) else codenames.get('codenames', codenames.get('entries', []))
    raw = {d['id']: d['text'] for d in docs}
    for c in cl:
        name = c.get('name') or c.get('codename') if isinstance(c, dict) else c
        if not name:
            continue
        rx = re.compile(r'(?<![A-Za-z])' + re.escape(name) + r'(?![A-Za-z])', re.I)
        hit = [i for i, t in raw.items() if rx.search(t)]
        if hit:
            cx.append({'codename': name, 'tier': c.get('tier') if isinstance(c, dict) else None, 'docs': hit[:20], 'n_docs': len(hit)})
json.dump({'n_docs_used': len(docs), 'n_entities_raw': len(mentions), 'n_entities_kept': len(ents),
           'n_nodes': G.number_of_nodes(), 'n_edges': G.number_of_edges(), 'n_communities': len(comms),
           'modularity': nx.community.modularity(G, comms, weight='weight'),
           'communities': out_c, 'bridges': bridges,
           'top_pagerank': [(ents[n]['name'], ents[n]['label'], round(pr[n], 5), ents[n]['n_docs']) for n in sorted(G, key=lambda n: -pr[n])[:60]],
           'codename_xref': cx}, open(f'{S}/entity_graph.json', 'w'), indent=1)
nx.write_graphml(G, f'{S}/entity_graph.graphml')
print(G.number_of_nodes(), 'nodes', G.number_of_edges(), 'edges', len(comms), 'communities')
