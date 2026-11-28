# Mining the PURSUE documents and videos

*Project Omega, Tasks 1.4, 1.5, 3.1, 3.2. Built 2026-11-26 to 28 on UFOAI branch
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
7. **No clip shows a manoeuvre beyond a sensor artefact or an ordinary object.** 32 pod-locked tracks
   beat the 90°-turn noise level. By eye, they trace to symbology (12), moving redaction boxes (4), scene
   texture or glare (7), and centroid wander on real objects (9, three of them ships or boats). The one
   reported manoeuvre that could be tested, PR34's "multiple 90-degree turns", is a single 175° reversal at
   a mean 78–86°/s while the view holds still. At the observer's estimated, unranged 80 mph, that is 5–6 g
   on a 25 m radius, which agile small drones match. At bird speeds it is under 2 g.
8. **The government's own clip descriptions point to ordinary readings.** All 28 Release 01 clips are now
   linked to their official descriptions. Their mission reports name PR19 a "possible missile" and PR21 a
   "probable SU-27/35", and record glare for PR31–33. PR28 and PR29 get the same wording, a bright head with
   a "vertically linear trailing mass suspended below", which fits a balloon with a payload. PR38's
   "eight-pointed star" matches the diffraction pattern of a saturated point light. The descriptions of
   PR26, PR27, PR42 and PR49 put erratic motion and size changes down to the sensor.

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
| ISR pod video with redaction boxes | 100 | 232 min | MQ-9-style EO/IR; boxes cover a median 10.0% of the frame, max 37.2% |
| audio-only graphic | 16 | 488 min | NASA logo plus a moving waveform; most of the release's run time |
| colour visible | 16 | 40 min | night, dusk and day video from hand-held and fixed cameras (4 are grey IR with coloured symbology) |
| dark night | 3 | 6 min | night hand-held (1 is a grey HUD clip, 111830080) |
| other | 17 | 32 min | film with reticle (Release 05), grey IR without boxes, small inset images |

(All 152 clips, 798 minutes, checked by eye against an automatic rule. The rule filed 6 NASA audio
graphics under "other" (111721698, 111721711, 111721737, 111721747, 111721755, 111764959) and one ISR clip
with a white surround (111720731) under "audio"; the table is corrected. The statistics in 4.5 use the
automatic classes (99 ISR clips). To bound compute, the 60 clips longer than 150 s were analysed in three
40-second windows, at 5%, 45% and 85% of their length. So the motion analysis and the YOLO scan cover
118 of the 231 ISR minutes (51%). The rest of each long clip is unexamined, not clean.)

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

Method (`video_kinematics.py`, all 152 clips at 10 fps and 640 px wide, long clips windowed as in 4.1):
mask the redaction boxes, letterbox and static symbology; measure the scene's motion with LK feature
flow; find the blob nearest the reticle (the pod's target) in every frame; link the other residual blobs
into tracks (Hungarian matching, 12 px/step gate); take velocity and acceleration from a Savitzky–Golay
fit. Every number is in image units.

**The pods mostly stare or lock on.** Across the 99 ISR clips, the scene moves at a median 0.0014
frame-widths per second; 74 clips stay under 0.05 FW/s and the 90th percentile is 0.15. A central target
is found in 97 clips (not in 111688809 or 111830147). 83 are pod-locked: the target is present in at least
half the frames and moves under 0.02 FW/s in the image. In a locked clip the target's image motion is the
pod's tracking error, and the object's own motion shows up as the scene sliding behind it:

| locked clips | n | what it means |
|---|---|---|
| scene still | 53 | the target holds still against the ground or sea behind it (to 0.005 FW/s) |
| scene streams past | 23 | the target moves against its background, or sits well in front of a distant background while the platform moves (parallax: GoFast's ocean streams at 0.85 FW/s past a slow object) |
| no reference | 7 | sky or featureless sea, so there is nothing to measure against |

The clip numbers for each group are in Appendix A, and contact sheets are in `check/locked_*.jpg`.

**Every acceleration peak traced to an artefact or an ordinary object.** The 4.4 reference levels are
55 px/s² (the false peak on a straight path) and 123 px/s² (the peak recovered from an instant 90° turn). Of the 97 central tracks, 50 exceed 55 and 32 (each at
least 2 s long) exceed 123. On the 95th-percentile acceleration, which ignores single-frame spikes, 43
exceed the straight-path level and 24 the turn level. Peak size does not grow with track length (log–log
r = 0.04), so the peaks are discrete events, not the tail of long records. The floor is beaten so often
for two reasons. The injected target was a 1.5-px point, while the real central blobs have a median area of
75 px² and change shape (median area CV 0.22), so their centroids wander. And the pod's own tracking
corrections are in the image motion.

All 32 tracks over the turn level were re-traced (`track_check.py` reproduces each recorded peak exactly)
and the peak frame was inspected by eye (`check/track_check_1.jpg`, `_2.jpg`):

| cause | n | clips |
|---|---|---|
| burned-in symbology the mask missed (numerals, brackets, markers) | 12 | 111689142, 111985821, 111720899, 111719730, 111830041, 111688825, 111720827, 111830034, 111985835, 111887426, 111720698, 111887413 |
| a redaction box that moves (its edge read as a blob) | 4 | 111985798, 111985790, 111720775, 111720700 |
| scene texture or glare | 7 | 111720693, 111719850, 111719852, 111887390, 111719833, 111830133, 111720752 |
| a real object, peak from centroid wander or tracking jitter | 9 | ships 111689044 and 111720696; boat with a wake 111719709; hot object with a hooked tail inside track brackets 111719809; six-spiked saturating point source 111830027; object in a jittering track box 111720765; small bright dots 111985772 and 111830015; faint glow 111719799 |

None of the 32 shows an object leaving its path. Next test for the 9 real objects: look for a step in the
scene flow behind the target at the peak time. A real manoeuvre by a locked target moves the background;
a centroid wobble does not.

**Free tracks.** 221 tracks in 76 clips move at least 60 px over at least 3 s and are not fixed in the
image. The top 8 (by duration × SNR) were re-traced and inspected (`check/free_check_1.jpg`):

- 111985855: a night point light in a hand-held colour clip. A real light, not identified.
- 112158011, 111719807, 111719736: a boxed-H marker, symbology pinned to a ground point, arcing across the
  frame as the platform orbits.
- 111720899: a cyan box marker (symbology).
- 111985790, 111720775: redaction boxes that move.
- 111689083 (PR41): a faint blob wandering near the centre. The official text says the sensor pans to keep
  it centred, so the wander is tracking error.

**Recall against the government's own descriptions.** war.gov published a description of every Release 01
clip (the manifest is mirrored in the archive.org item `pursue-uap-release-01-2026-05-08`). All 28 R01
clips were linked to their PR numbers by duration (`out/check/r01_link.json`). Six descriptions say an
object crosses the frame, and the free tracker found none of them cleanly (`check/recall_r01.jpg`):

| PR | clip | official description | result |
|---|---|---|---|
| PR19 | 111688723 | "possible missile"; contrast moving left to right across the bottom third at 2 s | uncertain: three tracks follow a bright streak there, but they move with the scene, which streams past, so it may be ground |
| PR22 | 111688775 | object moving right to left across the top-right quarter at 5 s | untestable: that quarter is mostly under redaction boxes |
| PR23 | 111688809 | bottom left to top right, gone by about 6 s | missed: visible by eye, but urban clutter outranks it |
| PR37 | 111689044 | enters bottom left at 6 s, exits top left by 8 s | missed: visible by eye, but it crosses faster than the tracker can start a track (over 120 px/s) |
| PR39 | 111689057 | faint, right edge to bottom centre at 3–5 s | untestable: the path runs along the right-hand redaction box |
| PR43 | 111689759 | "small, barely distinguishable", left to right in 2 s | untestable at 640 px: it can't be told from ground clutter by eye either |

This repeats the 4.4 lesson: a "no track" result on a PURSUE clip says nothing about whether an object was
there.

**PR34, "multiple 90-degree turns" at 80 mph, tested.** The paired mission report, D33, gives the
observer's fields: manoeuvrability "Sharp 90 degree turns", velocity "80 MPH" with accuracy "Estimated",
description "seemingly circular, too small to make out details", observer assessment "Benign", under
intelligent control "NO". The range and altitude fields are blank. The clip (111689011, 2 min 57 s) was
tracked frame by frame at 30 fps from 4 to 20 s (`turn_test.py`, `turn_summary.py`, `scene_check.py`; `check/pr34_turns.jpg`).

- **The view holds still from 5 to 19 s.** Two independent measures agree. LK feature flow drifts 7 px in
  total. Phase correlation of high-passed frames finds under 2 px/s, and its correlation falls from 0.3–0.45
  at 0.5 s to a floor of 0.13–0.17 at 2–10 s, all at zero shift. So the sea texture itself holds still, not
  only the sensor's fixed pattern. The official text's "as the sensor pans to track it" does not fit this
  stretch: the back-and-forth is the object's own motion across a held view.
- **What the object does.** It crosses right at 100–120 px/s, slows near the right side, reverses through
  175° between 11.1 and 12.9 s, and comes back left at about 120 px/s. In the image this is one U-turn (two
  90° turns back to back), not separate right-angle corners. After 14.7 s the track stalls and hops between
  nearby blobs, so any later turn is not measured.
- **Turn rate, which the image does fix.** The heading swings through the reversal at a mean 78–86°/s
  (a full 2.1–2.3 s for 180°). For a full reversal that mean is the same at any viewing angle.
- **g-load, which needs a speed the image can't give.** a = v × turn rate. At D33's estimated 80 mph
  (35.8 m/s) it is 4.9–6.0 g by both the mean-rate method and the apex method, on a turn radius near 25 m.
  At 40 mph it is about 2.6 g, and at 25 mph (a fast bird) about 1.6 g.

So the reported turn is real, and its rate is now measured. Whether it is remarkable rests entirely on an
unranged speed estimate. Even at 80 mph, 5–6 g on a 25 m radius is within what agile small drones do.

**Bottom line for 4.5.** Across the 99 ISR clips, nothing in the measurable image motion needs more than a
sensor artefact or an ordinary object to explain it. That is a statement about what survives the redaction
and the stripped telemetry. It is not a statement about what the objects were.

### 4.6 Known-object check (YOLO)

Method (`yolo_scan.py`): stock YOLOv8n with COCO classes, at 0.5 fps over the same windows, confidence
0.35 and up; 5,629 frames from 152 clips. COCO has airplane, bird, kite and boat, but no balloon, drone or
lantern class, and it was trained on daylight colour photographs, not IR. A hit is a lead to look at, not
an identification.

Raw detections: kite 915 (in 50 clips), airplane 235 (48), clock 190 (7), traffic light 91 (14), boat 41
(9), person 41 (11). "Kite" and "clock" are the detector naming reticles and round symbology.

Leads: the best airplane, boat, bird, kite or sports-ball hit per clip at confidence 0.55 or more, which
gives 45 clips. Each was rendered and checked by eye (`check/yolo_leads_1.jpg` to `_4.jpg`; labels in
`out/check/byeye_labels.json`):

| by eye | n | clips |
|---|---|---|
| reticle or symbology | 21 | 111689051, 111720861, 111720883, 111719813, 111720856, 111720827, 111887413, 111830147, 111720809, 111689167, 111985821, 111830133, 111689082, 111719799, 111830015, 111720830, 111720775, 111689090, 111719852, 111719739, 111985822 |
| small object at or near the reticle, too small to identify | 7 | 111688954, 111719835, 111719741, 111719800, 111689022, 111985772, 111719752 |
| ship or boat | 6 | 111689115, 111720696, 111887426, 111689057, 111689044, 111719718 |
| NASA audio graphic | 5 | 111721737, 111764902, 111721758, 111764796, 111721755 |
| aircraft-like silhouette | 2 | 111689133 (PR46), 111830065 |
| point light | 2 | 111764189, 111764159 |
| cloud or tree | 2 | 111830007, 111720857 |

Read against the official Release 01 descriptions (crops in `check/strips_r01_official.jpg`):

- **PR46** (111689133), "a football-shaped body with three radial projections: one oriented vertically,
  and two oriented downward at a 45-degree angle". The frame shows a bright elongated body with
  projections, and YOLO's top class there is airplane (0.81). A fuselage with a fin and two wings, seen
  obliquely, fits that wording.
- **PR28** (111688954, Greece, January 2024; "diamond-shaped", 434 knots, SWIR only) and **PR29**
  (111688964, UAE, June 2024; "a vertical pole or bar attached to the bottom", possibly a reflection). The
  official video text uses the same phrase for both, "an inverted teardrop with a vertically linear
  trailing mass suspended below", and the crops show exactly that: a small bright head with a straight
  tail hanging below. A balloon with a payload or tether line is the obvious conventional candidate.
  PR28's 434 knots can't be checked without range.
- **PR38** (111689051), "an eight-pointed star with arms of alternating length". That is how a saturated
  point source looks through optics with support struts (diffraction spikes). The six-spiked source in
  111830027 is the same effect. The shape says "bright and small", not "star-shaped object".
- **PR31–PR33** (111688970, 111688997, 111689005). Their mission report (D32) itself records a
  "light/glare halo effect" at the top of the feed, and the crops show a coloured smudge at the top edge
  for under a second. Glare is the report's own explanation.
- **PR19** ("possible missile") and **PR21** ("probable SU-27/35") are named as conventional objects by
  their own mission reports.
- **PR37 and PR39**: the boat hits are the ship at the reticle (PR37) and ships in the harbour (PR39), not
  the crossing objects the descriptions are about.
- **PR47** (111689142), "three distinct areas of contrast" that "maintain a fixed position and orientation
  relative to one another". Not measured here (see section 5).
- The official texts also put erratic image motion down to the sensor: PR26 ("the sensor pans… causing the
  area of contrast to pass through the center"), PR27 ("the sensor motion causes the area of contrast to
  move erratically"), PR42 ("the sensor pans erratically"), and PR49 (zoom cycling makes the objects
  "appear to rapidly increase and decrease in size").

**Bottom line for 4.6.** No lead is an object the detector or the eye can't place in an ordinary class,
except the 7 small objects, which are too small at this resolution to place at all. Next test for those
7: an IR detector trained on drones, birds and balloons, run on the same crops.

## 5. What would change these results

- **The telemetry.** The KLV/MISB metadata streams, or at least each clip's sensor FOV and slant-range
  series, would turn every ISR clip into a GoFast-style solvable case. No public copy carries them (every
  MP4 has one video and one audio stream, 4.1). This is the single biggest gap in the video set.
- **A range for PR34.** D33's 80 mph is an estimate, and its range and altitude fields are blank. A range
  turns the measured 78–86°/s into a measured g-load. Without one, the next test uses the locked phase
  (60–121 s, blue reticle): the turns then show as steps in the scene flow behind the reticle, which can be
  measured now with `turn_test.py`.
- **Release 02–08 manifests.** Only Release 01's official per-clip descriptions are in a copy reachable from
  here. Tried: archive.org search and the metadata of every PURSUE index item (`pursue-release-01-index`,
  `pursue-disclosure`, `pursue-release-02`, `pursue-release-02-video`; none holds an R02–R08 manifest);
  war.gov (403); thephenomenonfiles.com, which publishes the descriptions (403); web.archive.org and its CDX
  API (403 here, although the archive.org availability API lists snapshots of war.gov/UFO/ dated 2026-11-24
  and of the Phenomenon Files index); Common Crawl (blocked); and the file listings inside the `uap052226`
  zips and the 3.8 GB `trump-ufo-uap-files-war-gov-2026-full-archive` zip (both redirect to an archive.org
  storage host this environment does not reach). PR numbers for later releases can still be matched by
  duration through `alterum-nlo-pursue-video` (96 of 152 clips match uniquely), but without the
  descriptions. Next: fetch the 2026-11-24 war.gov/UFO/ snapshot from a network that allows
  web.archive.org, then run the recall test on Releases 02–08.
- **Tracker fixes.** A two-frame start gate of about 40 px/step (so objects up to about 400 px/s can start
  a track), and an injection floor measured with 75-px blobs that change shape, not 1.5-px points. Then
  rerun the over-floor census.
- **Full-length coverage.** 113 of the 231 ISR minutes (49%) were not examined. A full pass is about 5 hours
  of compute.
- **PR47 geometry.** Measure the three blobs' separations and angles frame by frame. If they stay rigid
  while the view zooms and rotates, it is one object with three hot spots.
- **PR46 silhouette.** Compare the outline with aircraft silhouettes at a matching aspect.
- **PR19 streak.** Compare the streak's velocity with the scene flow right around it. A match means ground.
- **The 9 real-object peaks** (scene-flow step test, 4.5) and **the 7 small YOLO objects** (an IR
  drone/bird/balloon detector, 4.6).
- **D172 read in full.** It holds every remote-viewing codename in the corpus.
- **The two Denver 100-series FBI files** (100-DE-26505, 100-DE-18221 Serial 844), the most isolated
  documents in the corpus.
- **NRO and NSA records** for the 1970–1999 gap.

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
| `kin_summary.py` | census rule, lock state, floor exceedances, free tracks | `kin_summary.json` |
| `track_check.py` | re-traces the over-floor central tracks and the top free tracks, renders them | `check/track_check.json`, `check/free_check.json` |
| `yolo_leads.py` | best YOLO lead per clip, rendered | `check/yolo_leads.json` |
| `thumbs.py`, `census_sheet.py` | contact sheets by lock state and by content class | (images) |
| `lead_strips.py`, `recall_strips.py`, `motion_trail.py` | crops 1 s apart, recall frames, motion trails | (images) |
| `turn_test.py`, `turn_summary.py`, `scene_check.py` | PR34 object-versus-scene track, reversal rate and g-load, phase-correlation check that the view holds still | `check/pr34_turns.json`, `check/pr34_turn_summary.json` |

Also in `out/check/`: `r01_link.json` (Release 01 clips matched to official descriptions),
`war_gov_manifest_release01.csv` (the manifest as mirrored on archive.org), and `byeye_labels.json` (every
by-eye call in 4.5 and 4.6). The images are not in git (the repo ignores `*.jpg`). They are in
`/mnt/project-files/omega/pursue_mining/check/`.

Videos are fetched with `https://archive.org/cors/pursue-uap-videos-2026/<release>/<file>`. The
mirror ignores byte ranges, so an interrupted download restarts from zero.

## Appendix A. ISR clip lists (automatic classes, 99 clips)

- **Locked, scene still (53):** 111688775, 111688954, 111688970, 111688997, 111689005, 111689011,
  111689030, 111689057, 111689082, 111689083, 111689115, 111689123, 111689133, 111689167, 111689168,
  111689759, 111719723, 111719730, 111719739, 111719746, 111719795, 111719807, 111719809, 111719813,
  111719823, 111719835, 111719850, 111719852, 111720698, 111720720, 111720775, 111720822, 111720830,
  111720843, 111720856, 111720857, 111720858, 111720861, 111720883, 111720899, 111830007, 111830028,
  111830034, 111830041, 111830133, 111830143, 111830201, 111887419, 111887426, 111985772, 111985782,
  111985822, 112157906.
- **Locked, scene streams past (23):** 111688723, 111688762, 111688825, 111689022, 111689090, 111719709,
  111719736, 111719752, 111719804, 111719847, 111720696, 111720765, 111720809, 111720827, 111720884,
  111830004, 111830020, 111830027, 111830030, 111985818, 111985820, 111985832, 111985835.
- **Locked, no reference (7):** 111688816, 111689142, 111719799, 111830012, 111830015, 112158011, 112158018.
- **Central target, not locked (14):** 111720752, 111689044, 111887413, 111720700, 111689051, 111720693,
  111887390, 111985790, 111985821, 111720890, 111720886, 111985798, 111719828, 111719833.
- **No central target (2):** 111688809, 111830147.
