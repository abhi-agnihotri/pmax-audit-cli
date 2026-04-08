"""Creative diversity and coverage audit."""

from __future__ import annotations

from pmax_audit.models import (
    AssetGroupData,
    AuditFinding,
    Dimension,
    Severity,
)

DIMENSION = Dimension.CREATIVE_QUALITY

CTA_WORDS = {
    "get", "buy", "shop", "learn", "discover", "try", "start",
    "book", "download", "sign up", "request", "claim",
}

SIMILARITY_THRESHOLD = 0.6
MIN_HEADLINE_LENGTH = 20
MIN_DESCRIPTION_LENGTH = 50
MIN_BRAND_HEADLINES = 2


def audit_creative_quality(
    asset_groups: list[AssetGroupData],
    brand_name: str = "",
) -> list[AuditFinding]:
    """Run creative quality checks across all asset groups."""
    findings: list[AuditFinding] = []

    for ag in asset_groups:
        if ag.status == "PAUSED":
            continue
        findings.extend(_check_single_group(ag, brand_name))

    return findings


def _check_single_group(ag: AssetGroupData, brand_name: str) -> list[AuditFinding]:
    """Run creative quality checks on a single asset group."""
    findings: list[AuditFinding] = []

    headlines = [a.text for a in ag.assets if a.field_type == "HEADLINE" and a.text]
    descriptions = [a.text for a in ag.assets if a.field_type == "DESCRIPTION" and a.text]
    videos = [a for a in ag.assets if a.field_type == "YOUTUBE_VIDEO"]

    # CHECK_CQ_001: Headline similarity
    if len(headlines) >= 2:
        avg_sim = _average_jaccard_similarity(headlines)
        if avg_sim > SIMILARITY_THRESHOLD:
            findings.append(AuditFinding(
                rule_id="CHECK_CQ_001",
                severity=Severity.WARNING,
                dimension=DIMENSION,
                message=(
                    f"Asset group '{ag.name}': headlines are too similar "
                    f"(average similarity: {avg_sim:.0%})"
                ),
                campaign_name=ag.campaign_name,
                asset_group_name=ag.name,
                recommendation="Write more diverse headlines with different angles, benefits, or CTAs.",
            ))

    # CHECK_CQ_002: No video assets
    if not videos:
        findings.append(AuditFinding(
            rule_id="CHECK_CQ_002",
            severity=Severity.WARNING,
            dimension=DIMENSION,
            message=f"Asset group '{ag.name}' has no video assets",
            campaign_name=ag.campaign_name,
            asset_group_name=ag.name,
            recommendation=(
                "Add at least one YouTube video. Google gives preference to "
                "asset groups with video, and will auto-generate low-quality video if none is provided."
            ),
        ))

    # CHECK_CQ_003: Brand name reinforcement
    if brand_name and headlines:
        brand_lower = brand_name.lower()
        brand_count = sum(1 for h in headlines if brand_lower in h.lower())
        if brand_count < MIN_BRAND_HEADLINES:
            findings.append(AuditFinding(
                rule_id="CHECK_CQ_003",
                severity=Severity.INFO,
                dimension=DIMENSION,
                message=(
                    f"Asset group '{ag.name}': only {brand_count} of "
                    f"{len(headlines)} headlines contain the brand name"
                ),
                campaign_name=ag.campaign_name,
                asset_group_name=ag.name,
                recommendation=f"Include '{brand_name}' in at least {MIN_BRAND_HEADLINES} headlines for brand reinforcement.",
            ))

    # CHECK_CQ_004: Short descriptions
    if descriptions:
        avg_desc_len = sum(len(d) for d in descriptions) / len(descriptions)
        if avg_desc_len < MIN_DESCRIPTION_LENGTH:
            findings.append(AuditFinding(
                rule_id="CHECK_CQ_004",
                severity=Severity.WARNING,
                dimension=DIMENSION,
                message=(
                    f"Asset group '{ag.name}': average description length is "
                    f"{avg_desc_len:.0f} chars (recommended: {MIN_DESCRIPTION_LENGTH}+)"
                ),
                campaign_name=ag.campaign_name,
                asset_group_name=ag.name,
                recommendation="Write longer, more detailed descriptions that highlight key benefits.",
            ))

    # CHECK_CQ_005: Short headlines
    if headlines:
        avg_hl_len = sum(len(h) for h in headlines) / len(headlines)
        if avg_hl_len < MIN_HEADLINE_LENGTH:
            findings.append(AuditFinding(
                rule_id="CHECK_CQ_005",
                severity=Severity.WARNING,
                dimension=DIMENSION,
                message=(
                    f"Asset group '{ag.name}': average headline length is "
                    f"{avg_hl_len:.0f} chars (recommended: {MIN_HEADLINE_LENGTH}+)"
                ),
                campaign_name=ag.campaign_name,
                asset_group_name=ag.name,
                recommendation="Use the full character limit for headlines to provide more context.",
            ))

    # CHECK_CQ_006: No CTA language
    all_text = " ".join(headlines + descriptions).lower()
    has_cta = any(cta in all_text for cta in CTA_WORDS)
    if not has_cta and (headlines or descriptions):
        findings.append(AuditFinding(
            rule_id="CHECK_CQ_006",
            severity=Severity.WARNING,
            dimension=DIMENSION,
            message=f"Asset group '{ag.name}': no call-to-action language detected in headlines or descriptions",
            campaign_name=ag.campaign_name,
            asset_group_name=ag.name,
            recommendation="Add CTA words like 'Shop', 'Get', 'Discover', or 'Learn More' to drive action.",
        ))

    return findings


def _jaccard_similarity(a: str, b: str) -> float:
    """Compute Jaccard similarity between two strings based on word tokens."""
    set_a = set(a.lower().split())
    set_b = set(b.lower().split())
    if not set_a or not set_b:
        return 0.0
    intersection = set_a & set_b
    union = set_a | set_b
    return len(intersection) / len(union)


def _average_jaccard_similarity(texts: list[str]) -> float:
    """Compute average pairwise Jaccard similarity across all texts."""
    if len(texts) < 2:
        return 0.0

    total = 0.0
    pairs = 0
    for i in range(len(texts)):
        for j in range(i + 1, len(texts)):
            total += _jaccard_similarity(texts[i], texts[j])
            pairs += 1

    return total / pairs if pairs > 0 else 0.0
