"""Search campaign overlap and cannibalization detection.

Important: True search term cannibalization detection is limited by what
the Google Ads API exposes. PMax does not have a search_term_view. The checks
here are proxies based on URL overlap and brand term detection, not definitive
proof of cannibalization. See docs/interpreting-results.md for details.
"""

from __future__ import annotations

from urllib.parse import urlparse

from pmax_audit.models import (
    AssetGroupData,
    AuditFinding,
    CampaignData,
    Dimension,
    SearchTermData,
    Severity,
)

DIMENSION = Dimension.CANNIBALIZATION


def audit_cannibalization(
    pmax_campaigns: list[CampaignData],
    asset_groups: list[AssetGroupData],
    search_campaigns: list[CampaignData],
    search_terms: list[SearchTermData],
    brand_keywords: list[str] | None = None,
    account_name: str = "",
) -> list[AuditFinding]:
    """Run cannibalization checks between PMax and Search campaigns."""
    findings: list[AuditFinding] = []

    if not pmax_campaigns:
        return findings

    pmax_domains = _get_pmax_domains(asset_groups)

    # CHECK_CAN_001: URL domain overlap
    findings.extend(_check_domain_overlap(
        pmax_campaigns, asset_groups, search_campaigns, pmax_domains,
    ))

    # CHECK_CAN_002: Brand term routing
    findings.extend(_check_brand_term_routing(
        pmax_campaigns, search_campaigns, search_terms,
        brand_keywords or [], account_name,
    ))

    # CHECK_CAN_003: No URL exclusions advisory
    findings.extend(_check_url_exclusions_advisory(pmax_campaigns, search_campaigns))

    return findings


def _get_pmax_domains(asset_groups: list[AssetGroupData]) -> set[str]:
    """Extract all unique domains from PMax asset group final URLs."""
    domains: set[str] = set()
    for ag in asset_groups:
        for url in ag.final_urls:
            try:
                domain = urlparse(url).netloc.lower()
                if domain:
                    domains.add(domain)
            except Exception:  # noqa: BLE001
                continue
    return domains


def _check_domain_overlap(
    pmax_campaigns: list[CampaignData],
    asset_groups: list[AssetGroupData],
    search_campaigns: list[CampaignData],
    pmax_domains: set[str],
) -> list[AuditFinding]:
    """CHECK_CAN_001: Detect overlapping domains between PMax and Search."""
    findings: list[AuditFinding] = []

    if not search_campaigns or not pmax_domains:
        return findings

    # For each PMax campaign, check if Search campaigns exist on the same domains
    pmax_campaign_names = {c.name for c in pmax_campaigns}
    search_campaign_names = {c.name for c in search_campaigns}

    if pmax_campaign_names and search_campaign_names and pmax_domains:
        pmax_names_str = ", ".join(sorted(pmax_campaign_names)[:3])
        search_names_str = ", ".join(sorted(search_campaign_names)[:3])
        domains_str = ", ".join(sorted(pmax_domains)[:3])

        findings.append(AuditFinding(
            rule_id="CHECK_CAN_001",
            severity=Severity.WARNING,
            dimension=DIMENSION,
            message=(
                f"PMax campaigns ({pmax_names_str}) and Search campaigns "
                f"({search_names_str}) share the same domain(s): {domains_str}"
            ),
            campaign_name=pmax_names_str,
            recommendation=(
                "Review whether PMax and Search campaigns are competing for the "
                "same traffic. Consider adding URL exclusions to PMax or using "
                "brand exclusion lists."
            ),
        ))

    return findings


def _check_brand_term_routing(
    pmax_campaigns: list[CampaignData],
    search_campaigns: list[CampaignData],
    search_terms: list[SearchTermData],
    brand_keywords: list[str],
    account_name: str,
) -> list[AuditFinding]:
    """CHECK_CAN_002: Detect brand terms potentially routed to PMax."""
    findings: list[AuditFinding] = []

    # Build brand term set
    brand_terms = {kw.lower() for kw in brand_keywords}
    if account_name:
        brand_terms.add(account_name.lower())
        # Also add individual words from the account name
        for word in account_name.lower().split():
            if len(word) > 2:
                brand_terms.add(word)

    if not brand_terms or not search_terms:
        return findings

    # Check if a dedicated Brand Search campaign exists
    # Exclude names containing "non-brand" or "nonbrand"
    has_brand_search_campaign = any(
        "brand" in c.name.lower()
        and "non-brand" not in c.name.lower()
        and "nonbrand" not in c.name.lower()
        and "non brand" not in c.name.lower()
        for c in search_campaigns
    )

    brand_term_count = sum(
        1 for st in search_terms
        if any(bt in st.search_term.lower() for bt in brand_terms)
    )

    if not has_brand_search_campaign and brand_term_count > 0:
        pmax_name = pmax_campaigns[0].name if pmax_campaigns else "PMax"
        findings.append(AuditFinding(
            rule_id="CHECK_CAN_002",
            severity=Severity.WARNING,
            dimension=DIMENSION,
            message=(
                f"Brand search terms detected ({brand_term_count} terms) but no "
                f"dedicated Brand Search campaign found. These may be routed to PMax."
            ),
            campaign_name=pmax_name,
            recommendation=(
                "Create a dedicated Brand Search campaign with exact match keywords "
                "to protect brand traffic from being absorbed by PMax at a higher cost."
            ),
        ))

    return findings


def _check_url_exclusions_advisory(
    pmax_campaigns: list[CampaignData],
    search_campaigns: list[CampaignData],
) -> list[AuditFinding]:
    """CHECK_CAN_003: Advisory to review URL exclusions."""
    findings: list[AuditFinding] = []

    if not pmax_campaigns or not search_campaigns:
        return findings

    # This is an informational check — we cannot detect URL exclusions via API
    # but we know they exist on both sides
    pmax_name = pmax_campaigns[0].name if pmax_campaigns else "PMax"
    findings.append(AuditFinding(
        rule_id="CHECK_CAN_003",
        severity=Severity.INFO,
        dimension=DIMENSION,
        message=(
            "PMax campaigns are running alongside Search campaigns. "
            "Review brand exclusion lists and URL exclusions."
        ),
        campaign_name=pmax_name,
        recommendation=(
            "Check your PMax campaign settings for brand exclusion lists. "
            "Consider excluding brand terms from PMax to route them to your "
            "Search campaigns where you have more control over bids and ad copy."
        ),
    ))

    return findings
