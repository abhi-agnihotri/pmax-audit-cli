"""Tests for the scoring engine."""

from pmax_audit.models import AuditFinding, Dimension, Severity
from pmax_audit.scorer import compute_overall_score, score_findings


def _make_finding(
    dimension: Dimension, severity: Severity, rule_id: str = "TEST",
) -> AuditFinding:
    return AuditFinding(
        rule_id=rule_id,
        severity=severity,
        dimension=dimension,
        message="Test finding",
        campaign_name="Test Campaign",
    )


class TestScoreFindings:
    def test_no_findings_perfect_score(self) -> None:
        scores = score_findings([])
        for ds in scores:
            assert ds.score == 100
            assert ds.band.value == "Excellent"
            assert ds.finding_count == 0

    def test_single_error_deducts_10(self) -> None:
        findings = [_make_finding(Dimension.ASSET_GROUPS, Severity.ERROR)]
        scores = score_findings(findings)
        ag_score = next(s for s in scores if s.dimension == Dimension.ASSET_GROUPS)
        assert ag_score.score == 90

    def test_single_warning_deducts_5(self) -> None:
        findings = [_make_finding(Dimension.CREATIVE_QUALITY, Severity.WARNING)]
        scores = score_findings(findings)
        cq_score = next(s for s in scores if s.dimension == Dimension.CREATIVE_QUALITY)
        assert cq_score.score == 95

    def test_single_info_deducts_2(self) -> None:
        findings = [_make_finding(Dimension.AUDIENCE_SIGNALS, Severity.INFO)]
        scores = score_findings(findings)
        as_score = next(s for s in scores if s.dimension == Dimension.AUDIENCE_SIGNALS)
        assert as_score.score == 98

    def test_score_floors_at_zero(self) -> None:
        findings = [
            _make_finding(Dimension.ASSET_GROUPS, Severity.ERROR)
            for _ in range(15)
        ]
        scores = score_findings(findings)
        ag_score = next(s for s in scores if s.dimension == Dimension.ASSET_GROUPS)
        assert ag_score.score == 0

    def test_band_classification(self) -> None:
        # 1 error = 90 = Excellent
        scores = score_findings([
            _make_finding(Dimension.ASSET_GROUPS, Severity.ERROR),
        ])
        ag = next(s for s in scores if s.dimension == Dimension.ASSET_GROUPS)
        assert ag.band.value == "Excellent"

        # 3 errors = 70 = Needs Work
        scores = score_findings([
            _make_finding(Dimension.BUDGET_BIDDING, Severity.ERROR)
            for _ in range(3)
        ])
        bb = next(s for s in scores if s.dimension == Dimension.BUDGET_BIDDING)
        assert bb.band.value == "Needs Work"

    def test_finding_count_tracked(self) -> None:
        findings = [
            _make_finding(Dimension.ASSET_GROUPS, Severity.ERROR),
            _make_finding(Dimension.ASSET_GROUPS, Severity.WARNING),
            _make_finding(Dimension.CREATIVE_QUALITY, Severity.INFO),
        ]
        scores = score_findings(findings)
        ag = next(s for s in scores if s.dimension == Dimension.ASSET_GROUPS)
        cq = next(s for s in scores if s.dimension == Dimension.CREATIVE_QUALITY)
        assert ag.finding_count == 2
        assert cq.finding_count == 1

    def test_other_dimensions_unaffected(self) -> None:
        findings = [_make_finding(Dimension.ASSET_GROUPS, Severity.ERROR)]
        scores = score_findings(findings)
        cq = next(s for s in scores if s.dimension == Dimension.CREATIVE_QUALITY)
        assert cq.score == 100


class TestOverallScore:
    def test_perfect_overall(self) -> None:
        scores = score_findings([])
        overall = compute_overall_score(scores)
        assert overall == 100

    def test_weighted_calculation(self) -> None:
        findings = [
            _make_finding(Dimension.ASSET_GROUPS, Severity.ERROR)
            for _ in range(10)
        ]
        scores = score_findings(findings)
        overall = compute_overall_score(scores)
        # Asset Groups weight is 0.25, score is 0 -> 0 * 0.25 = 0
        # All others are 100 -> 100 * 0.75 = 75
        assert overall == 75

    def test_overall_clamped_to_100(self) -> None:
        scores = score_findings([])
        overall = compute_overall_score(scores)
        assert overall <= 100
