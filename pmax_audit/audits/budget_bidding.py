"""Budget and bidding strategy audit."""

from __future__ import annotations

from urllib.parse import urlparse

from pmax_audit.models import (
    AssetGroupData,
    AuditFinding,
    CampaignData,
    Dimension,
    Severity,
)

DIMENSION = Dimension.BUDGET_BIDDING
MIN_DAILY_BUDGET_MICROS = 10_000_000  # $10 in micros
MIN_CONVERSIONS_VIABLE = 30


def audit_budget_bidding(
    campaigns: list[CampaignData],
    asset_groups: list[AssetGroupData],
) -> list[AuditFinding]:
    """Run budget and bidding checks across all PMax campaigns."""
    findings: list[AuditFinding] = []

    for campaign in campaigns:
        findings.extend(_check_single_campaign(campaign))

    # CHECK_BB_007: Multiple PMax campaigns competing
    findings.extend(_check_internal_competition(campaigns, asset_groups))

    return findings


def _check_single_campaign(campaign: CampaignData) -> list[AuditFinding]:
    """Run budget and bidding checks on a single campaign."""
    findings: list[AuditFinding] = []
    strategy = campaign.bidding_strategy_type.upper()

    # CHECK_BB_001: Maximize Clicks
    if strategy == "MAXIMIZE_CLICKS":
        findings.append(AuditFinding(
            rule_id="CHECK_BB_001",
            severity=Severity.WARNING,
            dimension=DIMENSION,
            message=f"Campaign '{campaign.name}' is using Maximize Clicks bidding",
            campaign_name=campaign.name,
            recommendation=(
                "PMax campaigns work best with conversion-based bidding. "
                "Switch to Maximize Conversions or Maximize Conversion Value."
            ),
        ))

    # CHECK_BB_002: Maximize Conversions without Target CPA
    if strategy == "MAXIMIZE_CONVERSIONS":
        findings.append(AuditFinding(
            rule_id="CHECK_BB_002",
            severity=Severity.WARNING,
            dimension=DIMENSION,
            message=f"Campaign '{campaign.name}' uses Maximize Conversions with no Target CPA",
            campaign_name=campaign.name,
            recommendation=(
                "Set a Target CPA to constrain spend. Without it, Google may "
                "spend aggressively to maximize volume regardless of efficiency."
            ),
        ))

    # CHECK_BB_003: Maximize Conversion Value without Target ROAS
    if strategy == "MAXIMIZE_CONVERSION_VALUE":
        findings.append(AuditFinding(
            rule_id="CHECK_BB_003",
            severity=Severity.WARNING,
            dimension=DIMENSION,
            message=f"Campaign '{campaign.name}' uses Maximize Conversion Value with no Target ROAS",
            campaign_name=campaign.name,
            recommendation=(
                "Set a Target ROAS to prevent unconstrained spend. "
                "Without a floor, Google optimizes for revenue volume without regard to efficiency."
            ),
        ))

    # CHECK_BB_004: Low daily budget
    if campaign.budget_amount_micros < MIN_DAILY_BUDGET_MICROS:
        budget_usd = campaign.budget_amount_micros / 1_000_000
        findings.append(AuditFinding(
            rule_id="CHECK_BB_004",
            severity=Severity.WARNING,
            dimension=DIMENSION,
            message=(
                f"Campaign '{campaign.name}' daily budget is ${budget_usd:.2f} "
                f"(below the recommended $10 minimum)"
            ),
            campaign_name=campaign.name,
            recommendation=(
                "Increase the daily budget to at least $10. PMax needs sufficient budget "
                "to test across channels and optimize effectively."
            ),
        ))

    # CHECK_BB_005: Zero conversions
    if campaign.conversions == 0:
        findings.append(AuditFinding(
            rule_id="CHECK_BB_005",
            severity=Severity.ERROR,
            dimension=DIMENSION,
            message=f"Campaign '{campaign.name}' has 0 conversions in the lookback period",
            campaign_name=campaign.name,
            recommendation=(
                "The smart bidding strategy has no conversion signal to optimize against. "
                "Check your conversion tracking setup and landing page experience."
            ),
        ))
    # CHECK_BB_006: Insufficient conversions
    elif campaign.conversions < MIN_CONVERSIONS_VIABLE:
        findings.append(AuditFinding(
            rule_id="CHECK_BB_006",
            severity=Severity.WARNING,
            dimension=DIMENSION,
            message=(
                f"Campaign '{campaign.name}' has only {campaign.conversions:.0f} conversions "
                f"in the lookback period (recommended: {MIN_CONVERSIONS_VIABLE}+)"
            ),
            campaign_name=campaign.name,
            recommendation=(
                "Smart bidding needs ~30 conversions per month to optimize reliably. "
                "Consider broader conversion actions or increasing budget."
            ),
        ))

    return findings


def _check_internal_competition(
    campaigns: list[CampaignData],
    asset_groups: list[AssetGroupData],
) -> list[AuditFinding]:
    """CHECK_BB_007: Detect multiple PMax campaigns potentially competing."""
    findings: list[AuditFinding] = []

    if len(campaigns) < 2:
        return findings

    # Group asset group URLs by campaign
    campaign_domains: dict[str, set[str]] = {}
    for ag in asset_groups:
        for url in ag.final_urls:
            try:
                domain = urlparse(url).netloc
                campaign_domains.setdefault(ag.campaign_name, set()).add(domain)
            except Exception:  # noqa: BLE001
                continue

    # Find campaigns targeting the same domains
    campaign_names = list(campaign_domains.keys())
    for i in range(len(campaign_names)):
        for j in range(i + 1, len(campaign_names)):
            name_a = campaign_names[i]
            name_b = campaign_names[j]
            shared = campaign_domains.get(name_a, set()) & campaign_domains.get(name_b, set())
            if shared:
                findings.append(AuditFinding(
                    rule_id="CHECK_BB_007",
                    severity=Severity.WARNING,
                    dimension=DIMENSION,
                    message=(
                        f"Campaigns '{name_a}' and '{name_b}' both target the "
                        f"same domain(s): {', '.join(sorted(shared))}"
                    ),
                    campaign_name=name_a,
                    recommendation=(
                        "Multiple PMax campaigns targeting the same URLs compete against "
                        "each other internally. Consider consolidating or using URL exclusions."
                    ),
                ))

    return findings
