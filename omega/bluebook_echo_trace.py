#!/usr/bin/env python3
"""Trace session 3's four echo-chamber targets past the bulletins, into the
Project Blue Book case files mirrored on archive.org (session 7).

Session 3 called these four events "six catalogues citing each other, with
nothing underneath", and called the Texas one "untestable by construction".
The bulletins (corpus A + B) still give them no contemporaneous root, so the
next layer down is the Air Force's own files. archive.org holds the Blue Book
case files as one item per case (collection project-blue-book, identifiers
YYYY-MM-<NARA id>-<Place>), with OCR. Two routes find a case:

  1. metadata: identifier prefix YYYY-MM plus the place in the title;
  2. full text: archive.org's full-text backend (`service_backend=fts` on
     /services/search/beta/page_production/), filtered to project-blue-book.
     This is how the Texas case was found: it is filed under August 1966 and
     under Harlingen, so route 1 cannot see it.

For every quote this records the scanned page it sits on (djvu.xml pages,
4-word shingle match, same method as periodical_pages.py) and a BookReader
link to that page image. The transcriptions fix obvious OCR errors only;
the OCR text the page match used is kept beside each one.

Usage:
  OMEGA_PAGE_CACHE=<dir> python3 -I omega/bluebook_echo_trace.py
Writes evidence_vault/07_PERIODICALS_PRIMARY/echo_targets_bluebook.json
"""
import importlib.util
import json
import os
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("OMEGA_OUT_BLUEBOOK") or os.path.join(
    ROOT, "evidence_vault/07_PERIODICALS_PRIMARY/echo_targets_bluebook.json")


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


pp = _load("periodical_pages", "omega/periodical_pages.py")
FTS = "https://archive.org/services/search/beta/page_production/"
ADV = "https://archive.org/advancedsearch.php"
BB_FILTER = json.dumps({"collection": {"project-blue-book": "inc"}})

# (label, OCR words as they stand in the item's djvu text, clean transcription)
TRACES = {
    "dallas_1965": dict(
        event="Dallas, Texas, 1965-08-04",
        catalogues=[
            "ValleeMagonia Magonia_672: 01:30, man in a car sees a red and blue light he takes for a "
            "police car, then a huge orange object flying at ground level passes him. Source: (ATIC)",
            "BerlinerBBUnknowns BerlinerBBU_524: 9:30 PM, witness J.A. Carter, 19, one light flew "
            "fast, straight and level for 12 seconds",
            "rr0 rr0_2127: J.A. Carter, 19, 21h30, 12 s, 'case Blue Book no 9675 unsolved'",
            "Hatch Hatch_UDB_7291: 21:30, 'Project Bluebook Case #9675. Red and blue night lights. "
            "Huge orange object flies over car / ground level. (ATIC.)', citing Magonia index 672",
            "Johnson: 9:30 p.m., J.A. Carter, 19, red and blue light for 12 s, 'thought at first it "
            "might have come from a police car, but then a huge, orange object flying at ground level "
            "passed him', citing Berliner and Vallee",
        ],
        item="1965-08-7468345-Dallas-Texas",
        quotes=[
            ("record card 1 (04/0730Z)",
             "One big orarga object that looked like flames. Thought was beli^ stopped tsT police at "
             "ilrst viien light reflacted from car» Terzlflc speed* 3*4 tines faster than an a/c.",
             "4 Aug 65, 04/0730Z, Dallas, Texas. Source: civilian. One object. Conclusion: "
             "Astronomical (METEOR), 'Probable meteor sighting'. Summary: 'One big orange object that "
             "looked like flames. Thought was being stopped by police at first when light reflected "
             "from car. Terrific speed, 3-4 times faster than an a/c.'"),
            ("record card 2 (12 seconds)",
             "Dim red object in strai^t flight die South to overhead and ciosseu neXl 01 visLbiy sky in "
             "12 oecor-ds* Faded* COMMENTS J Form I64 sent. Sounds like meteor bi2t tail cr trail , "
             "not reported, and description of object not too compl*^te. 5>/aluated as a seteor on "
             "tanative basis*",
             "4 August 65, Dallas, Texas. Civilian. One object, 12 seconds, ground-visual. 'Dim red "
             "object in straight flight due South to overhead and crossed half of visible sky in 12 "
             "seconds. Faded.' Comments: 'Form 164 sent. Sounds like meteor but tail or trail not "
             "reported, and description of object not too complete. Evaluated as a meteor on tentative "
             "basis. [Form] 164 indicates that edges were sharply outlined and no glow or trail "
             "observed. Also object was not very bright.'"),
            ("analysis sheet, 4 August 1965",
             "Observer ’vas out looking for unidentified flyint objects when at approxi- riately 2125 "
             "hours a dim red object appeared and was movinf; due south, straight ovei-head. The light "
             "crossed half of t.ha sky in ten to fit'teen seconds.",
             "'Observer was out looking for unidentified flying objects when at approximately 2125 "
             "hours a dim red object appeared and was moving due south, straight overhead. The light "
             "crossed half of the sky in ten to fifteen seconds ... The presented data is "
             "characteristic of a meteor, however, no trail or tail was reported. As for being a "
             "satellite, balloon or aircraft, the duration and degree of arc through which the object "
             "passed discounts such an explanation. Observer has reported two other sightings to the "
             "Air Force. As such, with the information available, the case is considered unidentified "
             "by the Air Force.'"),
            ("Blue Book letter, 2 September 1965",
             "Rafereace your unidentified obseTr/atioa of *4- Au,5!iii#t L9<35- The information in "
             "your letter vas not sufficient for e'/aluation.",
             "FTD (TDEW), Wright-Patterson AFB, 2 September 1965, to an observer at a Dallas address: "
             "'Reference your unidentified observation of 4 August 1965. The information in your letter "
             "was not sufficient for evaluation.' Signed Hector Quintanilla Jr, Major USAF, Chief, "
             "Project Blue Book."),
        ],
        reading=(
            "Two separate Dallas reports of 4 Aug 1965 sit in one Blue Book file. The 01:30 report "
            "(orange, flame-like, mistaken at first for police lights) is evaluated 'probable meteor'. "
            "The 21:25 report (dim red light, 10-15 s, an observer who was out looking for UFOs and had "
            "reported twice before) is 'considered unidentified'. Vallee's Magonia #672 takes the meteor "
            "report. Berliner takes the unidentified one. Hatch and Johnson fuse them: the unidentified "
            "report's time and witness with the meteor report's orange object and police-light detail, "
            "under the unidentified case number. The 5-catalogue 'corroboration' is two Air Force cards, "
            "one of them a probable meteor, and the strongest-sounding version is the fused one."),
        verdict="ROOTED_IN_BLUE_BOOK",
    ),
    "galesburg_1967": dict(
        event="Galesburg, Illinois, 1967-03-09",
        catalogues=[
            "BerlinerBBUnknowns BerlinerBBU_570: 7:10 PM, two housewives, pancake with rounded top, "
            "pulsating red, red lights on the rim, approached and 'seemed to explode with a brilliant "
            "white light' for 10 s, then went north",
            "Hatch Hatch_UDB_8081: 19:10, 2 women, domed pancake, blinding flash, citing Berliner",
            "NICAP_DB NICAP_DB_3391: pancake with a rounded top, red lights on rim (alternate date 11 Mar)",
            "Van Overmeire chronology: same text, 'Project Blue Book - cfr Don Berliner'",
        ],
        item="1967-03-9735209-Galesburg-Moline-Illinois",
        quotes=[
            ("record card",
             "C-a?.syburg, l olinc, Illinois: (liultip\".©) 3. sourrcE Civilian 10. CONCLUSION 1. "
             "4, NU/'.P.ER OF 03JECTS Multirlc liMIDIilMTi:’ I2D C } 2, insUFFICIKNT DATA FOK S7ALUATI0TI",
             "Project 10073 record: Galesburg, Moline, Illinois (multiple). Source: civilian. Objects: "
             "multiple. Conclusion block lists 1. UNIDENTIFIED, 2. INSUFFICIENT DATA FOR EVALUATION, "
             "3. IDENTIFIED (one file covering several sightings; which boxes are ticked cannot be read "
             "from the OCR, check the page image)."),
            ("evaluation of the Moline police film",
             "do script ion, duration and fli^^ht characteristics are smilar to that a balloon. The "
             "£nu: filia failed to revoul any inforrsation that would pute this evaluation.",
             "'Surface winds were northerly at 12 knots gusting to 24 knots. Description, duration and "
             "flight characteristics are similar to that of a balloon. The 8mm film failed to reveal any "
             "information that would refute this evaluation.'"),
            ("investigators' report: hot-air balloons found",
             ":)lastic clothin-'T ba.'^c vrcro found :ln tl'e Ibn/fiouuh area. lliesQ b-j-en r:iacle "
             "into Hot Air Balloonn* Tiic cone traction ir, siaplo* is b^xllt froii straTJC to }]cld tiie "
             "cotten of tiie bap open",
             "Plastic clothing bags found in the Monmouth area had been made into hot-air balloons "
             "(soda-straw frame, candles or a small aluminium tub as the burner); the report notes the "
             "construction had been published, and that red plastic kites with batteries and a bulb "
             "were also flown in the area."),
            ("investigators' conclusion",
             "In conclusion, it is the opinion of tiic undei’signed investigators that tuie Uo S, neirs "
             "reporting media unfittingly causes a it/ie of i.iass hysteria associated uiui unlaioim "
             "object sij^iting*",
             "'In conclusion, it is the opinion of the undersigned investigators that the U.S. news "
             "reporting media unfittingly causes a type of mass hysteria associated with unknown object "
             "sighting. Most all observers appear to be extremely reliable but have a \"strong desire to "
             "see something\" ... These conditions along with \"prank launchings\" seem to have resulted "
             "in wide spread \"UFO sightings\".'"),
            ("press clipping in the file: 'Find Balloon'",
             "A solution to the western Illi- nois flying saucer sightings mystery may have been found "
             "near the Monmouth waste dis- posal plant today.",
             "'Find Balloon. A solution to the western Illinois flying saucer sightings mystery may have "
             "been found near the Monmouth waste disposal plant today. [The] superintendent of the "
             "city's disposal plant found a hot air balloon made of a clear plastic bag, soda straws and "
             "a candle.'"),
            ("press clipping in the file: 'Find UFOs Plastic Kites'",
             "deprived flying objects landed Monday night on the southwest edge of Galesburg and were "
             "identified as red plastic kites with battery - powered light bulbs.",
             "'GALESBURG - Two unidentified flying objects landed Monday night on the southwest edge of "
             "Galesburg and were identified as red plastic kites with battery-powered light bulbs ... "
             "The resulting reddish glow fit the description of numerous UFO sightings last week in the "
             "Galesburg area, police said.'"),
            ("press clipping masthead",
             "Galesburg Register-Moil, Galesbuitj, ML Friday, AvAarch 10, 1967",
             "Galesburg Register-Mail, Galesburg, Ill., Friday, March 10, 1967 (the day after the "
             "event): contemporaneous local press, held inside the Air Force file."),
        ],
        reading=(
            "The file is a full field investigation (Chanute AFB, deputy sheriffs, a Moline policeman's "
            "8mm film, Rock Island Arsenal, weather-balloon launches) with contemporaneous Galesburg and "
            "Quad-Cities press clippings inside it. Its own explanation of the wave is home-made hot-air "
            "balloons and battery-lit red kites; two such balloons and two such kites were recovered "
            "locally. The catalogues carry one sighting of the wave (the two housewives, via Berliner's "
            "Unknowns list) and drop the file's explanation of the rest. Whether that one sighting was "
            "a balloon the file does not say in the OCR; its card leaves some sightings unidentified."),
        verdict="ROOTED_IN_BLUE_BOOK",
    ),
    "texas_town_1966": dict(
        event="'a small town in Texas', 1966-09-05",
        catalogues=[
            "Van Overmeire chronology: 'USA, a small town in Texas'; the father, sitting on his bed, "
            "sees a small person enter the sons' dark room, 'thought it was his daughter', then a "
            "luminous bar that seemed to crumble",
            "ValleeMagonia Magonia_794: 'Texas', a civilian sees a strange light and a small figure "
            "that seemed to enter a bedroom; the figure was not seen again. Source: (Atic, Magonia)",
            "NICAP_DB NICAP_DB_3139: 'unknown location, TX', BB: BBU",
            "Hatch Hatch_UDB_7796: 'NEAR KELLY AIR FORCE BASE, TX', geocoded 29.35 N 98.57 W (Kelly "
            "AFB, San Antonio), citing Vallee, Dimensions p.67",
            "Johnson Johnson_5654: 'Harlingen, Texas, near Kelly Air Force Base', citing HUMCAT case "
            "1966-40 'citing USAF Project Blue Book Files' and Vallee, Dimensions p.67",
            "NICAP_DB also lists the same family's 6 Aug 1966 (NICAP_DB_3111) and 3 Sep 1966 "
            "(NICAP_DB_3137) reports at Harlingen as separate events",
        ],
        item="1966-08-8726960-Harlinger-Texas",
        quotes=[
            ("record card",
             "Insuffici<5nt inron..ation for evaluation Adaitional infonr.ation requested hss never "
             "been received^",
             "Project 10073 record, Harlingen, Texas (filed under August 1966, the first sighting). "
             "Conclusion: 'Insufficient information for evaluation. Additional information requested "
             "and to date has never been received.' Summary covers 6 Aug (object with a small person in "
             "a lit doorway), 3 Sep (TV blanks, house lit red and yellow) and 5 Sep (small person in "
             "form-fitting white enters the dark bedroom)."),
            ("Kelly AFB message, page 1",
             "FM 28?1 AS GP KELLY AFB TEX UFO REPORT !S SUBMITTED IN ACCCRDANCE WITH APR 200-2.",
             "R 081800Z SEP 66, from 2851 AB Gp, Kelly AFB, Tex., AF IN 13059 (9 Sept 66): 'UFO report "
             "is submitted in accordance with AFR 200-2.' First sighting 6 Aug 1966 by three children "
             "aged 6 to 9; second 3 Sep 1966."),
            ("Kelly AFB message: who reported, and where",
             "THE ABC/E SITINGS WERE REPORTED TO KELLY AFB ON 6 SEP 1966 BY MT TEXAS. HOME PHONE IVE, "
             "HARLINGEN,",
             "'The above sitings were reported to Kelly AFB on 6 Sep 1966 by Mr [name withheld] ... "
             "Harlingen, Texas ... House is located in southwest part of Harlingen, fairly isolated, "
             "nearest neighbor about 400 ft away.' Kelly AFB is the reporting base in San Antonio, about "
             "360 km from Harlingen, not the location."),
            ("Kelly AFB message, item E: the 5 September event",
             "HIGH, DRESSED IN FORM FITTING WHITE, ENTER INTO THE DARK BEDROOM, MR. SSUViO IT WAS HIS "
             "SMALL DAUGHTER GOING IN TO TiLK TO HER MOTHER WHO WAS IN THE ROOM WITH HIS SONS.",
             "'On 5 Sep 1966, Mr [ ] was propped up in bed. Through his door and across a hall he could "
             "see dark doorway leading to son's bedroom. He saw a small person, about 3 1/2 to 4 ft "
             "high, dressed in form fitting white, enter into the dark bedroom. Mr [ ] assumed it was "
             "his small daughter going in to talk to her mother who was in the room with his sons. "
             "Approximately 7 or 10 minutes later a bar of light appeared and seemed to crumble. He "
             "rushed to the room and turned on the light and saw his wife and boys. They had also seen "
             "the bar of light. He stated he did not see the person in white leave and his wife stated "
             "the daughter had not been in the room at any time.'"),
            ("Kelly AFB message: radar and physical evidence",
             "ADC RADAR LOGS DO NOT RECCRO ANY UFO TYPE PHENOMENA",
             "'ADC radar logs do not record any UFO type phenomena.' 'There was no physical evidence "
             "of the object on the ground below the hover site ... There was no physical evidence to "
             "substantiate that the small person observed ... was in the house.' A local officer was "
             "asked to interview the family; the card says the information requested never came."),
        ],
        reading=(
            "The 'small town in Texas' is Harlingen. The primary is an Air Force message sent three "
            "days after the event, from the base the family phoned. Two of the six catalogue rows "
            "already pointed at it (Johnson names Harlingen and cites HUMCAT citing the Blue Book "
            "files). 'A small town in Texas' is Vallee's anonymised 'Texas' carried forward, and "
            "Hatch's 'near Kelly AFB' turns the reporting base into the location, about 360 km off, "
            "and so tags a house in Harlingen as near a military base. One message also becomes three "
            "catalogued events (6 Aug, 3 Sep, 5 Sep). The sole witness to the 5 Sep figure first "
            "took it for his daughter, a detail Magonia drops; the case closed as insufficient "
            "information because the family never sent the follow-up."),
        verdict="ROOTED_IN_BLUE_BOOK",
    ),
    "wpafb_1951": dict(
        event="Wright-Patterson AFB / Dayton, Ohio, 1951-06-01",
        catalogues=[
            "Johnson Johnson_3193: WPAFB official sees a disc turn sharply SE of Dayton, 10 pm; "
            "citing Hall, The UFO Evidence p.23 and Dolan p.400",
            "NICAP_DB NICAP_DB_819: 'Wright-Patterson AFB official watched disc make sharp turn. [III]'",
            "Dolan Dolan_72: base official sees disc-shaped object moving sharply",
            "Hatch Hatch_UDB_1915: 22:00 near Dayton, USAF officer in car, citing Hall (index 23)",
            "EberhartUFOI Eberhart_1655: ATIC official driving west near Dayton, bluish-white 'stubby "
            "cigar', right-angle turn; citing UFOEv p.23",
        ],
        item=None,
        quotes=[],
        reading=(
            "All five catalogue rows go back to one book, Hall's The UFO Evidence (NICAP 1964) p.23. "
            "Sparks's Blue Book Unknowns compilation lists the case with no Blue Book number. The "
            "archive.org Blue Book mirror holds only three June 1951 case files (Surrey, Mikkeli, "
            "Thule), the 1951 index OCR has no Dayton or Wright-Patterson row, and full-text search of "
            "the collection for the catalogue wording finds nothing. Still one book deep."),
        verdict="NOT_FOUND_ONE_BOOK_DEEP",
    ),
}

# searches whose results are recorded as-is, found or not
META_SEARCHES = {
    "texas_town_1966": ["collection:(project-blue-book) AND identifier:1966-09* AND title:(Texas)"],
    "wpafb_1951": ["collection:(project-blue-book) AND identifier:1951-06*",
                   "collection:(project-blue-book) AND (title:(Wright) OR title:(Patterson) OR "
                   "title:(Dayton)) AND identifier:195*"],
    "dallas_1965": ["collection:(project-blue-book) AND identifier:1965-08* AND title:(Texas)"],
}
FTS_SEARCHES = {
    "texas_town_1966": ['"bedroom"'],
    "wpafb_1951": ['"stubby cigar"', '"slower than a meteor"'],
}


def adv(q):
    url = ADV + "?" + urllib.parse.urlencode({"q": q, "fl[]": "identifier", "rows": 500, "output": "json"})
    d = json.loads(pp.get(url))
    return sorted(x["identifier"] for x in d["response"]["docs"])


def fts(q):
    url = FTS + "?" + urllib.parse.urlencode({"service_backend": "fts", "user_query": q,
                                              "hits_per_page": 100, "filter_map": BB_FILTER})
    d = json.loads(pp.get(url))
    hits = []

    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k == "hits" and isinstance(v, dict):
                    hits.extend(h.get("fields", {}).get("identifier") for h in v.get("hits", []))
                else:
                    walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(d)
    return sorted(h for h in hits if h)


def main():
    out = {}
    for tid, t in TRACES.items():
        rec = {k: v for k, v in t.items() if k != "quotes"}
        rec["searches"] = [dict(kind="metadata", query=q, results=adv(q)) for q in META_SEARCHES.get(tid, [])]
        for q in FTS_SEARCHES.get(tid, []):
            r = fts(q)
            yr = {"texas_town_1966": ("1966-08", "1966-09"), "wpafb_1951": ("1951-",)}.get(tid, ())
            rec["searches"].append(dict(kind="full_text", query=q, n_hits=len(r),
                                        hits_in_window=[h for h in r if h.startswith(yr)] if yr else r))
        if t["item"]:
            item = t["item"]
            pg = pp.pages_of(item, item)
            rec["item_url"] = f"https://archive.org/details/{item}"
            rec["scan_pages"] = len(pg["pages"]) if pg else None
            rec["quotes"] = []
            for label, ocr, clean in t["quotes"]:
                q = dict(label=label, transcription=clean, ocr_matched=ocr)
                if pg:
                    i, score = pp.find_page(pg, ocr, "")
                    if i is not None and score >= 2:
                        q.update(scan_page=i + 1, match_score=score,
                                 viewer=pp.viewer_link(item, item, i, single=True))
                    else:
                        q["scan_page"] = None
                        q["match_score"] = score
                rec["quotes"].append(q)
                print(tid, label, q.get("scan_page"), q.get("match_score"), flush=True)
        out[tid] = rec
    json.dump(dict(method=__doc__.split("Usage:")[0].strip(), targets=out), open(OUT, "w"),
              indent=1, ensure_ascii=False)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
