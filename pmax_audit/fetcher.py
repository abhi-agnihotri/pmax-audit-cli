"""GAQL query execution and data fetching from the Google Ads API."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from pmax_audit.models import (
    AccountData,
    AssetData,
    AssetGroupData,
    CampaignData,
    SearchTermData,
)

if TYPE_CHECKING:
    from google.ads.googleads.client import GoogleAdsClient

logger = logging.getLogger(__name__)


def fetch_account_data(
    client: GoogleAdsClient,
    account_id: str,
    *,
    campaign_ids: list[int] | None = None,
    days: int = 30,
) -> AccountData:
    """Fetch all data needed for the PMax audit.

    Returns a structured AccountData object containing campaigns,
    asset groups, assets, audience signals, and search term data.
    """
    clean_id = account_id.replace("-", "")
    ga_service = client.get_service("GoogleAdsService")

    account_name = _fetch_account_name(ga_service, clean_id)
    pmax_campaigns = _fetch_pmax_campaigns(ga_service, clean_id, days)

    if campaign_ids:
        pmax_campaigns = [c for c in pmax_campaigns if c.id in campaign_ids]

    campaign_id_set = {c.id for c in pmax_campaigns}
    asset_groups = _fetch_asset_groups(ga_service, clean_id, campaign_id_set)
    _enrich_assets(ga_service, clean_id, asset_groups)
    _enrich_audience_signals(ga_service, clean_id, asset_groups)

    search_campaigns = _fetch_search_campaigns(ga_service, clean_id, days)
    search_terms = _fetch_search_terms(ga_service, clean_id, days)

    return AccountData(
        account_id=account_id,
        account_name=account_name,
        pmax_campaigns=pmax_campaigns,
        asset_groups=asset_groups,
        search_campaigns=search_campaigns,
        search_terms=search_terms,
    )


def _fetch_account_name(ga_service: object, customer_id: str) -> str:
    """Fetch the account descriptive name."""
    query = "SELECT customer.descriptive_name FROM customer LIMIT 1"
    try:
        response = ga_service.search(customer_id=customer_id, query=query)  # type: ignore[union-attr]
        for row in response:
            return row.customer.descriptive_name
    except Exception:
        logger.warning("Could not fetch account name")
    return f"Account {customer_id}"


def _fetch_pmax_campaigns(
    ga_service: object, customer_id: str, days: int,
) -> list[CampaignData]:
    """Fetch Performance Max campaigns with metrics."""
    query = f"""
        SELECT
            campaign.id,
            campaign.name,
            campaign.status,
            campaign.bidding_strategy_type,
            campaign_budget.amount_micros,
            metrics.cost_micros,
            metrics.conversions,
            metrics.impressions
        FROM campaign
        WHERE campaign.advertising_channel_type = 'PERFORMANCE_MAX'
            AND segments.date DURING LAST_{days}_DAYS
    """

    campaigns: dict[int, CampaignData] = {}
    try:
        response = ga_service.search(customer_id=customer_id, query=query)  # type: ignore[union-attr]
        for row in response:
            cid = row.campaign.id
            if cid not in campaigns:
                campaigns[cid] = CampaignData(
                    id=cid,
                    name=row.campaign.name,
                    status=row.campaign.status.name,
                    bidding_strategy_type=row.campaign.bidding_strategy_type.name,
                    budget_amount_micros=row.campaign_budget.amount_micros,
                    cost_micros=row.metrics.cost_micros,
                    conversions=row.metrics.conversions,
                    impressions=row.metrics.impressions,
                )
            else:
                campaigns[cid].cost_micros += row.metrics.cost_micros
                campaigns[cid].conversions += row.metrics.conversions
                campaigns[cid].impressions += row.metrics.impressions
    except Exception:
        logger.exception("Failed to fetch PMax campaigns")

    return list(campaigns.values())


def _fetch_asset_groups(
    ga_service: object,
    customer_id: str,
    campaign_ids: set[int],
) -> list[AssetGroupData]:
    """Fetch asset groups for the given PMax campaigns."""
    if not campaign_ids:
        return []

    ids_str = ", ".join(str(c) for c in campaign_ids)
    query = f"""
        SELECT
            asset_group.id,
            asset_group.name,
            asset_group.status,
            asset_group.campaign,
            asset_group.ad_strength,
            campaign.id,
            campaign.name
        FROM asset_group
        WHERE campaign.id IN ({ids_str})
    """

    groups: list[AssetGroupData] = []
    try:
        response = ga_service.search(customer_id=customer_id, query=query)  # type: ignore[union-attr]
        for row in response:
            groups.append(AssetGroupData(
                id=row.asset_group.id,
                name=row.asset_group.name,
                status=row.asset_group.status.name,
                campaign_id=row.campaign.id,
                campaign_name=row.campaign.name,
                ad_strength=row.asset_group.ad_strength.name,
            ))
    except Exception:
        logger.exception("Failed to fetch asset groups")

    return groups


def _enrich_assets(
    ga_service: object,
    customer_id: str,
    asset_groups: list[AssetGroupData],
) -> None:
    """Fetch and attach assets to asset groups."""
    if not asset_groups:
        return

    group_map = {ag.id: ag for ag in asset_groups}
    ids_str = ", ".join(str(ag.id) for ag in asset_groups)

    query = f"""
        SELECT
            asset_group.id,
            asset_group_asset.field_type,
            asset.id,
            asset.type,
            asset.name,
            asset.text_asset.text,
            asset.image_asset.full_size.url,
            asset.youtube_video_asset.youtube_video_id
        FROM asset_group_asset
        WHERE asset_group.id IN ({ids_str})
    """

    try:
        response = ga_service.search(customer_id=customer_id, query=query)  # type: ignore[union-attr]
        for row in response:
            ag_id = row.asset_group.id
            if ag_id in group_map:
                asset = AssetData(
                    id=row.asset.id,
                    field_type=row.asset_group_asset.field_type.name,
                    asset_type=row.asset.type_.name if hasattr(row.asset, "type_") else row.asset.type.name,
                    text=row.asset.text_asset.text or None,
                    image_url=row.asset.image_asset.full_size.url or None,
                    youtube_video_id=row.asset.youtube_video_asset.youtube_video_id or None,
                )
                group_map[ag_id].assets.append(asset)
    except Exception:
        logger.exception("Failed to fetch assets")


def _enrich_audience_signals(
    ga_service: object,
    customer_id: str,
    asset_groups: list[AssetGroupData],
) -> None:
    """Fetch and attach audience signals to asset groups."""
    if not asset_groups:
        return

    group_map = {ag.id: ag for ag in asset_groups}
    ids_str = ", ".join(str(ag.id) for ag in asset_groups)

    query = f"""
        SELECT
            asset_group.id,
            asset_group_signal.audience_signal
        FROM asset_group_signal
        WHERE asset_group.id IN ({ids_str})
    """

    try:
        response = ga_service.search(customer_id=customer_id, query=query)  # type: ignore[union-attr]
        for row in response:
            ag_id = row.asset_group.id
            if ag_id in group_map:
                signal_str = str(row.asset_group_signal.audience_signal)
                group_map[ag_id].audience_signals.append(signal_str)
    except Exception:
        logger.exception("Failed to fetch audience signals")


def _fetch_search_campaigns(
    ga_service: object, customer_id: str, days: int,
) -> list[CampaignData]:
    """Fetch active Search campaigns for cannibalization analysis."""
    query = f"""
        SELECT
            campaign.id,
            campaign.name,
            campaign.status,
            campaign.bidding_strategy_type,
            campaign_budget.amount_micros,
            metrics.cost_micros,
            metrics.conversions,
            metrics.impressions
        FROM campaign
        WHERE campaign.advertising_channel_type = 'SEARCH'
            AND campaign.status = 'ENABLED'
            AND segments.date DURING LAST_{days}_DAYS
    """

    campaigns: dict[int, CampaignData] = {}
    try:
        response = ga_service.search(customer_id=customer_id, query=query)  # type: ignore[union-attr]
        for row in response:
            cid = row.campaign.id
            if cid not in campaigns:
                campaigns[cid] = CampaignData(
                    id=cid,
                    name=row.campaign.name,
                    status=row.campaign.status.name,
                    bidding_strategy_type=row.campaign.bidding_strategy_type.name,
                    budget_amount_micros=row.campaign_budget.amount_micros,
                    cost_micros=row.metrics.cost_micros,
                    conversions=row.metrics.conversions,
                    impressions=row.metrics.impressions,
                )
            else:
                campaigns[cid].cost_micros += row.metrics.cost_micros
                campaigns[cid].conversions += row.metrics.conversions
                campaigns[cid].impressions += row.metrics.impressions
    except Exception:
        logger.exception("Failed to fetch Search campaigns")

    return list(campaigns.values())


def _fetch_search_terms(
    ga_service: object, customer_id: str, days: int,
) -> list[SearchTermData]:
    """Fetch search term data from Search campaigns."""
    query = f"""
        SELECT
            campaign.id,
            campaign.name,
            search_term_view.search_term,
            metrics.impressions,
            segments.date
        FROM search_term_view
        WHERE campaign.advertising_channel_type = 'SEARCH'
            AND segments.date DURING LAST_{days}_DAYS
    """

    terms: list[SearchTermData] = []
    try:
        response = ga_service.search(customer_id=customer_id, query=query)  # type: ignore[union-attr]
        for row in response:
            terms.append(SearchTermData(
                campaign_id=row.campaign.id,
                campaign_name=row.campaign.name,
                search_term=row.search_term_view.search_term,
                impressions=row.metrics.impressions,
            ))
    except Exception:
        logger.exception("Failed to fetch search terms")

    return terms
