# Mining the PURSUE documents and videos

*Project Omega, Tasks 1.4, 1.5, 3.1, 3.2. Built 2026-11-26/27 on UFOAI branch
`claude/project-thread-5v31nv` (from session 6 tip `a33885b`). Code: `omega/pursue_mine/`.
Nothing here tries to recover redacted content. Redactions are counted and measured, never filled in.*

## Bottom line

1. **The archive.org items are real and complete.** `pursue-uap-documents-2026` holds 338 PDFs and
   30 images (5.4 GB, Releases 01–08). `pursue-uap-videos-2026` holds 152 MP4s (15.6 GB, 13.3 hours).
   All 152 videos were downloaded and pass their SHA-1 checks. These are a third-party upload
   (October 2026), not war.gov itself, but every file carries the hash of the official bundle file.
2. **What is withheld is recent operational detail, not old UFO material.** Of the 2,162 printed
   withholding codes in the corpus, 1,955 (90%) sit in one topic: the 2020s CENTCOM ISR mission
   reports. They carry 51.7 codes per 1,000 words. Every other topic carries 4.3 or fewer. By decade,
   2020s documents run 37 codes per 1,000 words, and every earlier decade runs 0.22 or fewer.
3. **About a third of PURSUE (by words) was already public.** A shingle-matching test against
   1,422 earlier agency releases (CIA reading room, FBI Vault, DIA, NSA, AARO and others) finds 56 of
   286 text-bearing documents with 20% or more of their text already released. That is 34% of the
   words. It is mostly the 37 AAWSAP DIRDs (DIA, 2022), the FBI flying-saucer file 62-HQ-83894
   (Vault), six 1952 CIA memos (CREST), and the Reid letter and DIA AATIP memo (AARO's Kona Blue
   release, 2024). The controls behave: DIRDs match at a median of 0.89, and the 2020s mission
   reports at 0.01.
4. **The NRO is absent.** No PURSUE document comes from the NRO or even names it. AARO, ODNI,
   Congress, CIA and NSA material mentions the NRO in 3 to 8 documents each. archive.org has no NRO
   UFO collection. That is a real gap in the release. It is not evidence of what the NRO holds.
5. **The videos cannot support speed or acceleration claims as released.** 99 of 152 clips are ISR
   pod video with static black boxes over a median 10% of the frame (up to 37%). The boxes sit where
   pod displays put their telemetry. None of the 152 files carries a metadata track (each has exactly
   one H.264 video and one AAC audio stream, so any MISB KLV telemetry was stripped). Without field
   of view and range, an image rate fixes neither angular rate nor speed. The GoFast case shows what
   that costs. With its HUD readable, the object is at 13,100 ft and slow (AARO: 2 to 41 m/s). The
   ocean still streams past at 0.85 frame-widths per second, which reads as "fast and low" without
   the HUD.
6. **The tracking noise floor alone can fake multi-g "manoeuvres".** On real PURSUE frames, a
   straight-line synthetic target shows a 90th-percentile false peak of 55 px/s². At 10 km and a 1°
   field of view, that is about 15 m/s², or 1.5 g, from jitter alone.

## 1. What exists

| item | content | size | notes |
|---|---|---|---|
| `pursue-uap-documents-2026` | 338 PDFs (275 text PDFs, 23 image-only) + 30 JPG/PNG, Releases 01–08 | 5.4 GB | archive.org OCR exists for 298; Releases 07/08 OCR'd in session 4 |
| `pursue-uap-videos-2026` | 152 MP4 (Releases 01–06, 08) | 15.6 GB, 13.3 h | all 152 fetched, SHA-1 verified |

The owner's earlier figure of 15 GB and 372 files for the documents item counted the videos'
size and the item's metadata files. The real document count is 338 PDFs plus 30 images.

Text for all 338 PDFs came from material already in the vault: archive.org OCR (280), the session-4
tesseract OCR of Releases 07/08 (40), and the image-only OCR (18). No PDF had to be downloaded again.

## 2. Documents

### 2.1 Topic model

Method: TF-IDF on ~1,200-word chunks (1,044 chunks from the 263 documents with usable OCR), then
NMF. k was chosen as the finest value that is seed-stable (mean matched top-15 Jaccard ≥ 0.85 across
four random starts): **k = 14, stability 0.87**. 75 documents are not modelled (OCR quality under
0.55, or fewer than 80 words; mostly images and image-only scans).

| topic | docs | what it is (top terms) |
|---|---|---|
| 11 | 54 | witness sighting narratives (object, saw, lights, appeared, sky, red, feet) |
| 13 | 41 | 1947–57 Air Force / AMC intelligence reports |
| 3 | 30 | **2020s CENTCOM ISR mission reports** (gentext, callsign, DTG, tasking) |
| 0 | 26 | FBI flying-saucer correspondence (62-HQ-83894) |
| 1 | 24 | AAWSAP DIRDs, engineering (fusion, beams, materials) |
| 7 | 23 | BAASS / AAWSAP programme and policy (D172 ten-month report, D175, Blue Book reviews) |
| 2 | 17 | NASA Gemini/Apollo crew debriefings |
| 10 | 14 | AAWSAP DIRDs, exotic physics (vacuum, Casimir, negative energy) |
| 5 | 12 | Cold War intelligence (CIA OXCART history, OSI 1952 briefing, ghost rockets) |
| 12 | 9 | Range Fouler debriefs |
| 4 | 6 | personnel records and AAWSAP contract modifications |
| 6 | 4 | 1940s RESTRICTED-era sighting questionnaires |
| 8 | 2 | missile launch reports (Atlas/Titan era) |
| 9 | 1 | D180 personnel record (Col. Howard McCoy) |

### 2.2 Classification and withholding density

Counted only what is printed: banner and portion markings (TOP SECRET, SECRET, CONFIDENTIAL,
RESTRICTED, NOFORN, REL TO/FVEY, portion marks), FOIA exemption citations `(b)(n)`, and E.O. 13526
codes (1.4(a–h), 3.3/3.5). Redaction boxes on page images are not in OCR text, so this measures
cited withholding, not blacked-out area (session 6 measured that separately).

| topic | docs | kwords | withholding codes / 1k words | classification marks / 1k words |
|---|---|---|---|---|
| 3 · 2020s mission reports | 30 | 37.8 | **51.69** | **7.72** |
| 12 · Range Fouler debriefs | 9 | 4.6 | 4.33 | 0.00 |
| 4 · personnel / contract | 6 | 222.0 | 0.17 | 0.08 |
| 11 · witness narratives | 54 | 283.2 | 0.10 | 0.10 |
| 0 · FBI correspondence | 26 | 497.3 | 0.05 | 0.08 |
| 7 · BAASS / AAWSAP | 23 | 328.7 | 0.05 | 0.09 |
| 13 · 1947–57 USAF | 41 | 125.3 | 0.02 | 0.25 |
| 5 · Cold War intel | 12 | 123.6 | 0.00 | 0.23 |
| 1, 10 · DIRDs | 38 | 505.9 | ≤0.01 | ≤0.05 |

Topic 3 alone carries (b)(1) ×450, (b)(6) ×339, (b)(3) ×55, E.O. 1.4(a) ×846, 3.3/3.5 ×264, NOFORN
×104 and REL TO/FVEY ×376. Read plainly: what is held back is who flew, from where, with what callsign
and sensor, on 2020–2025 missions. The older documents keep their original banners (TOP SECRET
appears in 12 documents dated 1947–2009, none of them 2020s mission reports) but were released with
almost no withholding codes.

By decade in the file name: 1940s through 2010s run 0.00 to 0.22 codes per 1,000 words. The 2020s
run 37.46.

### 2.3 Outlier documents

LOF on 60-dimension SVD document vectors. Raw LOF is strongly length-biased (Spearman −0.50 against
log word count: short documents look odd). So the ranking below is the residual after regressing log
LOF on log length.

| rank | document | words | why it stands out |
|---|---|---|---|
| 1 | FBI-UAP-D011 DFBI correspondence referral 1949 | 489 | nearest neighbour similarity only 0.25 |
| 2–3 | FBI 62-HQ-83894 Serials 220, 403 | 1.3k, 0.7k | isolated serials inside the main FBI file |
| 4 | FBI-UAP-D014 correspondence 1967–74 | 733 | late FBI correspondence |
| 5, 7 | FBI 100-DE-26505 and 100-DE-18221 Serial 844 | 1.3k, 0.2k | Denver "100" (security) case files, not the saucer file |
| 8 | CIA-UAP-D029 diary entry on flying saucers 1952 | 897 | |
| 9 | RG331 German armament documents 1944–45 | 3.5k | WWII foreign-technology file |
| 11 | CIA-UAP-014 British activity in UFOs | 568 | |

The honest read: the most isolated documents are small FBI and CIA administrative items. The two
Denver "100-" security files are the most interesting of them, because 100-series files are domestic
security cases, not UFO correspondence. They are worth a manual read. No document is isolated because
of anomalous technical content.

### 2.4 Entity graph

spaCy NER over the 277 documents with usable OCR. 42,675 raw entities, 2,835 kept (in ≥2 documents
from ≥2 different series, so one long file cannot make a hub). 2,662 nodes, 200,380 edges, 9 Louvain
communities, modularity 0.19. The hubs are generic (United States, Washington, Air Force, California),
and the communities mostly mirror the collections (FBI file, NASA debriefings, 1940s–50s USAF).
**As a discovery tool this graph is weak.** The codename cross-reference is more useful:

| codename (tier) | documents | where |
|---|---|---|
| AARO (official) | 38 | 2020s mission reports |
| Blue Book (official) | 22 | FBI file, NASA RG255, D092 |
| BAASS (contractor) | 16 | AAWSAP contract and reports |
| Aurora (alleged) | 12 | 9 are the natural aurora (Gemini debriefings, sky-watch programmes), 1 is the AURORA II satellite in a 1991 launch list (D48), 2 mention the rumoured Aurora aircraft as "alleged" (D148 DIRD, D172 clippings). No programme document |
| Condign, Grill Flame, Center Lane, Sun Streak, Star Gate, Robertson panel | 1 each | all only in **D172**, the BAASS ten-month report |
| TR-3B (alleged) | 1 | D173 BAASS monthly report, Nov 2009 |
| AATIP (official) | 1 | D183, Reid's June 2009 letter |
| MJ-12 (fabricated) | 1 | USG-UAP-D001, 1998 Congress/White House correspondence |
| OXCART, AQUATONE (official) | 2, 1 | CIA-UAP-003 U-2/OXCART history |

D172 is where the remote-viewing programme names cluster. It is the AAWSAP deliverable the handoff
flagged as unanalysed (1.09 M characters), and it is the best next read.

## 3. Cross-agency release map

### 3.1 Sources

All are third-party archive.org mirrors with OCR text (cited as mirrors, not as the agencies):
`curiositiescat-{cia,fbi,nsa,dia,aaro,navy,nasa,odni,congress,dod}-v1` and `dia-ufo-files-1960-1996`.
After removing mirror copies of PURSUE files: CIA 1,028 docs (each dated from its reading-room
record), NSA 140 (mostly oversight and SIGINT-management records, not UFO material), AARO 61, DoD 60,
Congress 47, DIA 40, FBI 28, Navy 13, ODNI 3, NASA 2. **No NRO collection exists on archive.org.**

### 3.2 Who released what, when (document dates)

| collection | 1940s | 1950s | 1960s | 1970s | 1980s | 1990s | 2000s | 2010s | 2020s | undated |
|---|---|---|---|---|---|---|---|---|---|---|
| PURSUE | 16 | 57 | 21 | 5 | 1 | 3 | 21 | 46 | 76 | 92 |
| CIA reading room | 24 | 338 | 217 | 144 | 146 | 79 | 49 | 20 | 11 | 0 |
| NSA | 6 | 2 | 0 | 4 | 1 | 10 | 50 | 53 | 9 | 5 |
| AARO | 2 | 0 | 0 | 2 | 0 | 0 | 1 | 4 | 42 | 10 |
| DIA | 0 | 0 | 1 | 0 | 1 | 1 | 3 | 34 | 0 | 0 |
| Congress | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 3 | 38 | 3 |
| FBI Vault | 8 | 4 | 5 | 3 | 2 | 0 | 0 | 0 | 0 | 6 |

(Years come from reading-room dates for the CIA, otherwise from file names or the first year printed
in the text, so non-CIA rows are approximate.)

The 1970s–1990s are thin everywhere except the CIA, and the CIA's mass there is FBIS/JPRS
foreign-press monitoring (topics 6, 10, 14 in the joint model). PURSUE adds almost nothing for
1970–1999 (9 documents).

### 3.3 Novelty: was it already public?

Word 5-gram shingles (OCR-robust vocabulary, boilerplate shared by more than 20 documents removed).
For each PURSUE document: the fraction of its shingles found in any earlier release.

Calibration from the data: 81 PURSUE files that the DoD mirror re-hosts under the same name (same PDF,
separate OCR run) match at a median of 0.565 (10th percentile 0.21). So for old scans, 0.2 already
means "probably the same document". The highest 2020s mission report scores 0.044.

| group | docs | median contained | ≥ 0.5 | < 0.05 |
|---|---|---|---|---|
| DIRDs (positive control) | 37 | 0.893 | 37 | 0 |
| 2020s mission reports (negative control) | 29 | 0.011 | 0 | 29 |
| other DoW | 102 | 0.015 | 2 | 88 |
| CIA | 28 | 0.048 | 3 | 14 |
| FBI (NARA RG65) | 19 | 0.159 | 0 | 7 |
| FBI (FBI-UAP series) | 22 | 0.039 | 0 | 15 |
| NASA | 14 | 0.006 | 0 | 14 |

Already public (≥ 0.2), outside the DIRDs: CIA-UAP-D024, D027, D028, D029 (1952 PSB and OSI memos,
in CREST as CIA-RDP81R00560R0001000200xx), CIA-UAP-014 (British UFO activity) and CIA-UAP-015
(Blue Book Special Report 14),
FBI 62-HQ-83894 Sections 1–4 and 7–10 (= Vault "UFO Parts"), D183 and D186 (inside AARO's Kona Blue
release). D208, D212 and D092 also score 0.2 to 0.4, but against Special Report 14 and a Robertson
panel copy, which looks like shared form or quoted text, not the same document.

**Everything else, about 230 documents and two thirds of the words, has no earlier copy in these
mirrors.** That is an upper bound on novelty, because the mirrors are incomplete (NARA's Blue Book
microfilm is not text-indexed there, and the Black Vault is not included).

### 3.4 Gaps

- **NRO**: 0 PURSUE documents, 0 FBI. Mentioned in AARO 8, NSA 7, CIA 6, Congress 6, ODNI 3, DoD 3.
- **1970–1999**: PURSUE has 9 documents for three decades.
- **NSA**: PURSUE has no NSA series at all, and the archive.org "NSA UFO Files" mirror is mostly
  oversight and SIGINT-management records, so NSA UFO material is thin in both.

These are release gaps. They show where to aim FOIA, not what is being hidden.

## 4. Videos

### 4.1 Census

| class | clips | duration | what it is |
|---|---|---|---|
| ISR pod video with redaction boxes | 99 | 231 min | MQ-9-style EO/IR; boxes cover a median 10.0% of the frame, max 37.2% |
| audio-only graphic | 10 | 370 min | NASA logo plus a moving waveform; most of the release's run time |
| colour visible | 16 | 40 min | handheld and fixed cameras |
| dark night | 3 | 6 min | night handheld |
| other | 23 | 54 min | film with reticle (Release 05), grey IR without boxes, slides |

(Counts from the first-pass run on 151 clips; the 3.2 GB Release 03 clip DOD_111764796 finished
downloading later and is in the re-run.)

Every MP4 is one H.264 stream plus one AAC stream. Their `creation_time` stamps fall one or two days
before each release (2026-05-07/08 for Release 01, through 2026-11-18 for the three Release 08 clips),
so every clip was re-encoded for publication. No data or KLV stream survives. So platform position, sensor angles, slant range and
field of view are not in the files, and where they were on screen, the boxes cover them.

### 4.2 What the image alone can and cannot say

Everything the pipeline measures is in image units: pixels per second at 640-px width, or frame-widths
per second (FW/s). Turning that into an angle needs the field of view (FOV), and turning the angle into
a speed needs the range: v = ω × R. Both are missing. One angular rate fits every class of ordinary
object at some range:

| ω (°/s) | 0.5 km | 2 km | 8 km | 30 km |
|---|---|---|---|---|
| 0.05 | 0.4 m/s | 1.7 | 7.0 (balloon, drone) | 26 (balloon, drone) |
| 0.2 | 1.7 | 7.0 (balloon, drone) | 28 (balloon, drone) | 105 |
| 1.0 | 8.7 (balloon, bird, drone) | 35 (balloon, drone) | 140 | 524 (fast jet) |
| 5.0 | 44 (light aircraft) | 175 | 698 (fast jet) | 2,618 |

(Speed bands used: balloon on the wind 2–35 m/s, bird 8–25, small drone 5–40, light aircraft or
helicopter 40–90, airliner 200–260, fast jet or missile 250–1,000. Blank cells sit between bands.)

On top of that, pod fields of view run from well under 1° to tens of degrees, so one FW/s can mean
anything from a fraction of a degree to tens of degrees per second. Without what is under the boxes,
the implied speed of the same clip spans more than three orders of magnitude.

### 4.3 Known-answer case: GoFast

GoFast (US Navy, 2015) is the one comparable clip whose HUD is not redacted, and AARO published its
resolution (Feb 2025, in the AARO mirror). Reading the HUD by eye at t = 15 s and 26 s:

| t | range | depression | own altitude | object altitude = own − R·sin(dep) |
|---|---|---|---|---|
| 15 s | 4.3 nmi | 27° | 25,000 ft | **13,138 ft** |
| 26 s | 3.7 nmi | 32° | 25,010 ft | **13,097 ft** |

AARO: about 13,000 ft, intrinsic speed 2 to 41 m/s. The pipeline measures the ocean streaming past at
362 px/s over that stretch, which is 0.85 FOV per second, or 0.60°/s with the ATFLIR narrow FOV of
0.7°. That is the "go fast" impression, made entirely by the jet's motion and the 2:1 range ratio
(object 8 km, ocean 17 km). A simple translation-only model from the HUD predicts 0.23 to 0.30°/s. It
under-predicts by about 2×, most likely because the jet's own turn is not shown on the HUD. AARO's full
3-D model is the reference here, and the altitude check is the part this pipeline reproduces.

**This is the analysis the PURSUE ISR clips cannot get from the release.** Their range, angles and
altitude are under the boxes.

### 4.4 Pipeline noise floor (synthetic injection)

A point target (Gaussian, σ = 1.5 px) with a known path was injected into 6-second stretches of 16 real
PURSUE clips (12 ISR, 4 other): straight paths at 0, 8, 30 and 80 px/s, and an instant 90° turn, at
10× and 25× the local noise. 182 trials.

| case | recovered | speed error (median) | false-acceleration peak, 90th pct |
|---|---|---|---|
| straight, 25σ | 19 / 50 | 0.29 px/s | **55 px/s²** |
| 90° turn, 25σ | 15 / 40 | 0.12 px/s | 123 px/s² |
| straight or turn, 10σ | 0 / 92 | n/a | n/a |

Two lessons. First, in cluttered real frames the generic detector misses faint point targets (it ranks
clutter blobs higher), so a "no target tracked" result on a PURSUE clip means little. Second, a target
flying a straight line still shows a 55 px/s² peak, less than half of a hard 90° turn's. Converting
55 px/s² to physical units: at 1° FOV over 640 px and 10 km range, 1 px is 0.27 m, so the false peak is
15 m/s², about 1.5 g. At a 2.5° FOV it is about 3.8 g. Any "instant acceleration" claim from released
video has to clear that floor and state its FOV and range.

### 4.5 Per-clip kinematics

*Being re-run with a corrected background-flow estimator (the first pass compared frames 0.1 s apart,
which aliases fast backgrounds such as GoFast's ocean). This section is filled in when the run
finishes.*

### 4.6 Known-object check (YOLO)

*Running: stock YOLOv8n (COCO classes) on frames at 0.5 fps. COCO has airplane, bird, kite and boat,
but no balloon, drone or lantern class, and it was trained on daylight colour photos, not IR. A hit is
a lead to look at, not an identification. Filled in when the run finishes.*

## 5. What would change these results

- **The telemetry.** A FOIA request for the KLV/MISB metadata streams, or at minimum each clip's
  sensor FOV and slant-range series, turns every ISR clip into a GoFast-style solvable case. This is
  the highest-value request in the whole video set.
- **D172 read in full.** It holds every remote-viewing codename in the corpus.
- **The two Denver 100-series FBI files** (100-DE-26505, 100-DE-18221 Serial 844), the most isolated
  documents in the corpus.
- **NRO and NSA FOIA** for the 1970–1999 gap.

## 6. Files and reproduction

On UFOAI branch `claude/project-thread-5v31nv`, `omega/pursue_mine/`:

| script | does | output (`out/`) |
|---|---|---|
| `build_corpus.py` | one text per PURSUE PDF from vault OCR | `corpus.jsonl` (scratch, 20 MB, rebuildable) |
| `doc_mine.py` | OCR quality, markings, NMF topics, outliers | `doc_features.json`, `topics.json` |
| `entity_graph.py` | NER, co-occurrence graph, codename cross-reference | `entity_graph.json` |
| `fetch_mirrors.py` | OCR text of the agency mirrors | (scratch) |
| `cross_agency.py` | novelty test, joint topics, agency × decade/topic | `cross_agency.json` |
| `video_kinematics.py` | redaction area, background flow, target tracks | `video_kinematics.jsonl` |
| `baselines.py` | synthetic injection, GoFast, degeneracy table | `baselines.json` |
| `yolo_scan.py` | COCO detector over sampled frames | `yolo_scan.jsonl` |

Videos are fetched with `https://archive.org/cors/pursue-uap-videos-2026/<release>/<file>`. The
mirror ignores byte ranges, so an interrupted download restarts from zero.
