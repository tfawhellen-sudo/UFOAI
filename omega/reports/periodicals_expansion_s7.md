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

| series | issues | span | chars | month known |
|---|---|---|---|---|
| A:MUFON | 485 | 1967-09 – 2008-12 | 48.7M | 484 |
| UFO_Newsclipping_Service | 484 | 1969-05 – 2010-12 | 82.2M | 484 |
| misc | 265 | 1962-06 – 2008-06 | 28.2M | 121 |
| A:APRO | 260 | 1952-07 – 1987-09 | 13.0M | 259 |
| LDLN | 255 | 1958-02 – 1989-06 | 33.7M | 169 |
| FSR | 244 | 1955-04 – 2003-12 | 36.4M | 220 |
| UFO_Nyt | 233 | 1958-11 – 2010-06 | 30.0M | 146 |
| JUFOF | 188 | 1980-01 – 2010-06 | 19.3M | 188 |
| OVNI | 154 | 1991-07 – 2010-11 | 4.8M | 154 |
| Australian_UFO_Bulletin | 151 | 1957-12 – 2007-09 | 10.2M | 150 |
| False_Memory_Syndrome_Foundation | 138 | 1992-03 – 2010-12 | 12.0M | 134 |
| UFO_Mail | 124 | 2002-06 – 2010-06 | 2.4M | 0 |
| Awareness | 119 | 1967-06 – 2010-06 | 9.1M | 36 |
| A:IUR | 99 | 1976-11 – 2004-06 | 8.3M | 91 |
| Magonia | 99 | 1979-06 – 2009-04 | 11.0M | 85 |
| TUFOIC_Newsletter | 89 | 1971-06 – 2010-01 | 2.2M | 64 |
| Touchstone | 89 | 1983-07 – 2010-10 | 2.5M | 89 |
| Amskaya | 83 | 1986-01 – 2010-10 | 2.1M | 83 |
| Inforespace | 81 | 1972-06 – 2006-06 | 13.7M | 0 |
| Bilk | 80 | 1985-03 – 1998-11 | 0.8M | 80 |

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

| corpus | rule | issues | ROOTED / 310 | rate | shuffle null (95%) | effect over null (95% CI) | pre-event probe |
|---|---|---|---|---|---|---|---|
| A | strict | 844 | 43 | 13.9% | 1.2% (0.3%–2.3%) | +12.7 pts (+8.8 to +16.5) | 1.3% |
| A | recall | 844 | 43 | 13.9% | 1.2% (0.3%–2.3%) | +12.6 pts (+8.8 to +16.5) | 1.3% |
| A+B | strict | 7,260 | 77 | 24.8% | 3.7% (2.3%–5.2%) | +21.1 pts (+16.3 to +26.0) | 3.2% |
| A+B | recall | 7,260 | 93 | 30.0% | 4.3% (2.6%–5.8%) | +25.7 pts (+20.5 to +30.9) | 3.9% |

Moving from A|strict to A+B|recall changed three things. 39 events went from ABSENT to ROOTED
and 11 from LATE_ONLY to ROOTED. Another 51 went from ABSENT to LATE_ONLY.

### 3.2 Machine roots against roots read by eye (generated)

| | corpus A, strict rule | + corpus B, recall rule |
|---|---|---|
| machine ROOTED | 43 | 43 + 50 new = 93 |
| read by eye | 43: {'GENUINE': 37, 'COINCIDENCE': 1, 'GENUINE_DAY': 3, 'PLAUSIBLE': 1, 'DATE_CONFLICT': 1} | 50 new: {'GENUINE': 34, 'DATE_CONFLICT': 3, 'GENUINE_DAY': 2, 'COINCIDENCE': 8, 'PLAUSIBLE': 3} |
| verified roots (GENUINE or GENUINE_DAY) | 40/310 (12.9%) | 76/310 (24.5%) |
| chance roots the shuffle null predicts | 3.8 | 13.3 |
| roots read as COINCIDENCE or DATE_CONFLICT | 2 | 13 |

The null predicts 3.8 chance roots in corpus A, and reading by eye threw out 2. For A+B it
predicts 13.3, and reading threw out 13. The two methods were built independently, and they
agree on how many false roots there are.

The 76 verified roots:
- **Lag:** median 5 months after the event. 30 appear within 3 months and 63 within 12.
- **Earliest source:** APRO 19, MUFON 19, FSR 7, LDLN 6, other B series 23 and IUR 2.
- **By decade of the event:** 1950s 6/64 (9%), 1960s 20/82 (24%), 1970s 34/106 (32%),
  1980s 10/30 (33%) and 1990s 6/28 (21%).

### 3.3 What the root issue cites (generated)

| source the bulletin names (an event can have more than one) | verified roots (of 76) |
|---|---|
| press | 24 |
| investigator | 28 |
| official | 10 |
| bulletin | 6 |
| none | 18 |

Most roots are second-hand: an investigator's report or a press story. The
bulletin itself is rarely the first witness. 18 roots name no source at all.

### 3.4 The catalogue-count gradient (generated)

| catalogues | events | A, strict: machine ROOTED | A, strict: verified | A+B, recall: verified |
|---|---|---|---|---|
| 1 | 150 | 10 (6.7%) | 9 (6.0%) | 23 (15.3%) |
| 2 | 38 | 4 (10.5%) | 4 (10.5%) | 8 (21.1%) |
| 3 | 32 | 4 (12.5%) | 4 (12.5%) | 8 (25.0%) |
| 4 | 32 | 8 (25.0%) | 7 (21.9%) | 12 (37.5%) |
| 5 | 33 | 6 (18.2%) | 5 (15.2%) | 9 (27.3%) |
| 6+ | 25 | 11 (44.0%) | 11 (44.0%) | 16 (64.0%) |

### 3.5 Issues dated only approximately (generated)

| event | issue | dated as | lag used | lag if Jan | lag if Dec | still 0-24 either way? |
|---|---|---|---|---|---|---|
| Cussac | FSR__the-flying-saucer-review-ultimate-collection__84.FSR.tx | interpolated | 16 | 5 | 16 | interpolated between dated issues (about ±3 months) |
| Dannes | LDLN_Contact_Lecteurs__LDLN_Contact_Lecteurs_1972_001.txt | year only | 13 | 8 | 19 | yes |
| Torriente | Arkiv_X__Arkiv_X_1996_4.txt | year only | 8 | 3 | 14 | yes |
| SALVETAT | LDLN__LDLN_No_136.txt | interpolated | 8 | 2 | 13 | interpolated between dated issues (about ±3 months) |
| Lake Navsjon | misc__AFU_1982_25.txt | year only | 23 | 18 | 29 | no: may be >24 |
| PODVINJE | LDLN__LDLN_No_135.txt | interpolated | 6 | 1 | 12 | interpolated between dated issues (about ±3 months) |
| RUNCORN | FSR__the-flying-saucer-review-ultimate-collection__210.FSR.t | interpolated | 2 | -1 | 10 | interpolated between dated issues (about ±3 months) |

Of the year-only issues, one could be more than 24 months late: Lake Navsjön, AFU 1982 No 25.
Reading it as LATE would move the total from 76 to 75. The interpolated FSR and LDLN dates
sit between dated neighbours, so they carry about ±3 months of uncertainty.

## 4. The echo targets

### 4.1 In the bulletins (generated)

| event | role | A: dated mentions (any time) | A: within 0–24 mo | A+B: dated mentions | A+B: within 0–24 mo, by source |
|---|---|---|---|---|---|
| galesburg_1967 | TARGET | 0 | 0 | 0 | 0  |
| texas_town_1966 | TARGET | 3 | 0 | 12 | 5 {'UFO_Nyt': 2, 'FSR': 2, 'UFOIC_Newsletter': 1} |
| dallas_1965 | TARGET | 0 | 0 | 2 | 0  |
| wpafb_1951 | TARGET | 0 | 0 | 0 | 0  |
| socorro_1964 | CONTROL | 31 | 3 | 98 | 12 {'FSR': 3, 'UFO_Nyt_Sept_Okt': 1, 'Flying_Saucer_News': 1, 'UFO_Magazine_Annual': 1, 'UFO_Nyt': 2, 'BUFORA_Journal': 1} |
| exeter_1965 | CONTROL | 5 | 0 | 29 | 5 {'FSR': 2, 'UFO_Nyt': 2, 'Australian_Flying_Saucer_Review': 1} |
| kecksburg_1965 | CONTROL | 10 | 0 | 58 | 0  |
| tep_1981 | CONTROL | 3 | 0 | 40 | 2 {'New_England_UFO_Newsletter': 1, 'LDLN': 1} |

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

| event | date | cats | earliest issue | lag (mo) | page | verdict | what the issue says | source it names |
|---|---|---|---|---|---|---|---|---|
| Petare (000846) | 1954-11-28 | 5 | APRO 1954-11 | 0 | [scan 11/12](https://archive.org/details/apro-bulletin/APRO%20Bulletin%20-%201954%2011%2015%20-%20Vol%203%20No%203/page/n10/mode/1up) | **GENUINE** | Gustavo Gonzales and Jose Ponce, Petare, 2 a.m. 28 Nov 1954; the issue's masthead says 15 Nov 1954, so it appeared late | letters from Mr Gonzales and Mr Rolas of Caracas |
| Galt (000227) | 1957-07-30 | 7 | APRO 1957-09 | 2 | [scan 1/6](https://archive.org/details/apro-bulletin/APRO%20Bulletin%20-%201957%2009%20-%20September/page/n0/mode/1up) | **GENUINE** | 15-year-old boy, saucer landing in a corn-stubble field near Galt, Ontario, Tuesday 30 Jul 1957; 30-ft circle | Toronto Telegram; Toronto Daily Star |
| Eagle River (000230) | 1961-04-18 | 7 | APRO 1961-05 | 1 | [scan 1/6](https://archive.org/details/apro-bulletin/APRO%20Bulletin%20-%201961%2005%2000%20-%20May/page/n0/mode/1up) | **GENUINE** | Joe Simonton, 60, chicken farmer, Eagle River WI, 11 a.m. 18 Apr 1961 | — |
| Portsmouth (000045) | 1961-09-19 | 9 | APRO 1963-03 | 18 | [scan 7/8](https://archive.org/details/apro-bulletin/APRO%20Bulletin%20-%201963%2003%2000%20-%20March/page/n6/mode/1up), p.7 | **GENUINE** | Betty and Barney Hill, a Portsmouth couple, US Route 3, night of 19-20 Sep 1961 | interviewed 21 Oct 1961 by Walter N. Webb (Hayden Planetarium) |
| Oradell (000881) | 1962-09-15 | 5 | APRO 1963-05 | 8 | [scan 1/6](https://archive.org/details/apro-bulletin/APRO%20Bulletin%20-%201963%2005%2000%20-%20May/page/n0/mode/1up) | **GENUINE** | three boys, Oradell NJ reservoir, 7.55 p.m. Saturday 15 Sep 1962 | — |
| Iguape (001524) | 1963-10-31 | 4 | APRO 1964-01 | 3 | [scan 1/6](https://archive.org/details/apro-bulletin/APRO%20Bulletin%20-%201964%2001%2000%20-%20January/page/n0/mode/1up) | **GENUINE** | Rute de Souza, 8, near Iguape (Brazil), 31 Oct 1963 | — |
| Socorro / Zamora (000074) | 1964-04-24 | 9 | APRO 1964-05 | 1 | [scan 1/10](https://archive.org/details/apro-bulletin/APRO%20Bulletin%20-%201964%2005%2000%20-%20May/page/n0/mode/1up) | **GENUINE** | Patrolman Lonnie Zamora, Socorro NM police, 6.50 p.m. Friday 24 Apr 1964 | APRO investigation (day-by-day account) |
| Valensole / Masse (000236) | 1965-07-01 | 7 | APRO 1965-07 | 0 | [scan 1/8](https://archive.org/details/apro-bulletin/APRO%20Bulletin%20-%201965%2007%2000%20-%20July-August/page/n0/mode/1up) | **GENUINE** | Maurice Masse, 41, lavender field outside Valensole, 5 a.m. 1 Jul 1965 | — |
| Cherry Creek (000075) | 1965-08-19 | 8 | APRO 1965-11 | 3 | [scan 7/8](https://archive.org/details/apro-bulletin/APRO%20Bulletin%20-%201965%2011%2000%20-%20November-December/page/n6/mode/1up), p.7 | **GENUINE** | Harold Butcher, 16, father's dairy farm, Cherry Creek NY, c.8.20 p.m. 19 Aug 1965 | — |
| Falcon Lake (000138) | 1967-05-20 | 8 | APRO 1967-05 | 0 | [scan 1/12](https://archive.org/details/apro-bulletin/APRO%20Bulletin%20-%201967%2005%2000%20-%20May-June/page/n0/mode/1up) | **GENUINE** | Steve Michalak, burned in a landing near Falcon Lake, Manitoba, c.12 noon 20 May 1967 | — |
| MAUMEE (018897) | 1967-07-13 | 1 | APRO 1967-07 | 0 | [scan 1/8](https://archive.org/details/apro-bulletin/APRO%20Bulletin%20-%201967%2007%2000%20-%20July-August/page/n0/mode/1up) | **GENUINE** | Richardson and Quay, collision with an object near Maumee OH, July 1967; Maumee police and State Highway Patrol | Maumee police; Ohio State Highway Patrol |
| ALAMOSA (018946) | 1967-09-09 | 1 | APRO 1967-09 | 0 | [scan 1/14](https://archive.org/details/apro-bulletin/APRO%20Bulletin%20-%201967%2009%2000%20-%20September-October/page/n0/mode/1up) | **GENUINE** | 'Snippy', the Lewis family's Appaloosa, ranch 20 miles NE of Alamosa CO, Sep 1967 | wire press |
| Delphos (000259) | 1971-11-02 | 6 | APRO 1971-11 | 0 | [scan 1/9](https://archive.org/details/apro-bulletin/APRO%20Bulletin%20-%201971%2011%2000%20-%20November-December/page/n0/mode/1up) | **GENUINE** | three-witness landing near Delphos, Kansas, 2 Nov 1971; soil and control samples sent to two geochemists | APRO investigation |
| Goffstown (002589) | 1973-11-04 | 3 | MUFON 1974-09 | 10 | [scan 11/21](https://archive.org/details/MUFON_UFO_Journal_-_Skylook/1974_09/page/n10/mode/1up) | **GENUINE** | 'Goffstown, N.H., the scene of two important humanoid reports in early November, 1973' | — |
| Bradenton (003285) | 1973-12-13 | 3 | MUFON 1974-03 | 3 | [scan 18/21](https://archive.org/details/MUFON_UFO_Journal_-_Skylook/1974_03/page/n17/mode/1up) | **GENUINE** | dated case list: 13 Dec 1973, Bradenton FL, low UFO, car damaged by dropped material | — |
| SAN ARDO (020721) | 1973-12-14 | 1 | MUFON 1975-02 | 14 | [scan 8/25](https://archive.org/details/MUFON_UFO_Journal_-_Skylook/1975_02/page/n7/mode/1up), p.7 | **GENUINE** | investigator credit list: Idabel Epperson, San Ardo CA, 14 Dec 1973 | investigator Idabel Epperson |
| Hampton (001933) | 1974-05-20 | 4 | MUFON 1974-09 | 4 | [scan 11/21](https://archive.org/details/MUFON_UFO_Journal_-_Skylook/1974_09/page/n10/mode/1up) | **GENUINE** | swimmer at Hampton Beach NH, midnight Monday 20 May 1974, landed disc | — |
| North Hudson Park (000968) | 1975-01-12 | 5 | MUFON 1976-03 | 14 | [scan 4/21](https://archive.org/details/MUFON_UFO_Journal_-_Skylook/1976_03/page/n3/mode/1up), p.3 | **GENUINE** | George O'Barski, North Hudson Park, North Bergen NJ, 'January 1975'; holes in the ground | — |
| Annadale (001636) | 1975-02-10 | 4 | MUFON 1975-12 | 10 | [scan 17/21](https://archive.org/details/MUFON_UFO_Journal_-_Skylook/1975_12/page/n16/mode/1up), p.16 | **GENUINE** | dated case list: 10 Feb 1975 19:00, Annadale NY, glowing orange light, thin trees broken and charred | — |
| Peesane (002611) | 1975-05-12 | 3 | MUFON 1975-12 | 7 | [scan 17/21](https://archive.org/details/MUFON_UFO_Journal_-_Skylook/1975_12/page/n16/mode/1up), p.16 | **GENUINE** | dated case list: 12 May 1975 23:30, Peesane, Sask., 5-ft circle | — |
| Medford (004772) | 1975-11-02 | 2 | MUFON 1975-12 | 1 | [scan 18/21](https://archive.org/details/MUFON_UFO_Journal_-_Skylook/1975_12/page/n17/mode/1up), p.17 | **GENUINE** | dated case list: 2 Nov 1975 21:30, Medford MN, orange-red light descending | — |
| KOLSVA (021736) | 1976-11-14 | 1 | MUFON 1977-09 | 10 | [scan 13/21](https://archive.org/details/MUFON_UFO_Journal_-_Skylook/1977_09/page/n12/mode/1up), p.12 | **GENUINE** | about 10 people, Kolsva (central Sweden), 4.15 p.m. 14 Nov 1976 | — |
| Louisville (000486) | 1977-01-27 | 5 | APRO 1977-01 | 0 | [scan 4/6](https://archive.org/details/apro-bulletin/APRO%20Bulletin%20-%201977%2001%2000%20-%20Vol%2025%20No%207/page/n3/mode/1up), p.4 | **GENUINE** | Belmont family sighting near Louisville, 10.30 p.m. 26 Jan 1977, and the Prospect KY abduction (Parrish case) the same night; interviewed 2 Feb 1977 | investigators Burt L. Monroe Jr (Univ. of Louisville), Don Elkins |
| Gaberke (004816) | 1977-02-11 | 2 | MUFON 1977-09 | 7 | [scan 7/21](https://archive.org/details/MUFON_UFO_Journal_-_Skylook/1977_09/page/n6/mode/1up), p.6 | **GENUINE** | Slavka Gorsek, 26, Gaberke near Sostanj, 8.40 p.m. Feb 1977, landing traces | UFO section of the SOLT Union, Ljubljana |
| UITENHAGE (022277) | 1978-10-02 | 1 | MUFON 1978-10 | 0 | [scan 6/21](https://archive.org/details/MUFON_UFO_Journal_-_Skylook/1978_10/page/n5/mode/1up), p.5 | **GENUINE** | humanoids in the Groendal Reserve near Uitenhage; investigator arrived 25 Oct 1978 | Port Elizabeth Week-End Post; Uitenhage police |
| Jenkins (001703) | 1978-10-08 | 4 | IUR 1978-12 | 2 | [scan 11/16](https://archive.org/details/iur-vol.-31-no.-4/Volume%203%2C%20number%2012%20_December%201978/page/n10/mode/1up), p.11 | **GENUINE** | CUFOS case 3-22-119, 7 a.m. 8 Oct 1978, Marlett Sturgell farm, Jenkins MO, six witnesses | CUFOS investigation |
| Torriglia (000989) | 1978-12-06 | 4 | MUFON 1980-11 | 23 | [scan 15/20](https://archive.org/details/MUFON_UFO_Journal_-_Skylook/1980_11/page/n14/mode/1up), p.14 | **GENUINE** | Zanfretta abduction, Torriglia, 6 Dec 1978; regression 23 Dec | Massimo Greco |
| East Texas (001075) | 1980-08-21 | 5 | MUFON 1982-01 | 17 | [scan 4/21](https://archive.org/details/MUFON_UFO_Journal_-_Skylook/1982_01/page/n3/mode/1up) | **GENUINE** | 'Megan Elliott' (pseudonym), night drive in East Texas, 21 Aug 1980, regression hypnosis | MUFON investigators Jennie Willis, Jean Fuller; Lew Willis |
| Rosedale (000270) | 1980-09-30 | 6 | IUR 1981-07 | 10 | [scan 6/6](https://archive.org/details/iur-vol.-31-no.-4/Frontiers%20of%20Science%203_5%20_July_August%201981/page/n5/mode/1up), p.17 | **GENUINE** | CE-II, 1 a.m. 30 Sep 1980, Rosedale, Victoria (Australia), farmhand-caretaker, 45 minutes | foreign investigation reported to CUFOS |
| Morenci (000494) | 1980-10-23 | 6 | APRO 1981-07 | 9 | [scan 2/10](https://archive.org/details/apro-bulletin/APRO%20Bulletin%20-%201981%2007%2000%20-%20Vol%2029%20No%207/page/n1/mode/1up) | **GENUINE** | mass sighting, Morenci AZ, evening of 23 Oct 1980 | — |
| Alice (001964) | 1981-06-12 | 4 | MUFON 1982-01 | 7 | [scan 9/21](https://archive.org/details/MUFON_UFO_Journal_-_Skylook/1982_01/page/n8/mode/1up), p.8 | **GENUINE** | Robert Gomez, vacuum truck driver, FR 665 toward Alice TX, 12 Jun 1981, vehicle effects | Mr Hill's investigation reports to MUFON |
| Romeoville (003493) | 1982-06-15 | 3 | MUFON 1982-11 | 5 | [scan 16/25](https://archive.org/details/MUFON_UFO_Journal_-_Skylook/1982_11/page/n15/mode/1up), p.13 | **GENUINE** | two men on Route 53 near Romeoville IL, c.9.30 p.m. 15 Jun 1982 | — |
| BOTUCATU (022935) | 1982-11-29 | 1 | APRO 1983-11 | 12 | [scan 2/8](https://archive.org/details/apro-bulletin/APRO%20Bulletin%20-%201983%2011%2000%20-%20Vol%2031%20No%2010/page/n1/mode/1up) | **GENUINE** | Joao Valerio da Silva, Botucatu SP, c.1.50 a.m. 29 Nov 1982 | reporter Dr Luciano Stancka e Silva |
| WINIFREDA (022981) | 1983-08-07 | 1 | APRO 1984-05 | 9 | [scan 8/8](https://archive.org/details/apro-bulletin/APRO%20Bulletin%20-%201984%2005%2000%20-%20Vol%2032%20No%203/page/n7/mode/1up), p.8 | **GENUINE** | Julio Platner, farm worker, Winifreda (Argentina), 7 Aug 1983, possible abduction | La Reforma (Buenos Aires) |
| CENTERVILLE (023888) | 1991-06-08 | 1 | MUFON 1993-02 | 20 | [scan 18/25](https://archive.org/details/MUFON_UFO_Journal_-_Skylook/1993_02/page/n17/mode/1up) | **GENUINE** | delivery truck driver's backyard abduction claim, Centerville IN, night of 8 Jun 1991 | investigator Don Worley; law enforcement |
| DUNDEE (007418) | 1992-03-20 | 2 | MUFON 1993-01 | 10 | [scan 17/25](https://archive.org/details/MUFON_UFO_Journal_-_Skylook/1993_01/page/n16/mode/1up) | **GENUINE** | dark circle on pasture ice, horse farm near Dundee OH, 7.30 a.m. 20 Mar 1992 (MUFON log 921203E) | investigators Ted Spickler, Greg Knight; sheriff |
| RACHEL (024546) | 1994-05-19 | 1 | MUFON 1995-01 | 8 | [scan 18/26](https://archive.org/details/MUFON_UFO_Journal_-_Skylook/1995_01/page/n17/mode/1up), p.16 | **GENUINE** | two witnesses on SR 375, Rachel NV, 19 May 1994 (MUFON log 941110B) | MUFON field investigator Cinde Costello |
| Charlton (001520) | 1963-07-16 | 4 | APRO 1964-03 | 8 | [scan 1/6](https://archive.org/details/apro-bulletin/APRO%20Bulletin%20-%201964%2003%2000%20-%20March/page/n0/mode/1up) | **GENUINE_DAY** | farmer Roy Blanchard's crater at Charlton; APRO gives 20 Jul 1963 and 'Dorset', the catalogue 16 Jul and Wiltshire | world press coverage |
| Caracas (000470) | 1967-08-03 | 6 | APRO 1967-09 | 1 | [scan 12/14](https://archive.org/details/apro-bulletin/APRO%20Bulletin%20-%201967%2009%2000%20-%20September-October/page/n11/mode/1up), p.12 | **GENUINE_DAY** | Dr Luis Sanchez Vega, Caracas, visited by a small being on 7 Aug 1967; catalogue says 3 Aug | Venezuelan press ('leaked out to the press') |
| Voronezh (007289) | 1989-09-21 | 2 | MUFON 1989-11 | 2 | [scan 21/33](https://archive.org/details/MUFON_UFO_Journal_-_Skylook/1989_11/page/n20/mode/1up), p.20 | **GENUINE_DAY** | Voronezh city park landing; the issue gives 6.30 p.m. 27 Sep 1989, the catalogue 21 Sep | TASS releases of 9-10 Oct 1989; Sovetskaya Kultura |
| Bahia Blanca (001513) | 1962-05-12 | 4 | APRO 1962-11 | 6 | [scan 5/6](https://archive.org/details/apro-bulletin/APRO%20Bulletin%20-%201962%2011%2001%20-%20November/page/n4/mode/1up), p.5 | **PLAUSIBLE** | APRO reports an Argentine wave of 12-25 May 1962 incl. Bahia Blanca (Miguel Thome's photos); the catalogue's Jacinto Arauz trace and vegetation analysis are not in the issue | Argentine Navy and military aviation enquiries |
| PACIENCIA (021960) | 1977-09-15 | 1 | MUFON 1978-07 | 10 | [scan 19/21](https://archive.org/details/MUFON_UFO_Journal_-_Skylook/1978_07/page/n18/mode/1up), p.18 | **DATE_CONFLICT** | the Paciencia (Brazil) abduction the issue names is dated 30 Sep 1977 (Case 54, probably La Rubia); catalogue date 15 Sep | — |
| London (000970) | 1975-07-06 | 5 | MUFON 1976-02 | 7 | [scan 18/21](https://archive.org/details/MUFON_UFO_Journal_-_Skylook/1976_02/page/n17/mode/1up), p.17 | **COINCIDENCE** | the catalogue's London is London, Ontario; the hit is a BUFORA conference at the University of London (UK) | — |

## Appendix B. New roots from corpus B, read by eye (generated)

| event | date | cats | earliest issue | lag (mo) | page | verdict | what the issue says | source it names |
|---|---|---|---|---|---|---|---|---|
| Brush Creek (001805) | 1953-06-20 | 4 | Space_Review 1953-10 | 4 | [scan 6/8](https://archive.org/details/Space_Review_Volume_2_number_4_1953_10/page/n5/mode/1up), p.6 | **GENUINE** | titanium miners John Q. Blade and John Van Allen, Brush Creek CA, 20 Jun 1953 | local sheriff's office |
| Poncey-sur-l’Ignon (000836) | 1954-10-04 | 5 | Ouranos 1955-02 | 4 | [scan 10/15](https://archive.org/details/Ouranos_No_14_1er_trim_1955/page/n9/mode/1up) | **GENUINE** | Mme Fourneret, Poncey-sur-l'Ignon (Côte d'Or), 4 Oct 1954, 8 p.m., landing traces | investigator Charles Garreau (CIEO) |
| Wardle (004437) | 1957-02-15 | 2 | Flying_Saucers 1957-04 | 2 | [scan 11/36](https://archive.org/details/Flying_Saucers_Vol_04_No_04_1957_04-06/page/n10/mode/1up) | **GENUINE** | Wardle, Friday 15 Feb 1957 10 p.m., object near Birch Hill | Rochdale Observer 23 Feb 1957 |
| Dante (002435) | 1957-11-06 | 3 | Space_Probe 1958-01 | 2 | [scan 11/14](https://archive.org/details/Space_Probe_Vol_05_No_3-4_1958_01-06/page/n10/mode/1up) | **GENUINE** | Everett Clark, 12, Dante TN pasture, dawn 6 Nov 1957, 'imprint' found | Knoxville News-Sentinel 6 Nov 1957 (Carson Brewer) |
| HUBBARD (003919) | 1964-05-18 | 2 | NJAAP_Bulletin 1964-07 | 2 | [scan 21/28](https://archive.org/details/NJAAP_Bulletin_1964_07_Vol_2_No_4/page/n20/mode/1up) | **GENUINE** | NJAAP Bulletin Jul 1964 (Vol 2 No 4): 18 May 1964 shortly after 7:30 a.m., Michael Bizon, 10, Hubbard, Oregon, square bright metal object on legs in the family wheat field (run 6 re-dated BUFORA Journal 1/1 later, so this issue is now the earliest) | reporter Dana Lothian (press) |
| Fishersville (000132) | 1964-12-21 | 7 | Flying_Saucer_News 1965-08 | 8 | [scan 11/25](https://archive.org/details/Flying_Saucer_News_1965_08_August/page/n10/mode/1up) | **GENUINE** | Horace Burns, Fishersville VA, 21 Dec 1964; Dr E.G. Gehman measured radioactivity 30 Dec 1964 | Roanoke World News 14 Jan 1965; WOBJ-TV 14 Jan 1965 |
| Hilliard (000916) | 1967-02-05 | 5 | UFO_Nyt 1967-09 | 7 | [scan 26/48](https://archive.org/details/UFO_Nyt_No_5_september-oktober_1967/page/n25/mode/1up) | **GENUINE** | Hilliard, Ohio, evening of 5 Feb 1967, landed egg-shaped craft and beings | NICAP (under investigation); newspaper reports |
| Cussac (000929) | 1967-08-29 | 5 | FSR 1968-12 (approx) | 16 | [scan 8/40](https://archive.org/details/the-flying-saucer-review-ultimate-collection/84.FSR/page/n7/mode/1up) | **GENUINE** | François and Anne-Marie Delpeuch, Cussac, 10.30 a.m. 29 Aug 1967 | Phénomènes Spatiaux June 1968 (Mesnard & Pavy) |
| Ashland (000046) | 1967-12-03 | 9 | FSR 1968-07 | 7 | [scan 19/40](https://archive.org/details/the-flying-saucer-review-ultimate-collection/80.FSR/page/n18/mode/1up), p.18 | **GENUINE** | Police Officer Schirmer, Ashland NE, 2.30 a.m. 3 Dec 1967; hypnotised by the Colorado Project | NICAP UFO Investigator, March 1968 |
| La Plaine des Cafres (000474) | 1968-07-31 | 6 | FSR 1969-01 | 6 | [scan 9/36](https://archive.org/details/the-flying-saucer-review-ultimate-collection/85.FSR/page/n8/mode/1up), p.8 | **GENUINE** | Luce Fontaine, Plaine des Cafres, 31 Jul 1968, 9 a.m. | LDLN Nov 1968 (FSR says it translates it) |
| Lins (000253) | 1968-08-27 | 6 | FSR 1969-01 | 5 | [scan 7/36](https://archive.org/details/the-flying-saucer-review-ultimate-collection/85.FSR/page/n6/mode/1up), p.6 | **GENUINE** | landing 27 Aug 1968 at the Clemente Ferreira sanatorium near Lins, SP | — |
| Jabreilles-les-Bordes (001607) | 1970-07-25 | 4 | LDLN 1971-08 | 13 | [scan 6/17](https://archive.org/details/LDLN_No_113/page/n5/mode/1up) | **GENUINE** | landing near Jabreilles-les-Bordes, 'fin juillet 1970'; enquiry 21 Mar 1971 | investigators Caille, J. Gorce, J.F. Gorce (Cercle LDLN Riom-Clermont) |
| PORTNEUF (019780) | 1970-08-28 | 1 | Phenomenes_Inconnus 1972-08 | 24 | [scan 17/20](https://archive.org/details/Phenomenes_Inconnus_Nouvelle_Serie_No_03_3e_trim_1972_CFRU_FSU/page/n16/mode/1up) | **GENUINE** | two girls, Portneuf county (Québec), night of 27-28 Aug 1970, landing | correspondent C. Mac Duff |
| NEWBURY (019827) | 1970-12-07 | 1 | BUFORA_Journal 1972-04 | 16 | [scan 29/40](https://archive.org/details/BUFORA_Journal_Volume_03_No_06_Spring_1972/page/n28/mode/1up) | **GENUINE** | Newbury, morning of 7 Dec 1970, 20-ft grey disc in a field | Newbury Weekly News, 19 Aug [1971] |
| Saapunki (004699) | 1971-01-03 | 2 | FSR 1971-03 | 2 | [scan 3/36](https://archive.org/details/the-flying-saucer-review-ultimate-collection/98.FSR/page/n2/mode/1up) | **GENUINE** | Saapunki (Finland) landing; news broke 6 Jan 1971 | Helsingin Sanomat ('Oulu (HS)') |
| Dannes (003238) | 1971-05-30 | 3 | LDLN_Contact_Lecteurs 1972-06 (approx) | 13 | [scan 2/11](https://archive.org/details/LDLN_Contact_Lecteurs_1972_001/page/n1/mode/1up) | **GENUINE** | Mme X, Dannes (Pas-de-Calais), Whit Sunday 30 May 1971 14:05 | investigator R. Bazin (CEPS) |
| LONGUEVILLE (019993) | 1972-01-25 | 1 | LDLN 1973-03 | 14 | [scan 10/15](https://archive.org/details/LDLN_No_123/page/n9/mode/1up) | **GENUINE** | La Longueville (Nord), Tuesday 25 Jan 1972 c.22:45 | LDLN investigators |
| BURZACO (020156) | 1972-10-04 | 1 | misc 1973-03 | 5 | [scan 1/4](https://archive.org/details/Notiziario_UFO_1973_03_No_51/page/n0/mode/1up), p.1 | **GENUINE** | Gilberto Gregorio Coccioli, Burzaco (Buenos Aires), 4-10-72; interview taped 14-10-1972 | Servicio Argentino de Investigaciones Extraterrestres (SAIE), taped interview 14 Oct 1972 |
| COLWOOD (020157) | 1972-10-05 | 1 | UFO_Research_Newsletter 1973-02 | 4 | [scan 4/8](https://archive.org/details/UFO_Research_Newsletter_1973_02_03_Vol_02_No_11/page/n3/mode/1up) | **GENUINE** | Mrs R. Rennie, Colwood BC, early morning 5 Oct 1972 | — |
| OUTREAU (020443) | 1973-09-10 | 1 | Ouranos 1973-11 | 2 | [scan 17/28](https://archive.org/details/Ouranos_Nouvelle_Serie_no_09_4e_trim_1973/page/n16/mode/1up) | **GENUINE** | Ouranos NS 9 (Q4 1973): Hanocq family, Outreau, 10 Sep 1973 c.21:15, red-orange ball with 4-5 'wings', investigated 27 Sep 1973; LDLN 133 (Mar 1974) has the Gosselin family, 20:45, same night | C.F.R.U. de Lille investigator (F. De Vetter) |
| SALVETAT (020682) | 1973-11-28 | 1 | LDLN 1974-07 (approx) | 8 | [scan 8/17](https://archive.org/details/LDLN_No_136/page/n7/mode/1up) | **GENUINE** | Daniel Botton, Salvetat; source says 'fin novembre 1973, date exacte imprécise': the catalogue's exact day is not in the primary | investigator Roger Gayral |
| PODVINJE (020727) | 1973-12-20 | 1 | LDLN 1974-06 (approx) | 6 | [scan 13/15](https://archive.org/details/LDLN_No_135/page/n12/mode/1up) | **GENUINE** | pupil Zoran Tomac near Podvinje (Slavonia), Thursday [20 Dec 1973?] 15:30 | Vecernji List 24-12-1973 p.3 |
| VALDEHIJADEROS (020892) | 1974-03-22 | 1 | misc 1974-06 | 3 | [scan 7/8](https://archive.org/details/1974_June_Research_Bulletin_Vol.5_No.1/page/n6/mode/1up) | **GENUINE** | Maximiliano Iglesias, 21, near Valdehijaderos (Spain), landed plate, two beings; source says 'no exact date' | APRO Bulletin Mar-Apr 1974 v22 n5; El Correo |
| Laulne (001936) | 1975-01-05 | 4 | UFO_Informations 1975-03 | 2 | [scan 10/42](https://archive.org/details/UFO_Informations_No_07_mars-avril_1975/page/n9/mode/1up) | **GENUINE** | Laulne (Manche), January 1975, boy sees landed saucer on 3 legs | Midi Libre (press) |
| LA REUNION (000263) | 1975-02-14 | 5 | LDLN 1975-05 | 3 | [scan 14/15](https://archive.org/details/LDLN_No_145/page/n13/mode/1up) | **GENUINE** | Antoine Séverin, 21, Île de la Réunion, 14 Feb 1975 13:00 | press, condensed by I. Tahon |
| ANTIOCH (021239) | 1975-03-27 | 1 | UFO_Research_Newsletter 1975-08 | 5 | [scan 6/8](https://archive.org/details/UFO_Research_Newsletter_1975_08_09_Vol_04_No_07/page/n5/mode/1up) | **GENUINE** | Antioch CA, 27 Mar 1975, depression in field, tree limbs missing | Antioch Daily Ledger 29 Mar 1975 (Ben Reed) |
| SAN LUIS (022243) | 1978-08-30 | 1 | UFO_Newsclipping_Service 1978-11 | 3 | [scan 16/20](https://archive.org/details/UFO_Newsclipping_Service_1978_11_no_112/page/n15/mode/1up) | **GENUINE** | San Luis, Argentina, Aug 30 (OCR '76' in a 1978 clipping); rally drivers' sighting | Crónica (Buenos Aires) 27 Sep 1978 |
| Torrita di Siena (001697) | 1978-09-17 | 4 | misc 1979-05 | 8 | [scan 6/25](https://archive.org/details/Notiziario_UFO_1979_05_Vol_2_No_5/page/n5/mode/1up) | **GENUINE** | 17 Sep 1978 c.21h, barber's car stopped at Torrita di Siena, two small beings | Notiziario UFO Dec 1978 / Jan 1979 |
| Dechmont Woods (001716) | 1979-11-09 | 3 | FSR 1979-12 | 1 | [scan 4/36](https://archive.org/details/the-flying-saucer-review-ultimate-collection/145.FSR/page/n3/mode/1up) | **GENUINE** | Robert Taylor, Dechmont Woods, Friday 9 Nov 1979 | Livingston police / FSR investigators |
| Lake Navsjon (001959) | 1980-07-05 | 3 | misc 1982-06 (approx) | 23 | [scan 3/16](https://archive.org/details/AFU_1982_25/page/n2/mode/1up) | **GENUINE** | Case 36, 5 Jul 1980 23:50, Lake Navsjön near Navekvarn, three anglers | UFO-Nyköping investigation |
| Trans-en-Provence (000271) | 1981-01-08 | 7 | LDLN 1981-09 | 8 | [scan 6/19](https://archive.org/details/LDLN_No_207/page/n5/mode/1up) | **GENUINE** | Enquête de M. Julien, délégué régional; Thursday 8 Jan 1981 c.17h; witness M. Nicolai; gendarmerie Draguignan sampled, samples to GEPAN | LDLN investigator M. Julien; gendarmerie |
| CHAMA (024174) | 1992-11-24 | 1 | UFO_Newsclipping_Service 1993-03 | 4 | [scan 20/20](https://archive.org/details/UFO_Newsclipping_Service_1993_03_no_284/page/n19/mode/1up) | **GENUINE** | rancher Manuel Sanchez, Chama CO, pregnant cow found mutilated, 24 Nov 1992 | Valley Courier 25 Nov 1992; Costilla County Sheriff |
| RUNCORN (024844) | 1995-02-27 | 1 | FSR 1995-04 (approx) | 2 | [scan 11/28](https://archive.org/details/the-flying-saucer-review-ultimate-collection/210.FSR/page/n10/mode/1up) | **GENUINE** | Karen Conlon, 31, Runcorn, evening of Monday 27 Feb 1995: machine descended and sucked up water from the Mersey | The World (Widnes newspaper) 2 Mar 1995; Runcorn/Widnes Weekly News Mar 1995 |
| Torriente (007664) | 1995-10-15 | 2 | Arkiv_X 1996-06 (approx) | 8 | [scan 4/27](https://archive.org/details/Arkiv_X_1996_4/page/n3/mode/1up) | **GENUINE** | Adolfo Zerate, 74, Torriente (Cuba), Sunday 15 Oct 1995 21:30, landing and beings | Cuban government statement; CNN |
| DIAMANTINA (018091) | 1962-08-19 | 1 | UFO_Nyt_Januar 1963-01 | 5 | [scan 4/24](https://archive.org/details/UFO_Nyt_Januar_1963/page/n3/mode/1up) | **GENUINE_DAY** | Diamantina: 12-year-old son witnessed his father taken by a saucer; UFO Nyt gives 12 Aug 1962, catalogue 19 Aug | Walter Buhler (Brazil); police lieutenant's telegram |
| Montreal (001653) | 1977-01-06 | 4 | UFO_Research_Newsletter 1977-04 | 3 | [scan 2/8](https://archive.org/details/UFO_Research_Newsletter_1977_04_05_Vol_05_No_05/page/n1/mode/1up) | **GENUINE_DAY** | Mrs Florida Malboeuf, Montreal, evening of 5 Jan 1977, 15-ft circle of melted snow on a roof; catalogue says 6 Jan | Montreal Sunday Express 9 Jan 1977 |
| ALMONASTER LA REAL (021925) | 1977-08-03 | 1 | LDLN 1978-05 (approx) | 9 | [scan 15/19](https://archive.org/details/LDLN_No_174/page/n14/mode/1up) | **PLAUSIBLE** | 'Etres étranges à Almonaster la Réal (Espagne)'; press note of 10 Aug 1977; event day not checked | Spanish press 10 Aug 1977; radio 'No estamos solos' 14 Aug 1977 |
| FREMONT (022133) | 1978-03-31 | 1 | UFO_Newsclipping_Service 1978-05 | 2 | [scan 12/20](https://archive.org/details/UFO_Newsclipping_Service_1978_05_no_106/page/n11/mode/1up) | **PLAUSIBLE** | mysterious pit at the Sherlock residence, Fremont NY; OCR gives 'March .11' (catalogue 31 Mar) | Post-Standard (Syracuse) 10 Apr 1978 |
| LOGAN (024382) | 1993-08-26 | 1 | UFO_Newsclipping_Service 1994-02 | 6 | [scan 17/20](https://archive.org/details/UFO_Newsclipping_Service_1994_02_no_295/page/n16/mode/1up) | **PLAUSIBLE** | heifer mutilated 'in August' near Mount Sterling, Cache County (Logan) | Herald Journal (Logan UT) 15 Nov 1993 |
| Dorchester (000459) | 1966-04-23 | 5 | FSR 1966-07 | 3 | [scan 34/36](https://archive.org/details/the-flying-saucer-review-ultimate-collection/68.FSR/page/n33/mode/1up) | **DATE_CONFLICT** | FSR reprints the Boston Record American of 13 Apr 1966: Dorchester UFO over a school 'last night' = 12 Apr 1966; catalogue date is 23 Apr | Record American (Boston) 13 Apr 1966 |
| GOSSELIES (020945) | 1974-04-24 | 1 | Inforespace 1975-06 (approx) | 14 | [scan 33/52](https://archive.org/details/Inforespace_No_21_1975/page/n32/mode/1up) | **DATE_CONFLICT** | Inforespace 21 tabulates the Charleroi-area wave of 20-21 Apr 1974 incl. Gosselies; catalogue date 24 Apr | — |
| Bridlington (004811) | 1977-01-21 | 2 | Awareness 1977-07 | 6 | [scan 20/23](https://archive.org/details/Awareness_1977_Vol_06_No_2_Summer/page/n19/mode/1up) | **DATE_CONFLICT** | Awareness: 27 Jan 1977 16.45, Bridlington woodyard, machinery failed, watches stopped; catalogue date 21 Jan | Northern UFO News 35-36 (1977) pp.8-9 |
| EXETER (018489) | 1965-10-21 | 1 | FSR 1966-01 | 3 | [scan 4/36](https://archive.org/details/the-flying-saucer-review-ultimate-collection/67.FSR/page/n3/mode/1up), p.3 | **COINCIDENCE** | FSR's Exeter is the 3 Sep 1965 New Hampshire case; the month hit is a Sunday Telegraph date (3 Oct 1965) | — |
| SOUTHAMPTON (018700) | 1966-10-23 | 1 | FSR 1967-01 | 3 | [scan 34/36](https://archive.org/details/the-flying-saucer-review-ultimate-collection/73.FSR/page/n33/mode/1up) | **COINCIDENCE** | back-numbers advert: 'Saucers over Southampton', FSR Jan/Feb 1964 | — |
| YORK (020132) | 1972-08-27 | 1 | UFO_Research_Newsletter 1972-12 | 4 | [scan 6/8](https://archive.org/details/UFO_Research_Newsletter_1972_12_1973_01_Vol_02_No_09/page/n5/mode/1up) | **COINCIDENCE** | 'York' matched 'State University of New York at Albany' | — |
| ANDERSON (020189) | 1972-11-13 | 1 | UFO_Research_Newsletter 1973-02 | 3 | [scan 8/8](https://archive.org/details/UFO_Research_Newsletter_1973_02_03_Vol_02_No_11/page/n7/mode/1up) | **COINCIDENCE** | 'Anderson' is witness John A. Anderson, Superior MT, 19 Nov 1972 | — |
| UDEN (020645) | 1973-11-10 | 1 | UFO_Nyt 1974-05 | 6 | [scan 28/36](https://archive.org/details/UFO_Nyt_No_3_maj-juni_1974/page/n27/mode/1up) | **COINCIDENCE** | 'Uden' matched the Danish word 'uden' (without) | — |
| Colorado (000017) | 1975-09-11 | 5 | UFO_Newsclipping_Service 1975-11 | 2 | [scan 8/20](https://archive.org/details/UFO_Newsclipping_Service_1975_11_no_79/page/n7/mode/1up) | **COINCIDENCE** | token is the state 'Colorado'; hit is an Aspen, Colorado Times dateline of 25 Sep 1975 about Oil City PA | — |
| Union (000966) | 1975-10-30 | 3 | Ouranos 1976-06 (approx) | 8 | [scan 6/21](https://archive.org/details/Ouranos_Nouvelle_Serie_no_16_1976_Scan_CEPS_mq_p_2_3_4_de_couv/page/n5/mode/1up) | **COINCIDENCE** | token 'Union' matched 'l'Union des Groupements...' | — |
| DAYTON (022291) | 1978-10-21 | 1 | Ufologia 1979-09 | 11 | [scan 24/40](https://archive.org/details/Ufologia_No_05_set-ott_1979/page/n23/mode/1up) | **COINCIDENCE** | 'Dayton' is the 1978 MUFON Symposium city | — |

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
