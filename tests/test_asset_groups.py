"""Tests for asset group completeness audit."""

from pmax_audit.audits.asset_groups import audit_asset_groups
from tests.fixtures.mock_asset_group_data import (
    make_complete_asset_group,
    make_no_url_asset_group,
    make_paused_asset_group,
    make_sparse_asset_group,
)


class TestAssetGroupCompleteness:
    def test_complete_group_no_errors(self) -> None:
        ag = make_complete_asset_group()
        findings = audit_asset_groups([ag])
        errors = [f for f in findings if f.severity.value == "ERROR"]
        assert len(errors) == 0

    def test_sparse_group_below_minimum(self) -> None:
        ag = make_sparse_asset_group()
        findings = audit_asset_groups([ag])
        ag_001 = [f for f in findings if f.rule_id == "CHECK_AG_001"]
        # Missing: headlines (have 2, need 3), descriptions (have 1, need 2),
        # landscape images (0, need 1), square images (0, need 1), logos (0, need 1),
        # long headlines (0, need 1)
        assert len(ag_001) >= 4

    def test_sparse_group_below_recommended(self) -> None:
        ag = make_sparse_asset_group()
        findings = audit_asset_groups([ag])
        # Some asset types are above minimum but below recommended
        assert any(f.rule_id in ("CHECK_AG_001", "CHECK_AG_002") for f in findings)

    def test_no_final_url(self) -> None:
        ag = make_no_url_asset_group()
        findings = audit_asset_groups([ag])
        ag_003 = [f for f in findings if f.rule_id == "CHECK_AG_003"]
        assert len(ag_003) == 1

    def test_poor_ad_strength(self) -> None:
        ag = make_sparse_asset_group()
        assert ag.ad_strength == "POOR"
        findings = audit_asset_groups([ag])
        ag_005 = [f for f in findings if f.rule_id == "CHECK_AG_005"]
        assert len(ag_005) == 1

    def test_good_ad_strength_info(self) -> None:
        ag = make_complete_asset_group()
        ag.ad_strength = "GOOD"
        findings = audit_asset_groups([ag])
        ag_006 = [f for f in findings if f.rule_id == "CHECK_AG_006"]
        assert len(ag_006) == 1
        assert ag_006[0].severity.value == "INFO"

    def test_excellent_ad_strength_no_finding(self) -> None:
        ag = make_complete_asset_group()
        assert ag.ad_strength == "EXCELLENT"
        findings = audit_asset_groups([ag])
        ag_005 = [f for f in findings if f.rule_id in ("CHECK_AG_005", "CHECK_AG_006")]
        assert len(ag_005) == 0

    def test_paused_group_flagged(self) -> None:
        ag = make_paused_asset_group()
        findings = audit_asset_groups([ag])
        ag_007 = [f for f in findings if f.rule_id == "CHECK_AG_007"]
        assert len(ag_007) == 1
        assert ag_007[0].severity.value == "INFO"

    def test_all_findings_have_recommendations(self) -> None:
        ag = make_sparse_asset_group()
        findings = audit_asset_groups([ag])
        assert all(f.recommendation for f in findings)
