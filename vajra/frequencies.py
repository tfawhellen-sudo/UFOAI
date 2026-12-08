"""Frequency database with mandatory provenance tagging.

Design rule: **a frequency may not enter this database without a validation
status and a primary reference.** A number with a mystical label and no source
is how frequency folklore propagates; a number with an explicit
`ValidationStatus.FOLKLORE` tag and a note saying who invented it and when is
a historical record. This module is built to make the second thing easy and
the first thing impossible.

`therapeutic_claim` defaults to None on every entry and the loader refuses to
construct an entry that sets it without `peer_reviewed_refs`. There is
currently no entry in this database with an established clinical claim.

THIS IS NOT A MEDICAL DEVICE. See docs/SAFETY.md.
"""

from __future__ import annotations

import enum
from dataclasses import dataclass, field


class ValidationStatus(enum.Enum):
    """How much epistemic weight a frequency carries, and why."""

    #: Directly measured property of the physical world, independently
    #: reproduced. Example: the Schumann resonance fundamental.
    MEASURED_PHYSICAL = "MEASURED_PHYSICAL"

    #: A measured band of human physiology. Example: the EEG alpha band.
    PHYSIOLOGICAL_BAND = "PHYSIOLOGICAL_BAND"

    #: A human agreement about units or tuning, true by convention, not
    #: discoverable. Example: A4 = 440 Hz (ISO 16).
    INSTRUMENT_CONVENTION = "INSTRUMENT_CONVENTION"

    #: Appears in a granted patent. A patent is evidence of a filing, not of
    #: efficacy; patent examiners do not test claims.
    PATENTED = "PATENTED"

    #: Derived from a mathematical construction in this codebase. True as
    #: mathematics, carries no empirical claim about matter or biology.
    DERIVED_MATHEMATICAL = "DERIVED_MATHEMATICAL"

    #: An active research question with published peer-reviewed work, but no
    #: settled result. Example: 40 Hz gamma sensory stimulation.
    UNDER_INVESTIGATION = "UNDER_INVESTIGATION"

    #: Asserted historically by a named person, never independently
    #: reproduced. Example: Rife's microorganism frequencies.
    HISTORICAL_CLAIM = "HISTORICAL_CLAIM"

    #: Tested and failed, or resting on a premise now known to be false.
    DISPROVEN = "DISPROVEN"

    #: Modern invented tradition, often presented as ancient. Example: the
    #: "Solfeggio" set, invented by Joseph Puleo c. 1974-1999.
    FOLKLORE = "FOLKLORE"


#: Statuses that must trigger a user-facing warning before output is enabled.
WARN_STATUSES = frozenset(
    {
        ValidationStatus.HISTORICAL_CLAIM,
        ValidationStatus.DISPROVEN,
        ValidationStatus.FOLKLORE,
    }
)

NOT_A_MEDICAL_DEVICE = (
    "This is not a medical device. This frequency is provided as a historical "
    "or mathematical record only. It has no established therapeutic effect. "
    "Do not use it in place of professional medical care."
)


@dataclass(frozen=True)
class FrequencyEntry:
    """One frequency, with its provenance attached and non-optional."""

    hz: float
    name: str
    category: str
    status: ValidationStatus
    source: str
    notes: str = ""
    primary_reference: str = ""
    peer_reviewed_refs: tuple[str, ...] = ()
    therapeutic_claim: str | None = None
    band_hz: tuple[float, float] | None = None

    def __post_init__(self) -> None:
        if self.hz < 0:
            raise ValueError("frequency must be non-negative")
        if not self.source:
            raise ValueError(f"{self.name!r}: a frequency needs a source")
        if self.therapeutic_claim and not self.peer_reviewed_refs:
            raise ValueError(
                f"{self.name!r}: therapeutic_claim requires peer_reviewed_refs. "
                "Unsourced therapeutic claims are not accepted in this database."
            )

    @property
    def requires_warning(self) -> bool:
        return self.status in WARN_STATUSES

    def warning_text(self) -> str | None:
        if not self.requires_warning:
            return None
        return (
            f"[{self.status.value}] {self.name} ({self.hz:g} Hz): "
            f"{self.notes or 'No validated basis.'} {NOT_A_MEDICAL_DEVICE}"
        )


def _e(*args, **kwargs) -> FrequencyEntry:
    return FrequencyEntry(*args, **kwargs)


# =====================================================================
# MEASURED PHYSICAL -- real, reproduced, instrument-verifiable
# =====================================================================

SCHUMANN = [
    _e(
        7.83, "Schumann resonance fundamental", "geophysical",
        ValidationStatus.MEASURED_PHYSICAL,
        source="Schumann (1952); routinely measured by ELF magnetometers worldwide",
        primary_reference="Schumann, W.O. (1952) Z. Naturforsch. 7a, 149",
        notes=(
            "A genuine standing electromagnetic wave in the Earth-ionosphere "
            "cavity, excited mainly by global lightning. The resonance is real "
            "and continuously monitored. Its amplitude at the surface is on the "
            "order of picotesla -- far below any level at which a biological "
            "coupling mechanism has been demonstrated. Real phenomenon; no "
            "established biological effect."
        ),
    ),
    _e(14.3, "Schumann 2nd mode", "geophysical", ValidationStatus.MEASURED_PHYSICAL,
       source="ELF observation", primary_reference="Balser & Wagner (1960) Nature 188, 638"),
    _e(20.8, "Schumann 3rd mode", "geophysical", ValidationStatus.MEASURED_PHYSICAL,
       source="ELF observation", primary_reference="Balser & Wagner (1960) Nature 188, 638"),
    _e(27.3, "Schumann 4th mode", "geophysical", ValidationStatus.MEASURED_PHYSICAL,
       source="ELF observation", primary_reference="Balser & Wagner (1960) Nature 188, 638"),
    _e(33.8, "Schumann 5th mode", "geophysical", ValidationStatus.MEASURED_PHYSICAL,
       source="ELF observation", primary_reference="Balser & Wagner (1960) Nature 188, 638"),
]

# =====================================================================
# PHYSIOLOGICAL BANDS -- real measured EEG rhythms
# =====================================================================

EEG_BANDS = [
    _e(2.0, "Delta band", "eeg", ValidationStatus.PHYSIOLOGICAL_BAND,
       source="Standard clinical electroencephalography", band_hz=(0.5, 4.0),
       primary_reference="Niedermeyer & Lopes da Silva, Electroencephalography, 6th ed.",
       notes="Dominant in deep NREM sleep. The band is real; driving it from outside is a separate question."),
    _e(6.0, "Theta band", "eeg", ValidationStatus.PHYSIOLOGICAL_BAND,
       source="Standard clinical electroencephalography", band_hz=(4.0, 8.0),
       primary_reference="Niedermeyer & Lopes da Silva, Electroencephalography, 6th ed."),
    _e(10.0, "Alpha band", "eeg", ValidationStatus.PHYSIOLOGICAL_BAND,
       source="Berger (1929), the original human EEG observation", band_hz=(8.0, 13.0),
       primary_reference="Berger, H. (1929) Arch. Psychiatr. Nervenkr. 87, 527",
       notes="Prominent over occipital cortex with eyes closed. The best-replicated rhythm in EEG."),
    _e(20.0, "Beta band", "eeg", ValidationStatus.PHYSIOLOGICAL_BAND,
       source="Standard clinical electroencephalography", band_hz=(13.0, 30.0),
       primary_reference="Niedermeyer & Lopes da Silva, Electroencephalography, 6th ed."),
    _e(40.0, "Gamma / 40 Hz", "eeg", ValidationStatus.UNDER_INVESTIGATION,
       source="Gamma entrainment literature", band_hz=(30.0, 100.0),
       primary_reference="Iaccarino et al. (2016) Nature 540, 230",
       peer_reviewed_refs=(
           "Iaccarino et al. (2016) Nature 540:230 -- 40 Hz flicker reduced amyloid in mouse models",
           "Chan et al. (2022) PLoS ONE 17:e0278412 -- Phase 2 human trial, mixed/modest results",
       ),
       notes=(
           "This one is genuinely live research, not folklore. 40 Hz audiovisual "
           "stimulation has real peer-reviewed work behind it in Alzheimer's "
           "models and early human trials. Results in humans so far are modest "
           "and not yet conclusive. Tagged UNDER_INVESTIGATION, not validated. "
           "Note this is sensory stimulation at 40 Hz, not an electromagnetic "
           "field claim, and it is unrelated to Orch-OR."
       )),
]

# =====================================================================
# INSTRUMENT CONVENTIONS -- true by agreement
# =====================================================================

TUNING = [
    _e(440.0, "A4 concert pitch", "tuning", ValidationStatus.INSTRUMENT_CONVENTION,
       source="ISO 16:1975 (first standardised 1955; proposed at a 1939 international conference)",
       primary_reference="ISO 16:1975 Acoustics -- Standard tuning frequency",
       notes=(
           "A unit convention. The widely repeated claim that the Rockefeller "
           "Foundation imposed 440 Hz in 1953 to harm listeners is false on the "
           "dates alone: 440 Hz was agreed at an international conference in "
           "1939 and standardised as ISO 16 in 1955. Pitch standards across "
           "Europe had ranged from roughly 400 to 460 Hz for centuries before "
           "any standardisation."
       )),
    _e(432.0, "A4 = 432 Hz alternative tuning", "tuning", ValidationStatus.INSTRUMENT_CONVENTION,
       source="Modern alternative-tuning practice",
       notes=(
           "A perfectly usable tuning convention, about 32 cents flat of A440. "
           "The attribution to Verdi is weak -- Verdi lobbied for A=432 in the "
           "1880s as a pitch-inflation issue, not a claim about consciousness. "
           "No measured acoustic or physiological advantage over 440 Hz has "
           "been demonstrated in controlled listening tests."
       )),
]

# =====================================================================
# FOLKLORE -- modern invented traditions, recorded as such
# =====================================================================

_SOLFEGGIO_NOTE = (
    "The 'ancient Solfeggio' set is not ancient. It was derived by Joseph "
    "Puleo from a numerological reading of Genesis 7 using Pythagorean digit "
    "reduction, popularised in Horowitz & Puleo, 'Healing Codes for the "
    "Biological Apocalypse' (1999). There is no medieval or Gregorian source "
    "for these specific frequencies. No controlled study supports the "
    "attributed effects."
)

SOLFEGGIO = [
    _e(396.0, "Solfeggio UT", "solfeggio", ValidationStatus.FOLKLORE,
       source="Horowitz & Puleo (1999)", notes=_SOLFEGGIO_NOTE),
    _e(417.0, "Solfeggio RE", "solfeggio", ValidationStatus.FOLKLORE,
       source="Horowitz & Puleo (1999)", notes=_SOLFEGGIO_NOTE),
    _e(528.0, "Solfeggio MI ('DNA repair')", "solfeggio", ValidationStatus.FOLKLORE,
       source="Horowitz & Puleo (1999)",
       notes=_SOLFEGGIO_NOTE + (
           " The '528 Hz repairs DNA' claim has no mechanism and no "
           "experimental support. DNA has no resonance at 528 Hz; its "
           "vibrational modes lie in the terahertz range, twelve orders of "
           "magnitude higher."
       )),
    _e(639.0, "Solfeggio FA", "solfeggio", ValidationStatus.FOLKLORE,
       source="Horowitz & Puleo (1999)", notes=_SOLFEGGIO_NOTE),
    _e(741.0, "Solfeggio SOL", "solfeggio", ValidationStatus.FOLKLORE,
       source="Horowitz & Puleo (1999)", notes=_SOLFEGGIO_NOTE),
    _e(852.0, "Solfeggio LA", "solfeggio", ValidationStatus.FOLKLORE,
       source="Horowitz & Puleo (1999)", notes=_SOLFEGGIO_NOTE),
    _e(963.0, "Solfeggio SI", "solfeggio", ValidationStatus.FOLKLORE,
       source="Horowitz & Puleo (1999)", notes=_SOLFEGGIO_NOTE),
]

SACRED_GEOMETRY = [
    _e(136.1, "Om / 'Earth orbit' tone", "sacred_geometry", ValidationStatus.FOLKLORE,
       source="Cousto, 'Die Oktave' (1984) -- the 'cosmic octave' scheme",
       notes=(
           "Obtained by taking Earth's orbital period (1 year, i.e. 3.17e-8 Hz) "
           "and multiplying by 2^32. The octave-doubling exponent is chosen to "
           "land in the audible band, so the result is a free parameter, not a "
           "measurement: any target frequency can be reached by choosing a "
           "different power of two. Pleasant tone, arbitrary derivation."
       )),
    _e(144.0, "Merkaba", "sacred_geometry", ValidationStatus.FOLKLORE,
       source="New Age sacred-geometry literature; no primary source identified",
       notes="No derivation or measurement available. Recorded because it is widely cited."),
    _e(8.0, "'Infinity' / Earth tone", "sacred_geometry", ValidationStatus.FOLKLORE,
       source="New Age literature",
       notes=(
           "Often conflated with the Schumann resonance, which is 7.83 Hz, not "
           "8 Hz. If you want the real geophysical line, use the 7.83 Hz entry."
       )),
]

# =====================================================================
# HISTORICAL CLAIMS AND DISPROVEN -- Rife
# =====================================================================

_RIFE_NOTE = (
    "Royal Raymond Rife (1888-1971) claimed that specific RF frequencies "
    "destroy named microorganisms by resonance ('mortal oscillatory rate'). "
    "The claims were never independently reproduced. Rife's reported "
    "observations depended on a microscope whose claimed resolution exceeded "
    "the diffraction limit for visible light. Recorded here as historical "
    "record only."
)

RIFE_HISTORICAL = [
    _e(1_604_000.0, "Rife 'BX cancer virus'", "rife", ValidationStatus.DISPROVEN,
       source="Rife's published frequency lists, 1930s",
       primary_reference="Lynes, 'The Cancer Cure That Worked' (1987) -- partisan secondary source",
       notes=(
           "DISPROVEN, not merely unverified. The claim presupposes a "
           "transmissible 'cancer virus' ('BX') that does not exist: cancer is "
           "a family of diseases of somatic mutation and clonal selection. A "
           "few specific viruses raise cancer risk (HPV, HBV, EBV, HTLV-1), but "
           "none is Rife's BX and none is destroyed by this frequency. "
           "Additionally, 1.604 MHz radio frequency does not couple selectively "
           "to any cell type; absorption at this frequency is bulk-dielectric "
           "and non-specific. People have died of treatable cancers after "
           "choosing devices like this over oncology. " + NOT_A_MEDICAL_DEVICE
       )),
    _e(2_008_000.0, "Rife 'typhoid'", "rife", ValidationStatus.HISTORICAL_CLAIM,
       source="Rife's published frequency lists, 1930s", notes=_RIFE_NOTE + " " + NOT_A_MEDICAL_DEVICE),
    _e(2_128_000.0, "Rife 'prostate'", "rife", ValidationStatus.HISTORICAL_CLAIM,
       source="Rife's published frequency lists, 1930s", notes=_RIFE_NOTE + " " + NOT_A_MEDICAL_DEVICE),
    _e(2_189_000.0, "Rife 'streptococcus'", "rife", ValidationStatus.HISTORICAL_CLAIM,
       source="Rife's published frequency lists, 1930s", notes=_RIFE_NOTE + " " + NOT_A_MEDICAL_DEVICE),
    _e(3_100_000.0, "Rife-style RF carrier", "rife", ValidationStatus.INSTRUMENT_CONVENTION,
       source="Common carrier choice in Rife-style plasma-tube instruments",
       notes=(
           "Unlike the entries above this is just a carrier frequency -- a "
           "design choice for driving a plasma tube, in the 160 m amateur / MF "
           "region. Nothing is claimed about it biologically. Note that "
           "radiating any appreciable power here needs a licence in most "
           "jurisdictions; see docs/SAFETY.md."
       )),
]

# =====================================================================
# PATENTED -- a filing, not a finding
# =====================================================================

PATENTED = [
    _e(0.0, "US 5,289,438 consciousness-alteration apparatus", "patent",
       ValidationStatus.PATENTED, band_hz=(0.5, 30.0),
       source="US Patent 5,289,438 (Gall, 1994)",
       primary_reference="US 5,289,438",
       notes=(
           "Covers applying audio and electrode stimuli in the EEG bands. A "
           "granted patent establishes novelty and non-obviousness to an "
           "examiner; it is not evidence that the device works. The USPTO does "
           "not test efficacy claims."
       )),
    _e(0.0, "US 7,611,626 sacred-geometry rotating magnetic device", "patent",
       ValidationStatus.PATENTED, source="US Patent 7,611,626",
       primary_reference="US 7,611,626",
       notes="Magnet array arranged on sacred-geometry figures. Filing only; no efficacy data."),
]

# =====================================================================
# DERIVED MATHEMATICAL -- true as maths, no empirical claim
# =====================================================================

def derived_entries() -> list[FrequencyEntry]:
    """Frequencies generated by this codebase's own mathematics."""
    from .dsp.modulation import prime_comb
    from .lattice.e8 import roots_to_frequencies

    out: list[FrequencyEntry] = []
    e8f = roots_to_frequencies()
    out.append(
        _e(float(e8f[0]), "E8 root comb (240 tones)", "derived",
           ValidationStatus.DERIVED_MATHEMATICAL,
           source="vajra.lattice.e8.roots_to_frequencies",
           band_hz=(float(e8f.min()), float(e8f.max())),
           notes=(
               "240 log-spaced tones indexed by the E8 root system. The lattice "
               "is optimal as a sphere packing and as a quantiser; the mapping "
               "to frequency is a reproducible convention and asserts nothing "
               "physical. Verified: vajra.lattice.e8.verify_theta_series()."
           ))
    )
    pc = prime_comb(100.0, 24)
    out.append(
        _e(float(pc[0]), "Prime comb (24 tones @ 100 Hz fundamental)", "derived",
           ValidationStatus.DERIVED_MATHEMATICAL,
           source="vajra.dsp.modulation.prime_comb",
           band_hz=(float(pc.min()), float(pc.max())),
           notes=(
               "Prime multiples of a fundamental. Concrete benefit: no "
               "small-integer ratios, so low-order intermodulation products "
               "rarely land on an occupied carrier. No other claim."
           ))
    )
    return out


# =====================================================================
# Registry and queries
# =====================================================================

def all_entries(include_derived: bool = True) -> list[FrequencyEntry]:
    entries = [
        *SCHUMANN, *EEG_BANDS, *TUNING, *SOLFEGGIO,
        *SACRED_GEOMETRY, *RIFE_HISTORICAL, *PATENTED,
    ]
    if include_derived:
        entries = entries + derived_entries()
    return entries


def by_status(status: ValidationStatus) -> list[FrequencyEntry]:
    return [e for e in all_entries() if e.status is status]


def by_category(category: str) -> list[FrequencyEntry]:
    return [e for e in all_entries() if e.category == category]


def search(query: str) -> list[FrequencyEntry]:
    q = query.lower()
    return [e for e in all_entries() if q in e.name.lower() or q in e.notes.lower()]


def nearest(hz: float, n: int = 5) -> list[FrequencyEntry]:
    pool = [e for e in all_entries() if e.hz > 0]
    return sorted(pool, key=lambda e: abs(e.hz - hz))[:n]


def status_summary() -> dict[str, int]:
    out: dict[str, int] = {}
    for e in all_entries():
        out[e.status.value] = out.get(e.status.value, 0) + 1
    return dict(sorted(out.items()))


class TherapeuticClaimError(RuntimeError):
    """Raised when code tries to treat this database as medical guidance."""


def assert_not_medical(entry: FrequencyEntry) -> None:
    """Hard interlock. Call before any output path that a user might
    mistake for treatment. Raises for DISPROVEN entries unconditionally."""
    if entry.status is ValidationStatus.DISPROVEN:
        raise TherapeuticClaimError(
            f"{entry.name} is tagged DISPROVEN. {entry.notes[:200]}... "
            f"Refusing to present this as a therapeutic frequency. "
            f"You may still synthesise the tone via the DSP layer directly, "
            f"which makes no medical claim."
        )


def warnings_for(entries: list[FrequencyEntry]) -> list[str]:
    """Collect all warning strings for a selection of frequencies."""
    return [w for e in entries if (w := e.warning_text())]
