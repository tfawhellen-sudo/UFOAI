"""Assemble one text per PURSUE PDF from the three existing OCR sources.
Priority: server djvu text (if >200 chars) > session OCR R07/08 > imgonly OCR. Output corpus.jsonl."""
import json, os, re, sys, glob
S = sys.argv[1]; REPO = sys.argv[2]
meta = json.load(open(f'{S}/meta/pursue-uap-documents-2026.json'))
pdfs = [f for f in meta['files'] if f.get('source')=='original' and f['name'].lower().endswith('.pdf')]
def key(p): return re.sub(r'[^a-z0-9]','', os.path.splitext(os.path.basename(p))[0].lower().replace('_djvu',''))
src = {}
for p in glob.glob(f'{S}/corpus/srv/djvu/*.txt'):
    src.setdefault(key(p.split('__',1)[1]), []).append(('server_djvu', p))
for p in glob.glob(f'{REPO}/data/raw/pursue_ocr/txt/*.txt'):
    src.setdefault(key(p.split('__',1)[1]), []).append(('tess_r0708', p))
for p in glob.glob(f'{REPO}/evidence_vault/01_PURSUE_PRIMARY/imgonly_ocr/*.txt'):
    src.setdefault(key(p), []).append(('tess_imgonly', p))
out = open(f'{S}/corpus.jsonl','w'); miss=[]
for f in pdfs:
    k = key(f['name']); best=None
    for kind,p in sorted(src.get(k,[]), key=lambda x: -len(open(x[1],errors='ignore').read())):
        best=(kind,p); break
    txt = open(best[1],errors='ignore').read() if best else ''
    if not best: miss.append(f['name'])
    out.write(json.dumps({'name':f['name'],'release':f['name'].split('/')[0],'id':os.path.splitext(os.path.basename(f['name']))[0],
        'agency':os.path.basename(f['name']).split('-')[0].split('_')[0],'size':int(f['size']),'format':f['format'],
        'text_source':best[0] if best else None,'chars':len(txt),'text':txt})+'\n')
print('pdfs',len(pdfs),'missing text',len(miss)); print('\n'.join(miss[:40]))
