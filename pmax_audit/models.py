"""Pydantic models for audit data structures."""

from __future__ import annotations

from datetime import date
from enum import Enum

from pydantic import BaseModel, Field


class Severity(str, Enum):
    """Severity level for audit findings."""

    ERROR = "ERROR"
    WARNING = "WARNING"
    INFO = "INFO"


class ScoreBand(str, Enum):
    """Score band classification."""

    EXCELLENT = "Excellent"
    GOOD = "Good"
    NEEDS_WORK = "Needs Work"
    CRITICAL = "Critical Issues"


class Dimension(str, Enum):
    """Audit dimension categories."""

    ASSET_GROUPS = "Asset Group Completeness"
    CREATIVE_QUALITY = "Creative Quality"
    AUDIENCE_SIGNALS = "Audience Signals"
    BUDGET_BIDDING = "Budget & Bidding"
    CANNIBALIZATION = "Search Cannibalization"


# --- Raw data models from fetcher ---


class CampaignData(BaseModel):
    """Raw campaign data from the Google Ads API."""

    id: int
    name: str
    status: str
    bidding_strategy_type: str
    budget_amount_micros: int = 0
    cost_micros: int = 0
    conversions: float = 0.0
    impressions: int = 0


class AssetData(BaseModel):
    """A single asset within an asset group."""

    id: int
    field_type: str
    asset_type: str
    text: str | None = None
    image_url: str | None = None
    youtube_video_id: str | None = None


class AssetGroupData(BaseModel):
    """Raw asset group data from the Google Ads API."""

    id: int
    name: str
    status: str
    campaign_id: int
    campaign_name: str
    final_urls: list[str] = Field(default_factory=list)
    ad_strength: str = "UNSPECIFIED"
    assets: list[AssetData] = Field(default_factory=list)
    audience_signals: list[str] = Field(default_factory=list)
    search_themes: list[str] = Field(default_factory=list)
    has_customer_list: bool = False


class SearchTermData(BaseModel):
    """Search term data from Search campaigns."""

    campaign_id: int
    campaign_name: str
    search_term: str
    impressions: int = 0
    landing_page_url: str = ""


class AccountData(BaseModel):
    """All fetched data for an account."""

    account_id: str
    account_name: str
    pmax_campaigns: list[CampaignData] = Field(default_factory=list)
    asset_groups: list[AssetGroupData] = Field(default_factory=list)
    search_campaigns: list[CampaignData] = Field(default_factory=list)
    search_terms: list[SearchTermData] = Field(default_factory=list)


# --- Audit result models ---


class AuditFinding(BaseModel):
    """A single audit finding."""

    rule_id: str
    severity: Severity
    dimension: Dimension
    message: str
    campaign_name: str
    asset_group_name: str | None = None
    recommendation: str = ""


class DimensionScore(BaseModel):
    """Score for a single audit dimension."""

    dimension: Dimension
    score: int
    band: ScoreBand
    finding_count: int


class SummaryStats(BaseModel):
    """Summary statistics for the audit."""

    total_campaigns: int = 0
    total_asset_groups: int = 0
    total_findings: int = 0
    errors: int = 0
    warnings: int = 0
    infos: int = 0


class AuditReport(BaseModel):
    """Complete audit report."""

    account_id: str
    account_name: str
    audit_date: date
    tool_version: str
    campaigns_audited: int
    overall_score: int
    overall_band: ScoreBand
    dimension_scores: list[DimensionScore]
    findings: list[AuditFinding]
    summary_stats: SummaryStats


def classify_band(score: int) -> ScoreBand:
    """Classify a numeric score into a band."""
    if score >= 90:
        return ScoreBand.EXCELLENT
    if score >= 75:
        return ScoreBand.GOOD
    if score >= 60:
        return ScoreBand.NEEDS_WORK
    return ScoreBand.CRITICAL
