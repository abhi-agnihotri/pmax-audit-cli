"""Tests for creative quality audit."""

from pmax_audit.audits.creative_quality import (
    _average_jaccard_similarity,
    audit_creative_quality,
)
from tests.fixtures.mock_asset_group_data import (
    make_complete_asset_group,
    make_low_quality_asset_group,
    make_sparse_asset_group,
)


class TestCreativeQuality:
    def test_complete_group_few_warnings(self) -> None:
        ag = make_complete_asset_group()
        findings = audit_creative_quality([ag], brand_name="Acme")
        errors = [f for f in findings if f.severity.value == "ERROR"]
        assert len(errors) == 0

    def test_similar_headlines_flagged(self) -> None:
        ag = make_low_quality_asset_group()
        findings = audit_creative_quality([ag])
        cq_001 = [f for f in findings if f.rule_id == "CHECK_CQ_001"]
        assert len(cq_001) == 1
        assert cq_001[0].severity.value == "WARNING"

    def test_no_video_flagged(self) -> None:
        ag = make_low_quality_asset_group()
        findings = audit_creative_quality([ag])
        cq_002 = [f for f in findings if f.rule_id == "CHECK_CQ_002"]
        assert len(cq_002) == 1

    def test_video_present_no_flag(self) -> None:
        ag = make_complete_asset_group()
        findings = audit_creative_quality([ag])
        cq_002 = [f for f in findings if f.rule_id == "CHECK_CQ_002"]
        assert len(cq_002) == 0

    def test_brand_reinforcement(self) -> None:
        ag = make_low_quality_asset_group()
        findings = audit_creative_quality([ag], brand_name="Acme")
        cq_003 = [f for f in findings if f.rule_id == "CHECK_CQ_003"]
        # All 4 headlines contain "Acme", so this should NOT fire
        assert len(cq_003) == 0

    def test_brand_reinforcement_missing(self) -> None:
        ag = make_low_quality_asset_group()
        # Override headlines to not contain brand
        for asset in ag.assets:
            if asset.field_type == "HEADLINE" and asset.text:
                asset.text = "Generic shoe sale"
        findings = audit_creative_quality([ag], brand_name="Acme")
        cq_003 = [f for f in findings if f.rule_id == "CHECK_CQ_003"]
        assert len(cq_003) == 1

    def test_short_descriptions_flagged(self) -> None:
        ag = make_low_quality_asset_group()
        findings = audit_creative_quality([ag])
        cq_004 = [f for f in findings if f.rule_id == "CHECK_CQ_004"]
        assert len(cq_004) == 1

    def test_short_headlines_flagged(self) -> None:
        ag = make_sparse_asset_group()
        findings = audit_creative_quality([ag])
        cq_005 = [f for f in findings if f.rule_id == "CHECK_CQ_005"]
        assert len(cq_005) == 1

    def test_no_cta_flagged(self) -> None:
        ag = make_low_quality_asset_group()
        # Override to remove CTA words
        for asset in ag.assets:
            if asset.text:
                asset.text = "Premium footwear available"
        findings = audit_creative_quality([ag])
        cq_006 = [f for f in findings if f.rule_id == "CHECK_CQ_006"]
        assert len(cq_006) == 1

    def test_cta_present_no_flag(self) -> None:
        ag = make_complete_asset_group()
        findings = audit_creative_quality([ag])
        cq_006 = [f for f in findings if f.rule_id == "CHECK_CQ_006"]
        assert len(cq_006) == 0

    def test_paused_groups_skipped(self) -> None:
        from tests.fixtures.mock_asset_group_data import make_paused_asset_group
        ag = make_paused_asset_group()
        findings = audit_creative_quality([ag])
        assert len(findings) == 0


class TestJaccardSimilarity:
    def test_identical_strings(self) -> None:
        sim = _average_jaccard_similarity(["hello world", "hello world"])
        assert sim == 1.0

    def test_different_strings(self) -> None:
        sim = _average_jaccard_similarity(["hello world", "foo bar baz"])
        assert sim == 0.0

    def test_partial_overlap(self) -> None:
        sim = _average_jaccard_similarity(["red shoes sale", "blue shoes sale"])
        assert 0.3 < sim < 0.8

    def test_single_string(self) -> None:
        sim = _average_jaccard_similarity(["only one"])
        assert sim == 0.0
