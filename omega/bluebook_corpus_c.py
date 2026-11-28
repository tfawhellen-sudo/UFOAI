#!/usr/bin/env python3
"""Corpus C pilot: does an event have a Project Blue Book case file? (session 7)

The bulletins are one primary layer under the catalogues. The Air Force's case
files are another, and for 1947-1969 they are the layer most catalogue rows
ultimately cite ("ATIC", "BB #", Berliner's Unknowns). archive.org mirrors the
files as one item per case, identifier YYYY-MM-<NARA id>-<Place>, collection
project-blue-book. This asks, for every testable event dated 1947-1969, whether
an item exists whose place matches one of the event's place tokens, filed in the
event's month or the month either side (cases are filed under the first
sighting: the 5 Sep 1966 Harlingen event is filed under 1966-08).

Matching is metadata only: lower-cased letters of a place token (4+ letters)
found inside the item's place string. The tokens are the event's provenance
tokens plus the town part of its first location string in
evidence_vault/03_RETAINED_SAMPLES/priority_434.csv; that table's lat/lon also
marks which events are in the United States (Blue Book's home ground; it took
foreign reports too, but few). It is not read by eye. A place with many files
(Dayton, San Antonio) will match by chance, so the same match is repeated with
the month window shifted by -36, -24, +24 and +36 months ("same place, wrong
year"), and the mean of those four is that event's chance rate.

Usage:
  OMEGA_BB_CACHE=<dir> python3 -I omega/bluebook_corpus_c.py <graph_v2.json> <edge_verdicts.json>
Writes evidence_vault/07_PERIODICALS_PRIMARY/bluebook_corpus_c.json
"""
import ast
import csv
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("OMEGA_OUT_BBC") or os.path.join(
    ROOT, "evidence_vault/07_PERIODICALS_PRIMARY/bluebook_corpus_c.json")
CACHE = os.environ.get("OMEGA_BB_CACHE", "")
UA = {"User-Agent": "omega-research/1.0 (periodical provenance study)"}
ADV = "https://archive.org/advancedsearch.php"
Y0, Y1 = 1947, 1969
SHIFTS = (-36, -24, 24, 36)
COUNTS_AS_ROOT = {"GENUINE", "GENUINE_DAY"}


def get(url, tries=5):
    err = None
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                return r.read()
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            err = e
            time.sleep(4 * (k + 1))
    raise err


_MONTH = {}


def items_of(ym):
    """identifiers of the Blue Book items filed under YYYY-MM"""
    if ym in _MONTH:
        return _MONTH[ym]
    cp = os.path.join(CACHE, f"bb_{ym}.json") if CACHE else None
    if cp and os.path.exists(cp):
        _MONTH[ym] = json.load(open(cp))
        return _MONTH[ym]
    q = f"collection:(project-blue-book) AND identifier:{ym}-*"
    url = ADV + "?" + urllib.parse.urlencode({"q": q, "fl[]": "identifier", "rows": 2000, "output": "json"})
    d = json.loads(get(url))
    ids = sorted(x["identifier"] for x in d["response"]["docs"] if x["identifier"].startswith(ym + "-"))
    _MONTH[ym] = ids
    if cp:
        os.makedirs(CACHE, exist_ok=True)
        json.dump(ids, open(cp, "w"))
    return ids


def place_key(ident):
    """'1966-08-8726960-Harlinger-Texas' -> 'harlingertexas'"""
    parts = ident.split("-")
    rest = [p for p in parts[2:] if not p.isdigit()]
    return re.sub(r"[^a-z]", "", "".join(rest).lower())


def tok_keys(tokens):
    return [k for k in (re.sub(r"[^a-z]", "", t.lower()) for t in tokens) if len(k) >= 4]


def add_months(y, m, k):
    n = y * 12 + (m - 1) + k
    return n // 12, n % 12 + 1


def window(y, m, shift=0):
    out = []
    for k in (-1, 0, 1):
        yy, mm = add_months(y, m, k + shift)
        if Y0 <= yy <= Y1:
            out.append(f"{yy:04d}-{mm:02d}")
    return out


STATE_KEYS = None


def matches(keys, months, state=None):
    """items whose place contains a key; when the event's US state is known, an item naming a
    different state is not a match (Ashland, Nebraska is not Ashland, Kentucky)"""
    global STATE_KEYS
    if STATE_KEYS is None:
        STATE_KEYS = sorted({v.replace(" ", "") for v in STATES.values()}, key=len, reverse=True)
    hits = []
    for ym in months:
        for ident in items_of(ym):
            pk = place_key(ident)
            if not any(k in pk for k in keys):
                continue
            if state and state not in pk and any(sk in pk for sk in STATE_KEYS):
                continue
            hits.append(ident)
    return hits


STATES = {"AL": "alabama", "AK": "alaska", "AZ": "arizona", "AR": "arkansas", "CA": "california",
          "CO": "colorado", "CT": "connecticut", "DE": "delaware", "FL": "florida", "GA": "georgia",
          "HI": "hawaii", "ID": "idaho", "IL": "illinois", "IN": "indiana", "IA": "iowa", "KS": "kansas",
          "KY": "kentucky", "LA": "louisiana", "ME": "maine", "MD": "maryland", "MA": "massachusetts",
          "MI": "michigan", "MN": "minnesota", "MS": "mississippi", "MO": "missouri", "MT": "montana",
          "NE": "nebraska", "NV": "nevada", "NH": "new hampshire", "NJ": "new jersey", "NM": "new mexico",
          "NY": "new york", "NC": "north carolina", "ND": "north dakota", "OH": "ohio", "OK": "oklahoma",
          "OR": "oregon", "PA": "pennsylvania", "RI": "rhode island", "SC": "south carolina",
          "SD": "south dakota", "TN": "tennessee", "TX": "texas", "UT": "utah", "VT": "vermont",
          "VA": "virginia", "WA": "washington", "WV": "west virginia", "WI": "wisconsin", "WY": "wyoming"}
STATE_RE = re.compile(r"\b(" + "|".join(sorted(STATES.values(), key=len, reverse=True)) + r")\b", re.I)
CANADA_RE = re.compile(r"\b(canada|ontario|quebec|manitoba|alberta|saskatchewan|british columbia|"
                       r"nova scotia|new brunswick|newfoundland)\b|,\s*(NB|ON|QC|BC|MB|AB|SK|NS)\s*$", re.I)
NOT_PLACE = re.compile(r"^(usa|us|united states|near|north|south|east|west|northeast|northwest|southeast|"
                       r"southwest|between|france|italy|spain|brazil|brasil|argentina|england|uk|canada|"
                       r"mexico|australia|germany|chile|venezuela|portugal|sweden|denmark|norway|finland|"
                       r"japan|china|south africa|ontario|quebec|manitoba|alberta|saskatchewan|british columbia|nova scotia|"
                       r"new brunswick|newfoundland|india|urug|uruguay|brz|peru|colombia|cuba|puerto rico)$", re.I)


def event_state(loc):
    m = STATE_RE.search(loc)
    if m:
        return m.group(1).lower().replace(" ", "")
    for code in re.findall(r",\s*([A-Z]{2})\b", loc):
        if code in STATES:
            return STATES[code].replace(" ", "")
    return None


def clean_parts(s):
    """'SOUTH / STOCKTON, GA' -> ['STOCKTON']; 'SELAH AND YAKIMA, WA' -> ['SELAH', 'YAKIMA']"""
    out = []
    for part in re.split(r"[,/]|\band\b|\bbetween\b", re.sub(r"\(.*?\)", "", s), flags=re.I):
        part = re.sub(r"^\s*(near|nr\.?)\s+", "", part.strip(), flags=re.I).strip(" .")
        if (not part or re.search(r"\d", part) or NOT_PLACE.match(part) or STATE_RE.fullmatch(part)
                or part.upper() in STATES):
            continue
        out.append(part)
    return out


def place_table():
    """event_id -> (is_us, extra place tokens, first location string, state) from the 434-event table"""
    p = os.path.join(ROOT, "evidence_vault/03_RETAINED_SAMPLES/priority_434.csv")
    out = {}
    for r in csv.DictReader(open(p, encoding="utf-8")):
        try:
            locs = ast.literal_eval(r["location"]) if r["location"].startswith("[") else [r["location"]]
        except (ValueError, SyntaxError):
            locs = [r["location"]]
        first = (locs[0] if locs else "") or ""
        try:
            la, lo = float(r["lat"]), float(r["lon"])
            box = ((24 <= la <= 50 and -125 <= lo <= -66) or (51 <= la <= 72 and -170 <= lo <= -129)
                   or (18 <= la <= 23 and -161 <= lo <= -154))
        except ValueError:
            box = False
        st = event_state(first)
        us = (not CANADA_RE.search(first)) and (box or bool(st) or
                                                 (r.get("country") or "").upper() in ("USA", "US"))
        out[r["event_id"]] = (us, clean_parts(first), first, st)
    return out


# by-eye reading of every machine match (record card date and place against the event)
BY_EYE = {
    "OMEGA-000074": ("GENUINE", "Socorro, New Mexico, April 1964 (Zamora); item titles match, OCR of the first item is blank"),
    "OMEGA-000230": ("GENUINE", "Eagle River, Wisconsin, April 1961; item titles match, OCR of the first item is blank"),
    "OMEGA-000075": ("GENUINE", "record card: 19 August 65, Cherry Creek, New York"),
    "OMEGA-002435": ("WRONG_CASE", "item is 12 November 1957, south of Knoxville; the Dante event is 6 November"),
    "OMEGA-000881": ("GENUINE", "'Sighting (Oradell, N.J., 15 Sep 62)'; Blue Book evaluated it as birds"),
    "OMEGA-000720": ("GENUINE", "record card: 9 Feb 68, Groveton, Missouri, UNIDENTIFIED (cows bawling, 100-ft craft)"),
    "OMEGA-003919": ("GENUINE", "record card: 18 May 64, Woodburn/Hubbard, Oregon, square-shaped object"),
    "OMEGA-001805": ("GENUINE", "file covers the 20 May and 20 June 1953 Brush Creek sightings"),
    "OMEGA-005454": ("GENUINE", "Blue Book letter to a Charlottesville observer about the 14 December sighting by three people at the University of Virginia (OCR poor); the item also bundles a 15 Dec 1952 radar track over Honshu"),
    "OMEGA-018700": ("DATE_CONFLICT", "file 11073 is the 30 October 1966 Southampton photographs; the event is 23 Oct"),
    "OMEGA-017623": ("GENUINE", "Trindade Island photographs; Blue Book conclusion 'Other: Hoax'"),
    "OMEGA-018489": ("WRONG_CASE", "item is the 3 September 1965 Exeter case; this event is 21 October 1965"),
}


def verified(o, verd):
    """True if the event has a by-eye verified bulletin root (same rule as periodicals_s7_report.py)"""
    x = verd.get(o["event_id"], {})
    if o["A|strict"]["cls"] == "ROOTED":
        return x.get("cell") == "A|strict" and x.get("verdict") in COUNTS_AS_ROOT
    if o["A+B|recall"]["cls"] == "ROOTED":
        return (x.get("cell") == "A+B|recall" and x.get("verdict") in COUNTS_AS_ROOT
                and "LATE not ROOTED" not in x.get("note", ""))
    return False


def main():
    g = json.load(open(sys.argv[1]))
    verd = json.load(open(sys.argv[2]))
    places = place_table()
    rows = []
    for o in g["nodes"]:
        if o["A|strict"]["cls"] not in ("ROOTED", "ABSENT", "LATE_ONLY"):
            continue
        y, m = int(o["date"][:4]), int(o["date"][5:7])
        if not (Y0 <= y <= Y1):
            continue
        us, extra, first_loc, state = places.get(o["event_id"], (False, [], "", None))
        toks = [p for t in o["tokens"] for p in clean_parts(t)] + extra
        keys = sorted(set(tok_keys(toks)))
        if not keys:
            continue
        hit = matches(keys, window(y, m), state)
        null = []
        for s in SHIFTS:
            w = window(y, m, s)
            if len(w) == 3:
                null.append(1 if matches(keys, w, state) else 0)
        rows.append(dict(event_id=o["event_id"], date=o["date"], named_case=o["named_case"],
                         tokens=o["tokens"], location=first_loc, us=us, state=state, match_keys=keys,
                         n_catalogs=o["n_catalogs"],
                         a_strict=o["A|strict"]["cls"], ab_recall=o["A+B|recall"]["cls"],
                         bulletin_root_verified=verified(o, verd),
                         bluebook_items=hit, by_eye=BY_EYE.get(o["event_id"], (None, ""))[0] if hit else None,
                         by_eye_note=BY_EYE.get(o["event_id"], (None, ""))[1] if hit else "",
                         null_shifts=len(null),
                         null_rate=(sum(null) / len(null)) if null else None))
        print(o["date"], o["tokens"][:2], len(hit), rows[-1]["null_rate"], flush=True)
    def summarise(rs):
        n = len(rs)
        obs = sum(bool(r["bluebook_items"]) for r in rs)
        nr = [r for r in rs if r["null_rate"] is not None]
        exp = sum(r["null_rate"] for r in nr) * (n / len(nr)) if nr else None
        tab = {}
        for r in rs:
            k = " / ".join(("bulletin root" if r["bulletin_root_verified"] else "no bulletin root",
                            "Blue Book file" if r["bluebook_items"] else "no Blue Book file"))
            tab[k] = tab.get(k, 0) + 1
        ok = [r for r in rs if r["by_eye"] in ("GENUINE", "GENUINE_DAY")]
        unread = [r["event_id"] for r in rs if r["bluebook_items"] and r["by_eye"] is None]
        return dict(events=n, with_bluebook_match=obs, verified_by_eye=len(ok),
                    verified_without_bulletin_root=[r["event_id"] for r in ok if not r["bulletin_root_verified"]],
                    unread_matches=unread,
                    chance_matches_expected=round(exp, 1) if exp is not None else None,
                    events_with_null=len(nr), crosstab=tab)

    summ = dict(all_1947_1969=summarise(rows), us_1947_1969=summarise([r for r in rows if r["us"]]),
                months_queried=len(_MONTH), items_seen=sum(len(v) for v in _MONTH.values()))
    print(json.dumps(summ, indent=1))
    json.dump(dict(method=__doc__.split("Usage:")[0].strip(), summary=summ, rows=rows),
              open(OUT, "w"), indent=1, ensure_ascii=False)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
