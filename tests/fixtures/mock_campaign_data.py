"""Realistic mock campaign data for tests."""

from pmax_audit.models import CampaignData


def make_healthy_pmax_campaign() -> CampaignData:
    """A well-configured PMax campaign with good metrics."""
    return CampaignData(
        id=12345678901,
        name="Acme | PMax | All Products",
        status="ENABLED",
        bidding_strategy_type="TARGET_CPA",
        budget_amount_micros=50_000_000,  # $50/day
        cost_micros=1_200_000_000,  # $1,200 spend
        conversions=45.0,
        impressions=85_000,
    )


def make_underfunded_pmax_campaign() -> CampaignData:
    """A PMax campaign with too-low budget and no conversions."""
    return CampaignData(
        id=12345678902,
        name="Acme | PMax | Test Campaign",
        status="ENABLED",
        bidding_strategy_type="MAXIMIZE_CONVERSIONS",
        budget_amount_micros=5_000_000,  # $5/day
        cost_micros=150_000_000,  # $150 spend
        conversions=0.0,
        impressions=12_000,
    )


def make_maximize_clicks_campaign() -> CampaignData:
    """A PMax campaign wrongly using Maximize Clicks."""
    return CampaignData(
        id=12345678903,
        name="Acme | PMax | Maximize Clicks Mistake",
        status="ENABLED",
        bidding_strategy_type="MAXIMIZE_CLICKS",
        budget_amount_micros=30_000_000,
        cost_micros=800_000_000,
        conversions=12.0,
        impressions=50_000,
    )


def make_max_conv_value_campaign() -> CampaignData:
    """A PMax campaign using Maximize Conversion Value without tROAS."""
    return CampaignData(
        id=12345678904,
        name="Acme | PMax | Revenue Focus",
        status="ENABLED",
        bidding_strategy_type="MAXIMIZE_CONVERSION_VALUE",
        budget_amount_micros=100_000_000,
        cost_micros=2_500_000_000,
        conversions=85.0,
        impressions=200_000,
    )


def make_search_campaign() -> CampaignData:
    """An active Search campaign for cannibalization testing."""
    return CampaignData(
        id=99887766001,
        name="Acme | Search | Non-Brand",
        status="ENABLED",
        bidding_strategy_type="TARGET_CPA",
        budget_amount_micros=40_000_000,
        cost_micros=950_000_000,
        conversions=55.0,
        impressions=120_000,
    )


def make_brand_search_campaign() -> CampaignData:
    """A dedicated Brand Search campaign."""
    return CampaignData(
        id=99887766002,
        name="Acme | Search | Brand",
        status="ENABLED",
        bidding_strategy_type="TARGET_CPA",
        budget_amount_micros=20_000_000,
        cost_micros=300_000_000,
        conversions=120.0,
        impressions=95_000,
    )
