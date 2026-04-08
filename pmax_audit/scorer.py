"""Aggregate scoring engine for PMax audits."""

from __future__ import annotations

from pmax_audit.models import (
    AuditFinding,
    Dimension,
    DimensionScore,
    Severity,
    classify_band,
)

# Scoring weights per dimension (must sum to 1.0)
DIMENSION_WEIGHTS: dict[Dimension, float] = {
    Dimension.ASSET_GROUPS: 0.25,
    Dimension.CREATIVE_QUALITY: 0.20,
    Dimension.AUDIENCE_SIGNALS: 0.25,
    Dimension.BUDGET_BIDDING: 0.20,
    Dimension.CANNIBALIZATION: 0.10,
}

# Point deductions per severity level
SEVERITY_POINTS: dict[Severity, int] = {
    Severity.ERROR: 10,
    Severity.WARNING: 5,
    Severity.INFO: 2,
}


def score_findings(findings: list[AuditFinding]) -> list[DimensionScore]:
    """Compute a score for each audit dimension based on findings.

    Each dimension starts at 100 and loses points per finding.
    Scores are floored at 0.
    """
    # Group findings by dimension
    by_dimension: dict[Dimension, list[AuditFinding]] = {}
    for dim in Dimension:
        by_dimension[dim] = []

    for finding in findings:
        by_dimension[finding.dimension].append(finding)

    scores: list[DimensionScore] = []
    for dim in Dimension:
        dim_findings = by_dimension[dim]
        raw_score = 100

        for f in dim_findings:
            raw_score -= SEVERITY_POINTS.get(f.severity, 0)

        final_score = max(0, raw_score)
        scores.append(DimensionScore(
            dimension=dim,
            score=final_score,
            band=classify_band(final_score),
            finding_count=len(dim_findings),
        ))

    return scores


def compute_overall_score(dimension_scores: list[DimensionScore]) -> int:
    """Compute the weighted overall score from dimension scores."""
    total = 0.0
    for ds in dimension_scores:
        weight = DIMENSION_WEIGHTS.get(ds.dimension, 0.0)
        total += ds.score * weight

    return max(0, min(100, round(total)))
