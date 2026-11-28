# Periodicals, session 7: 7,260 issues, and Project Blue Book under the echo targets

*Session 7, 2026-11-27/28. Branch `claude/project-thread-4hsngq` in `tfawhellen-sudo/UFOAI`.
Every table marked "generated" comes from `omega/periodicals_s7_report.py` reading the vault JSON,
so the write-up and the data cannot drift apart. Re-run it after any change to the vault.*

## Bottom line

1. **About a quarter of the multi-catalogue events have a real contemporaneous printed root.**
   With 6,416 more bulletin issues (corpus B) on top of session 3's 860, and every machine
   root read by eye, **76 of 310 testable events (24.5%)** have a bulletin issue that reports
   the event within 24 months of it. Corpus A alone gave 40 (12.9%). The shuffle null predicts
   13.3 chance roots; reading by eye threw out 13 (coincidences plus date conflicts). The null
   and the reading agree almost exactly, which is the best check either has had.
2. **The more catalogues carry an event, the more often it has a root:** 15% for
   single-catalogue events, 64% for events in six or more. That is the opposite of
   "corroboration with nothing underneath" at the top end.
3. **Session 3's echo-chamber exhibit was wrong for three of its four cases.** The bulletins
   still give the four targets nothing within 24 months. But the Air Force files do:
   - **Dallas 1965** is two Blue Book cards, one of them a probable meteor. Two catalogues
     fused the cards into one stronger-sounding case.
   - **Galesburg 1967** is a full field investigation. Its own explanation for the wave is
     home-made hot-air balloons and battery-lit kites, with local press clippings in the file.
   - **"A small town in Texas" 1966** is Harlingen, Texas: a Kelly AFB message sent three days
     after the event.

   Only **Wright-Patterson 1951** is still one book deep, in Hall (1964) p.23.
4. **The catalogues bend the record in ways you can measure.** Hatch turns the base that filed
   a report into the place it happened. It puts a Harlingen house at Kelly AFB, about 360 km
   away, and so tags it as near a military base. One Kelly AFB message turns into three
   catalogued events. A witness's "I assumed it was my daughter" gets dropped. This is direct
   evidence for how near-base and multi-witness signals can be manufactured downstream.
5. **Blue Book works as a third corpus, and its coverage is the limit.** Of 145 testable
   events from 1947–69, 12 match a Blue Book case file by name and month. Reading them by eye
   leaves **9 genuine**, against 3.8 expected by chance. Three of the nine have no bulletin
   root at all. One is Groveton, Missouri (1968, five catalogues), which Blue Book carries as
   UNIDENTIFIED. The archive.org mirror is incomplete (for example, December 1967 has 29
   items), so 9 is a floor.

What this does **not** say: a root shows that an event was reported in print when it happened.
It does not show that the event was anomalous. Several of the roots and several of the Blue
Book files carry prosaic explanations (birds, meteor, balloons, hoax).

## 1. Corpus

Corpus A is session 3's three US runs: MUFON UFO Journal / Skylook, APRO Bulletin and CUFOS
IUR. It has 844 dated issues and 70.0M characters.

Corpus B is new this session. It is **6,416 issues from 422 series**, with 545.4M characters,
fetched from archive.org and OCR-indexed:
- the Flying Saucer Review "ultimate collection" (244 issues, 1955–2003);
- the Lumières dans la Nuit run (255 issues);
- the AFU *ufonewsletters* collection (everything else, including 484 issues of the
  UFO Newsclipping Service, 1969–2010).

Three kinds of issue were excluded: 254 duplicates of corpus A, 69 with no text and 5 that
could not be dated. The month of issue is known for 4,833 of the B issues (75%). The others
carry a year, a season or an interpolated position.

The B issues by decade: 1950s 259, 1960s 676, 1970s 1,309, 1980s 1,258, 1990s 1,682,
2000s 1,132 and 2010 100. Coverage is thinnest in the 1950s, which hurts the 1954 French wave.

The largest series (generated):

<!-- TABLE:Corpus -->

One known passenger: the AFU collection includes 138 False Memory Syndrome Foundation
newsletters. They carry no case reports, so their only effect is to add a little to the null.

## 2. Method (unchanged from session 5 except where noted)

- **Events:** the 434 multi-catalogue events of `provenance_graph_434`. Of those, 310 are
  testable (bulletin coverage exists at the event date and the event has a place token).
- **Detection:** a place token within ±320 characters of the event's date. The **strict**
  rule needs the year plus an English month name. The **recall** rule also accepts month
  names in French, German, Spanish, Italian, Portuguese, Dutch and the Scandinavian languages,
  and numeric dates, but only when the full day matches.
- **Classes:** ROOTED if the earliest supporting issue is 0–24 months after the event,
  LATE_ONLY if every supporting issue is later than that, ABSENT if there are none.
- **Null:** event dates shuffled 200 times, with a bootstrap CI on the effect and a
  pre-event probe (hits in issues printed *before* the event, which can only be false).
- **Dating (new):** FSR issues are dated from masthead anchors, which are never dropped,
  then Vol/No, then interpolation. Each year's Jul/Aug issue (No 4) is filed out of sequence
  in the collection, and a Winter No 4 issue is December. LDLN issues use weak anchors with
  an outlier loop. AFU issues use the month, season or quarter in the title, in any of 12
  languages. `omega/provenance_graph_v2.py` carries the rules.
- **Reading by eye (new):** every ROOTED edge in both reported cells was read. That is the 43
  corpus-A strict roots and the 50 roots that corpus B adds under the recall rule. The
  verdicts are GENUINE, GENUINE_DAY (1–7 days off), PLAUSIBLE, DATE_CONFLICT and COINCIDENCE.
  Only GENUINE and GENUINE_DAY count as roots. Each verdict records what the issue says and
  which source the issue names. They are in `omega/periodicals_s7/edge_verdicts.json`.
- **Page cites:** every edge is located to its scanned page (206 of 206) with a BookReader
  link. See `provenance_pages.json`.

## 3. Results

### 3.1 Four cells (generated)

<!-- TABLE:Four cells -->

Moving from A|strict to A+B|recall changed three things. 39 events went from ABSENT to ROOTED
and 11 from LATE_ONLY to ROOTED. Another 51 went from ABSENT to LATE_ONLY.

### 3.2 Machine roots against roots read by eye (generated)

<!-- TABLE:Verified -->

The null predicts 3.8 chance roots in corpus A, and reading by eye threw out 2. For A+B it
predicts 13.3, and reading threw out 13. The two methods were built independently, and they
agree on how many false roots there are.

The 76 verified roots:
- **Lag:** median 5 months after the event. 30 appear within 3 months and 63 within 12.
- **Earliest source:** APRO 19, MUFON 19, FSR 7, LDLN 6, other B series 23 and IUR 2.
- **By decade of the event:** 1950s 6/64 (9%), 1960s 20/82 (24%), 1970s 34/106 (32%),
  1980s 10/30 (33%) and 1990s 6/28 (21%).

### 3.3 What the root issue cites (generated)

<!-- TABLE:Sources named -->

Most roots are second-hand: an investigator's report or a press story. The
bulletin itself is rarely the first witness. 18 roots name no source at all.

### 3.4 The catalogue-count gradient (generated)

<!-- TABLE:Gradient -->

### 3.5 Issues dated only approximately (generated)

<!-- TABLE:Approximate issue dates -->

Of the year-only issues, one could be more than 24 months late: Lake Navsjön, AFU 1982 No 25.
Reading it as LATE would move the total from 76 to 75. The interpolated FSR and LDLN dates
sit between dated neighbours, so they carry about ±3 months of uncertainty.

## 4. The echo targets

### 4.1 In the bulletins (generated)

<!-- TABLE:Echo targets -->

All five in-window hits for the Texas target were read, and all are coincidences. Two quote
Exeter, Levelland and the Damon TX patrolmen. Two FSR references cite an 1897 airship.
UFOIC No 17 reports a different case (Dallas, 28 Sep 1966).

**Session 3's "controls 4/4" needs correcting.** It counted mentions at any time. Within the
0–24-month window that defines a root, Socorro (12), Exeter (5) and Trans-en-Provence (2) are
found, but **Kecksburg is found in none of the 7,260 issues**. Kecksburg's coverage is almost
all from later years. So absence from the bulletins is weak evidence on its own, which is why
the targets were taken down to the Air Force files next.

### 4.2 In Project Blue Book

Source: `omega/bluebook_echo_trace.py` → `evidence_vault/07_PERIODICALS_PRIMARY/echo_targets_bluebook.json`.
Each quote there carries its scan page, a link to the page image and the OCR the page
match used.

**Dallas, 4 Aug 1965 (5 catalogues).** The file is
[1965-08-7468345-Dallas-Texas](https://archive.org/details/1965-08-7468345-Dallas-Texas) and
holds two separate reports.

The first is at 04/0730Z, which is 01:30 local:
- The witness saw "one big orange object that looked like flames. Thought was being stopped
  by police at first when light reflected from car."
- The card concludes **"Astronomical (METEOR) Probable meteor sighting"**
  ([scan 1](https://archive.org/details/1965-08-7468345-Dallas-Texas/page/n0/mode/1up)).

The second is at 21:25:
- A "dim red object" crossed half the sky in 10–15 s
  ([card, scan 9](https://archive.org/details/1965-08-7468345-Dallas-Texas/page/n8/mode/1up)).
- The observer "was out looking for unidentified flying objects" and "has reported two other
  sightings".
- The analysis sheet says the case "is considered unidentified by the Air Force"
  ([scan 22](https://archive.org/details/1965-08-7468345-Dallas-Texas/page/n21/mode/1up)).

The catalogues split along the cards. Vallée's Magonia #672 takes the meteor card. Berliner's
Unknowns takes the unidentified card (J.A. Carter, 19, 9:30 pm). **Hatch and Johnson fuse the
two:** they attach the unidentified card's time, witness and case number to the meteor card's
huge orange object and police-light detail. So the five catalogues amount to two Air Force
cards, one of which is a probable meteor, and the most dramatic version is the fused one.

**Galesburg, 9 Mar 1967 (6 catalogues).** The file is
[1967-03-9735209-Galesburg-Moline-Illinois](https://archive.org/details/1967-03-9735209-Galesburg-Moline-Illinois),
94 scanned pages from a full field investigation. It involved:
- Chanute AFB;
- deputy sheriffs in Knox and Henry counties;
- a Moline policeman's 8mm film;
- Rock Island Arsenal;
- weather-balloon launches on 9 March.

What the file says:
- **The film:** "Description, duration and flight characteristics are similar to that of a
  balloon. The 8mm film failed to reveal any information that would refute this evaluation"
  ([scan 12](https://archive.org/details/1967-03-9735209-Galesburg-Moline-Illinois/page/n11/mode/1up)).
- **Balloons:** plastic clothing bags made into hot-air balloons were found in the Monmouth
  area.
- **The investigators' conclusion:** media-driven "mass hysteria" plus "prank launchings"
  ([scan 85](https://archive.org/details/1967-03-9735209-Galesburg-Moline-Illinois/page/n84/mode/1up)).
- **Press clippings inside the file:** "Find Balloon"
  ([scan 72](https://archive.org/details/1967-03-9735209-Galesburg-Moline-Illinois/page/n71/mode/1up));
  "Find UFOs Plastic Kites", red kites with battery bulbs whose "reddish glow fit the
  description of numerous UFO sightings last week in the Galesburg area, police said"
  ([scan 93](https://archive.org/details/1967-03-9735209-Galesburg-Moline-Illinois/page/n92/mode/1up));
  and the *Galesburg Register-Mail* of 10 March 1967, the day after.

The catalogues carry one sighting from the wave, the two housewives at 7:10 pm, which comes
via Berliner's Unknowns. They drop the file's explanation for the rest of it. The OCR does not
show which conclusion box is ticked for that one sighting, so check the card image.

**"A small town in Texas", 5 Sep 1966 (6 catalogues).** This is **Harlingen**, filed under the
first sighting (August):
[1966-08-8726960-Harlinger-Texas](https://archive.org/details/1966-08-8726960-Harlinger-Texas).
It was found by archive.org full-text search for "bedroom". A metadata search cannot see it,
because both the month and the town differ from the catalogue entries.

The primary is a message from the 2851st Air Base Group at Kelly AFB, 081800Z Sep 66
([scan 2](https://archive.org/details/1966-08-8726960-Harlinger-Texas/page/n1/mode/1up)).
It went out three days after the event, and its sightings "were reported to Kelly AFB on
6 Sep 1966". It covers:
- 6 Aug: three children aged 6–9 see a cup-shaped object with a small person in a lit
  "doorway";
- 3 Sep: the TV snows out and the house is lit red and yellow;
- 5 Sep: the father, propped up in bed, sees a small person "dressed in form fitting white,
  enter into the dark bedroom". He "assumed it was his small daughter going in to talk to her
  mother". A bar of light appeared 7–10 minutes later. His wife said the daughter had not
  been in the room
  ([scan 4](https://archive.org/details/1966-08-8726960-Harlinger-Texas/page/n3/mode/1up)).

ADC radar logs recorded nothing, and there was no physical evidence. The card closes the case
as "insufficient information … additional information requested and to date has never been
received".

Session 3 called this event "untestable by construction". Two things were wrong with that:
- One of the six catalogue rows already pointed at the file: Johnson names Harlingen and cites
  HUMCAT 1966-40, "citing USAF Project Blue Book Files".
- "A small town in Texas" is Vallée's anonymised "(Texas)" carried forward.

Three artefacts are worth keeping:
- Hatch's "NEAR KELLY AIR FORCE BASE, TX" is geocoded to Kelly AFB in San Antonio, about 360 km
  from Harlingen. The reporting base became the location, so the case gets tagged as near a
  military facility.
- NICAP lists the 6 Aug, 3 Sep and 5 Sep reports as three separate events.
- Magonia drops the witness's own first explanation.

**Wright-Patterson / Dayton, 1 Jun 1951 (5 catalogues).** This one is still not found. All five
rows go back to Hall, *The UFO Evidence* (NICAP 1964) p.23. Sparks's Blue Book Unknowns
compilation lists it with no Blue Book number. What was tried:
- the mirror's June 1951 items: there are only 3 (Surrey, Mikkeli, Thule);
- items titled Dayton, Wright or Patterson: 54, none from 1951;
- the 1951 index OCR: no Dayton or WPAFB row;
- full-text search for "stubby cigar" and "slower than a meteor": 1 and 7 hits, none from 1951
  Dayton.

## 5. Blue Book as corpus C (pilot)

Source: `omega/bluebook_corpus_c.py` → `bluebook_corpus_c.json`.

For each of the 145 testable events from 1947–69, the script looks for a Blue Book item filed
in the event's month or the month either side whose place matches. It knows the state, so
Ashland, Nebraska is not Ashland, Kentucky. The null repeats the search with the window
shifted ±24 and ±36 months: same place, wrong year.

| | all 1947–69 | US only |
|---|---|---|
| events | 145 | 57 |
| machine matches | 12 | 11 |
| expected by chance (wrong-year null) | 3.8 | 1.8 |
| **genuine on reading the record card** | **9** | **8** |
| genuine, with no bulletin root | 3 | 2 |

Reading by eye removed three matches:
- **Knoxville:** the file is from 12 Nov 1957 and the Dante event is 6 Nov.
- **Exeter:** the event is 21 Oct 1965 but the file is the 3 Sep case.
- **Southampton:** the event is 23 Oct but the file is 30 Oct 1966.

Three matches is about what chance predicts.

The genuine nine are Socorro, Eagle River, Cherry Creek, Oradell, Groveton, Hubbard, Brush
Creek, Charlottesville and Trindade. Three have Blue Book verdicts worth noting:
- Oradell 1962: **birds**;
- Trindade 1958: **hoax**;
- Groveton 1968: **UNIDENTIFIED** (the cows bawled, then a 100-ft craft).

**Recall is the weak side.** The archive.org mirror is not the full microfilm:
- months can be thin (December 1967 has 29 items, September 1961 has 53);
- the Hill case (September 1961) and the Schirmer case (Ashland, Nebraska, December 1967) are
  not in it under any matching title;
- a name like "Dexter Township" does not match a file titled "Dexter".

So 9 is a floor. The full-text route that found Harlingen is the way to raise it.

## 6. Corrections to earlier sessions

1. **Session 3, "six catalogues citing each other, with nothing underneath"** is withdrawn for
   Dallas, Galesburg and Texas. The finding came from searching only the bulletins. All three
   have Air Force case files.
2. **Session 3, "a small town in Texas is untestable by construction"** is withdrawn. It is
   Harlingen, and one catalogue row already said so.
3. **Session 3, "controls 4/4"** counted mentions at any time. Within 24 months, Kecksburg is
   0 of 7,260 issues.
4. **Session 5, Trans-en-Provence** is ROOTED, not LATE_ONLY. Session 5 put the miss down to
   1981 bulletins not printing month names. The real cause was coverage: corpus A had no
   French bulletin. TEP roots in LDLN 207 (Aug–Sep 1981, 8 months, the enquiry of LDLN
   delegate M. Julien, gendarmerie samples sent to GEPAN). It also roots under the strict
   rule, in New England UFO Newsletter No 23 (Oct 1981).
5. **Session 5's 13.9%** stands as the machine rate for corpus A. The verified rate for corpus
   A is 12.9% (40/310). The headline number is now 24.5% verified on A+B.
6. **Dating fixes made during this session:**
   - AFU issues whose month comes before the year in the title had been dated year-only;
     about 3,035 issues were affected.
   - An outlier loop dropped 20 correct FSR masthead dates. While those dates were missing,
     Biberach 1970 looked ROOTED. It is LATE_ONLY at 27 months.
   - Quarterly winter issues had been dated January. They are December.

## 7. Red team

- **One reader, not blind.** I read all 93 edges and the 12 Blue Book matches myself, with
  the event in front of me. The agreement with the shuffle null (13 thrown out against 13.3
  predicted) is the main protection. A second, blind reader on a random 20 would be the proper
  check.
- **A root is not independent corroboration.** Many roots cite one investigator or one press
  story, and later catalogues often draw on those same bulletins. A root shows the event was
  in print when it happened, not that two independent observers saw it.
- **Place tokens come from the catalogues.** If a catalogue garbled the place name, the event
  cannot root. That is one reason Lake Navsjön, Dexter Township and similar compound names
  under-match.
- **OCR.** Pre-1975 offset print and French accents defeat some dates. The recall rule
  recovers part of that, and the pre-event probe (3.9% on A+B|recall) bounds the false
  positives.
- **Corpus bias.** The added corpus is mostly European and later. The 1950s, the decade most
  quoted in "classic" cases, is still the thinnest, and NICAP's *UFO Investigator* is absent:
  archive.org has one issue and nicap.org is blocked from here.
- **Blue Book mirror.** It was matched by title, and the mirror is incomplete. Index OCR is
  unreliable: the 1965 index OCR has no "Dallas" row although the Dallas file exists.

## 8. Next tests, in order

1. **Full-text Blue Book search for every testable 1947–69 event,** using the archive.org FTS
   backend with the place plus a distinctive word from the catalogue text. This is the route
   that found Harlingen, and it lifts the corpus C floor.
2. **The full set of 12 events from Phase 1** with zero upstream roots. Regenerate
   `track3_deep_provenance.json`, which is not committed, and put each event through bulletins
   A+B plus Blue Book FTS.
3. **NICAP *UFO Investigator*.** Try mirrors other than nicap.org: university library scans,
   the CUFOS digital archive, and Google Books snippets for the 1957–1980 run.
4. **Hall 1964 p.23** for Wright-Patterson 1951. A scanned copy of *The UFO Evidence* would
   show what the entry cites. NICAP hosts it, but nicap.org is blocked here.
5. **A blind second reader** on 20 random verdicts, and on the Galesburg card image to see
   which conclusion box is ticked.
6. **A reporting-base audit across Hatch,** to measure how many near-base geocodes are
   actually the location of the base that filed the report. This bears directly on the
   craft-geography and facility-proximity results from earlier sessions.

## Appendix A. Corpus-A strict roots, read by eye (generated)

<!-- TABLE:Corpus-A strict roots, read by eye -->

## Appendix B. New roots from corpus B, read by eye (generated)

<!-- TABLE:New roots from corpus B, read by eye -->

## Files

| file | what |
|---|---|
| `omega/provenance_graph_v2.py` | the graph: corpora, dating, detection, cells, null |
| `omega/echo_targets_v2.py` | echo targets in A+B |
| `omega/periodical_pages.py` | page cites |
| `omega/periodicals_s7/edge_verdicts.json` | by-eye verdicts on 94 edges (93 counted, plus Biberach) |
| `omega/bluebook_echo_trace.py` | Blue Book traces of the four targets |
| `omega/bluebook_corpus_c.py` | Blue Book corpus C pilot |
| `omega/periodicals_corpus_summary.py` | corpus table |
| `omega/periodicals_s7_report.py` | every generated table in this report |
| `evidence_vault/07_PERIODICALS_PRIMARY/` | `provenance_graph_v2.json`, `echo_targets_v2.json`, `provenance_pages.json`, `echo_targets_bluebook.json`, `bluebook_corpus_c.json`, `corpus_summary_s7.json` |
| `/mnt/project-files/omega/periodicals_s7/` | corpus B texts tarball (232 MB), for re-running without refetching |
