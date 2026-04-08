"""Asset group completeness audit."""

from __future__ import annotations

import validators

from pmax_audit.models import (
    AssetGroupData,
    AuditFinding,
    Dimension,
    Severity,
)

# Google's recommended asset counts per asset group
# (field_type, minimum, recommended)
ASSET_THRESHOLDS: dict[str, tuple[int, int]] = {
    "HEADLINE": (3, 15),
    "LONG_HEADLINE": (1, 5),
    "DESCRIPTION": (2, 5),
    "MARKETING_IMAGE": (1, 3),       # landscape
    "SQUARE_MARKETING_IMAGE": (1, 3),  # square
    "LOGO": (1, 3),
    "YOUTUBE_VIDEO": (0, 1),
}

ASSET_TYPE_LABELS: dict[str, str] = {
    "HEADLINE": "Headlines",
    "LONG_HEADLINE": "Long Headlines",
    "DESCRIPTION": "Descriptions",
    "MARKETING_IMAGE": "Landscape Images",
    "SQUARE_MARKETING_IMAGE": "Square Images",
    "LOGO": "Logos",
    "YOUTUBE_VIDEO": "Videos",
}

DIMENSION = Dimension.ASSET_GROUPS


def audit_asset_groups(asset_groups: list[AssetGroupData]) -> list[AuditFinding]:
    """Run asset group completeness checks across all asset groups."""
    findings: list[AuditFinding] = []

    for ag in asset_groups:
        findings.extend(_check_single_group(ag))

    return findings


def _check_single_group(ag: AssetGroupData) -> list[AuditFinding]:
    """Run all checks on a single asset group."""
    findings: list[AuditFinding] = []

    # CHECK_AG_007: Paused asset group
    if ag.status == "PAUSED":
        findings.append(AuditFinding(
            rule_id="CHECK_AG_007",
            severity=Severity.INFO,
            dimension=DIMENSION,
            message=f"Asset group '{ag.name}' is paused",
            campaign_name=ag.campaign_name,
            asset_group_name=ag.name,
            recommendation="Review whether this asset group should be re-enabled or removed.",
        ))

    # Count assets by field type
    asset_counts = _count_assets(ag)

    # CHECK_AG_001 / CHECK_AG_002: Asset count thresholds
    for field_type, (minimum, recommended) in ASSET_THRESHOLDS.items():
        count = asset_counts.get(field_type, 0)
        label = ASSET_TYPE_LABELS.get(field_type, field_type)

        if count < minimum:
            findings.append(AuditFinding(
                rule_id="CHECK_AG_001",
                severity=Severity.ERROR,
                dimension=DIMENSION,
                message=(
                    f"Asset group '{ag.name}' has {count} {label} "
                    f"(minimum required: {minimum})"
                ),
                campaign_name=ag.campaign_name,
                asset_group_name=ag.name,
                recommendation=f"Add at least {minimum - count} more {label.lower()} to meet the minimum requirement.",
            ))
        elif count < recommended:
            findings.append(AuditFinding(
                rule_id="CHECK_AG_002",
                severity=Severity.WARNING,
                dimension=DIMENSION,
                message=(
                    f"Asset group '{ag.name}' has {count} {label} "
                    f"(recommended: {recommended})"
                ),
                campaign_name=ag.campaign_name,
                asset_group_name=ag.name,
                recommendation=f"Add more {label.lower()} to reach the recommended count of {recommended}.",
            ))

    # CHECK_AG_003: No final URL
    if not ag.final_urls:
        findings.append(AuditFinding(
            rule_id="CHECK_AG_003",
            severity=Severity.ERROR,
            dimension=DIMENSION,
            message=f"Asset group '{ag.name}' has no final URL set",
            campaign_name=ag.campaign_name,
            asset_group_name=ag.name,
            recommendation="Set a final URL for this asset group.",
        ))
    else:
        # CHECK_AG_004: Invalid final URL
        for url in ag.final_urls:
            if not validators.url(url):
                findings.append(AuditFinding(
                    rule_id="CHECK_AG_004",
                    severity=Severity.ERROR,
                    dimension=DIMENSION,
                    message=f"Asset group '{ag.name}' has an invalid final URL: {url}",
                    campaign_name=ag.campaign_name,
                    asset_group_name=ag.name,
                    recommendation="Fix the final URL to be a valid, reachable URL.",
                ))

    # CHECK_AG_005 / CHECK_AG_006: Ad Strength
    strength = ag.ad_strength.upper()
    if strength in ("POOR", "AVERAGE"):
        findings.append(AuditFinding(
            rule_id="CHECK_AG_005",
            severity=Severity.WARNING,
            dimension=DIMENSION,
            message=f"Asset group '{ag.name}' has Ad Strength: {ag.ad_strength}",
            campaign_name=ag.campaign_name,
            asset_group_name=ag.name,
            recommendation="Improve ad strength by adding more diverse assets and unique headlines.",
        ))
    elif strength == "GOOD":
        findings.append(AuditFinding(
            rule_id="CHECK_AG_006",
            severity=Severity.INFO,
            dimension=DIMENSION,
            message=f"Asset group '{ag.name}' has Ad Strength: Good (room to reach Excellent)",
            campaign_name=ag.campaign_name,
            asset_group_name=ag.name,
            recommendation="Consider adding more headline variations and images to reach Excellent.",
        ))

    return findings


def _count_assets(ag: AssetGroupData) -> dict[str, int]:
    """Count assets by field type."""
    counts: dict[str, int] = {}
    for asset in ag.assets:
        ft = asset.field_type
        counts[ft] = counts.get(ft, 0) + 1
    return counts
