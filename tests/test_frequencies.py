"""The provenance system is the safety mechanism, so it gets tested hardest."""

import pytest

from vajra import frequencies as F


class TestProvenanceIsMandatory:
    def test_every_entry_has_a_source(self):
        for e in F.all_entries():
            assert e.source, f"{e.name} has no source"

    def test_every_entry_has_a_status(self):
        for e in F.all_entries():
            assert isinstance(e.status, F.ValidationStatus)

    def test_source_cannot_be_empty(self):
        with pytest.raises(ValueError, match="source"):
            F.FrequencyEntry(440.0, "x", "y", F.ValidationStatus.FOLKLORE, source="")

    def test_therapeutic_claim_requires_peer_review(self):
        # The central guard: an unsourced medical claim must be impossible to
        # construct, not merely discouraged.
        with pytest.raises(ValueError, match="peer_reviewed_refs"):
            F.FrequencyEntry(
                528.0, "miracle", "quack", F.ValidationStatus.FOLKLORE,
                source="a blog", therapeutic_claim="repairs DNA",
            )

    def test_therapeutic_claim_allowed_with_references(self):
        e = F.FrequencyEntry(
            40.0, "gamma", "eeg", F.ValidationStatus.UNDER_INVESTIGATION,
            source="lit", therapeutic_claim="under study",
            peer_reviewed_refs=("Iaccarino et al. (2016) Nature 540:230",),
        )
        assert e.therapeutic_claim

    def test_no_entry_currently_asserts_clinical_efficacy(self):
        for e in F.all_entries():
            if e.therapeutic_claim:
                assert e.peer_reviewed_refs

    def test_negative_frequency_rejected(self):
        with pytest.raises(ValueError):
            F.FrequencyEntry(-1.0, "x", "y", F.ValidationStatus.FOLKLORE, source="s")


class TestWarningsAndInterlocks:
    def test_folklore_and_historical_entries_warn(self):
        for e in F.all_entries():
            if e.status in (
                F.ValidationStatus.FOLKLORE,
                F.ValidationStatus.HISTORICAL_CLAIM,
                F.ValidationStatus.DISPROVEN,
            ):
                assert e.requires_warning
                assert e.warning_text()
                assert "not a medical device" in e.warning_text().lower()

    def test_measured_physical_entries_do_not_warn(self):
        for e in F.by_status(F.ValidationStatus.MEASURED_PHYSICAL):
            assert not e.requires_warning
            assert e.warning_text() is None

    def test_disproven_entry_raises_on_medical_use(self):
        bx = [e for e in F.all_entries() if "BX" in e.name]
        assert bx, "the Rife BX entry must exist as a historical record"
        for e in bx:
            assert e.status is F.ValidationStatus.DISPROVEN
            with pytest.raises(F.TherapeuticClaimError):
                F.assert_not_medical(e)

    def test_safe_entries_pass_the_interlock(self):
        for e in F.by_status(F.ValidationStatus.MEASURED_PHYSICAL):
            F.assert_not_medical(e)  # must not raise

    def test_warnings_for_collects_only_flagged(self):
        entries = F.by_status(F.ValidationStatus.FOLKLORE) + F.by_status(
            F.ValidationStatus.MEASURED_PHYSICAL
        )
        warns = F.warnings_for(entries)
        assert len(warns) == len(F.by_status(F.ValidationStatus.FOLKLORE))


class TestSpecificFactualClaims:
    def test_schumann_is_783_not_8(self):
        s = [e for e in F.all_entries() if "Schumann resonance fundamental" in e.name]
        assert len(s) == 1
        assert s[0].hz == 7.83
        assert s[0].status is F.ValidationStatus.MEASURED_PHYSICAL

    def test_eight_hz_entry_corrects_the_conflation(self):
        e = [x for x in F.all_entries() if x.hz == 8.0 and "Infinity" in x.name][0]
        assert e.status is F.ValidationStatus.FOLKLORE
        assert "7.83" in e.notes

    def test_solfeggio_tagged_folklore_with_real_attribution(self):
        sol = F.by_category("solfeggio")
        assert len(sol) == 7
        for e in sol:
            assert e.status is F.ValidationStatus.FOLKLORE
            assert "Puleo" in e.notes or "Puleo" in e.source

    def test_528_rebuts_dna_claim(self):
        e = [x for x in F.all_entries() if x.hz == 528.0][0]
        assert "terahertz" in e.notes.lower()

    def test_440_rebuts_rockefeller_claim(self):
        e = [x for x in F.all_entries() if x.hz == 440.0][0]
        assert e.status is F.ValidationStatus.INSTRUMENT_CONVENTION
        assert "1939" in e.notes and "false" in e.notes.lower()

    def test_rife_carrier_is_separated_from_rife_claims(self):
        # 3.1 MHz is just a carrier; it must not inherit the medical tagging.
        e = [x for x in F.all_entries() if x.hz == 3_100_000.0][0]
        assert e.status is F.ValidationStatus.INSTRUMENT_CONVENTION
        assert not e.requires_warning

    def test_patents_are_filings_not_findings(self):
        for e in F.by_status(F.ValidationStatus.PATENTED):
            assert "not evidence" in e.notes or "no efficacy" in e.notes.lower()

    def test_gamma_has_real_citations(self):
        e = [x for x in F.EEG_BANDS if x.hz == 40.0][0]
        assert e.status is F.ValidationStatus.UNDER_INVESTIGATION
        assert len(e.peer_reviewed_refs) >= 2
        assert any("Nature" in r for r in e.peer_reviewed_refs)


class TestQueries:
    def test_status_summary_counts_all(self):
        assert sum(F.status_summary().values()) == len(F.all_entries())

    def test_search(self):
        assert F.search("schumann")
        assert F.search("solfeggio")
        assert not F.search("zzzznotpresent")

    def test_nearest(self):
        near = F.nearest(7.9, 3)
        assert near[0].hz == 7.83

    def test_derived_entries_are_mathematical(self):
        for e in F.derived_entries():
            assert e.status is F.ValidationStatus.DERIVED_MATHEMATICAL
            assert not e.requires_warning
