#!/usr/bin/env python3
"""Corpus summary for session 7: what the provenance graph actually reads, per series,
with the same dating and the same exclusions as omega/provenance_graph_v2.py (it calls
that script's load()), so the summary and the graph cannot disagree.

Usage:
  OMEGA_PERIODICALS=<860 txt dir> OMEGA_EXPANSION=<fetch OUTDIR> \
      python3 -I omega/periodicals_corpus_summary.py
Writes evidence_vault/07_PERIODICALS_PRIMARY/corpus_summary_s7.json
"""
import importlib.util
import json
import os
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("OMEGA_OUT_CORPUS") or os.path.join(
    ROOT, "evidence_vault/07_PERIODICALS_PRIMARY/corpus_summary_s7.json")


def main():
    spec = importlib.util.spec_from_file_location("pg2", os.path.join(ROOT, "omega/provenance_graph_v2.py"))
    pg2 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pg2)
    issues, n_a, skipped = pg2.load()
    ser = defaultdict(lambda: dict(issues=0, chars=0, month_known=0, dates=[]))
    tot = Counter()
    known = Counter()
    decade = Counter()
    for k, iv in issues.items():
        c = iv["corpus"]
        name = ("A:" + iv["src"]) if c == "A" else iv["src"]
        s = ser[name]
        s["issues"] += 1
        s["chars"] += len(iv["text"])
        s["month_known"] += bool(iv["month_known"])
        s["dates"].append(iv["date"][:2])
        tot[c] += len(iv["text"])
        known[c] += bool(iv["month_known"])
        if c == "B":
            decade[str(iv["date"][0] // 10 * 10)] += 1
    rows = []
    for name, s in ser.items():
        d = sorted(s.pop("dates"))
        rows.append(dict(series=name, first="%04d-%02d" % d[0], last="%04d-%02d" % d[-1], **s))
    rows.sort(key=lambda r: -r["issues"])
    out = dict(skipped=dict(skipped),
               issues=dict(A=n_a, B=len(issues) - n_a),
               chars=dict(tot), month_known=dict(known),
               series_count_B=sum(1 for r in rows if not r["series"].startswith("A:")),
               B_by_decade=dict(sorted(decade.items())), series=rows)
    json.dump(out, open(OUT, "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: v for k, v in out.items() if k != "series"}))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
