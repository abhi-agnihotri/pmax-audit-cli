"""Audience signal audit."""

from __future__ import annotations

from pmax_audit.models import (
    AssetGroupData,
    AuditFinding,
    Dimension,
    Severity,
)

DIMENSION = Dimension.AUDIENCE_SIGNALS
MIN_SIGNALS = 2


def audit_audience_signals(asset_groups: list[AssetGroupData]) -> list[AuditFinding]:
    """Run audience signal checks across all asset groups."""
    findings: list[AuditFinding] = []

    for ag in asset_groups:
        if ag.status == "PAUSED":
            continue
        findings.extend(_check_single_group(ag))

    return findings


def _check_single_group(ag: AssetGroupData) -> list[AuditFinding]:
    """Run audience signal checks on a single asset group."""
    findings: list[AuditFinding] = []
    signal_count = len(ag.audience_signals)

    # CHECK_AS_001: No audience signals
    if signal_count == 0:
        findings.append(AuditFinding(
            rule_id="CHECK_AS_001",
            severity=Severity.ERROR,
            dimension=DIMENSION,
            message=f"Asset group '{ag.name}' has no audience signals set",
            campaign_name=ag.campaign_name,
            asset_group_name=ag.name,
            recommendation=(
                "Add audience signals to guide Google's automation. "
                "Include custom segments, your data, or interest-based audiences."
            ),
        ))
    # CHECK_AS_002: Too few signals
    elif signal_count < MIN_SIGNALS:
        findings.append(AuditFinding(
            rule_id="CHECK_AS_002",
            severity=Severity.WARNING,
            dimension=DIMENSION,
            message=(
                f"Asset group '{ag.name}' has only {signal_count} audience signal(s) "
                f"(recommended: {MIN_SIGNALS}+)"
            ),
            campaign_name=ag.campaign_name,
            asset_group_name=ag.name,
            recommendation="Add more audience signals to give Google better targeting direction.",
        ))

    # CHECK_AS_003: No search themes
    if not ag.search_themes:
        findings.append(AuditFinding(
            rule_id="CHECK_AS_003",
            severity=Severity.WARNING,
            dimension=DIMENSION,
            message=f"Asset group '{ag.name}' has no search theme signals",
            campaign_name=ag.campaign_name,
            asset_group_name=ag.name,
            recommendation=(
                "Add search themes to control which queries trigger your PMax ads on Search. "
                "These are PMax's equivalent of keywords."
            ),
        ))

    # CHECK_AS_004: No customer list / first-party data
    if not ag.has_customer_list:
        findings.append(AuditFinding(
            rule_id="CHECK_AS_004",
            severity=Severity.INFO,
            dimension=DIMENSION,
            message=f"Asset group '{ag.name}' has no customer list or first-party data signal",
            campaign_name=ag.campaign_name,
            asset_group_name=ag.name,
            recommendation=(
                "Upload a customer list to use as an audience signal. "
                "First-party data significantly improves PMax targeting quality."
            ),
        ))

    return findings
