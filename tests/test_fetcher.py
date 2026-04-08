"""Tests for the data fetcher with mocked API responses."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from pmax_audit.fetcher import fetch_account_data


class MockRow:
    """Mock a Google Ads API response row."""

    def __init__(self, data: dict) -> None:
        self._data = data

    def __getattr__(self, name: str) -> MockRow | str | int | float:
        if name.startswith("_"):
            return super().__getattribute__(name)
        val = self._data.get(name)
        if isinstance(val, dict):
            return MockRow(val)
        return val  # type: ignore[return-value]


def _make_pmax_campaign_row() -> MockRow:
    return MockRow({
        "campaign": {
            "id": 12345678901,
            "name": "Acme | PMax | All Products",
            "status": MockRow({"name": "ENABLED"}),
            "bidding_strategy_type": MockRow({"name": "TARGET_CPA"}),
        },
        "campaign_budget": {"amount_micros": 50_000_000},
        "metrics": {
            "cost_micros": 400_000_000,
            "conversions": 15.0,
            "impressions": 28_000,
        },
    })


def _make_customer_row() -> MockRow:
    return MockRow({
        "customer": {"descriptive_name": "Acme Running Co."},
    })


class TestFetchAccountData:
    @patch("pmax_audit.fetcher._fetch_search_terms", return_value=[])
    @patch("pmax_audit.fetcher._fetch_search_campaigns", return_value=[])
    @patch("pmax_audit.fetcher._enrich_audience_signals")
    @patch("pmax_audit.fetcher._enrich_assets")
    @patch("pmax_audit.fetcher._fetch_asset_groups", return_value=[])
    @patch("pmax_audit.fetcher._fetch_pmax_campaigns")
    @patch("pmax_audit.fetcher._fetch_account_name", return_value="Acme Running Co.")
    def test_returns_structured_data(
        self, mock_name, mock_pmax, mock_ag, mock_assets,
        mock_signals, mock_search, mock_terms,
    ) -> None:
        from pmax_audit.models import CampaignData

        mock_pmax.return_value = [
            CampaignData(
                id=12345678901,
                name="Acme | PMax | All Products",
                status="ENABLED",
                bidding_strategy_type="TARGET_CPA",
                budget_amount_micros=50_000_000,
                cost_micros=1_200_000_000,
                conversions=45.0,
                impressions=85_000,
            )
        ]

        client = MagicMock()
        data = fetch_account_data(client, "123-456-7890", days=30)

        assert data.account_id == "123-456-7890"
        assert data.account_name == "Acme Running Co."
        assert len(data.pmax_campaigns) == 1
        assert data.pmax_campaigns[0].name == "Acme | PMax | All Products"

    @patch("pmax_audit.fetcher._fetch_search_terms", return_value=[])
    @patch("pmax_audit.fetcher._fetch_search_campaigns", return_value=[])
    @patch("pmax_audit.fetcher._enrich_audience_signals")
    @patch("pmax_audit.fetcher._enrich_assets")
    @patch("pmax_audit.fetcher._fetch_asset_groups", return_value=[])
    @patch("pmax_audit.fetcher._fetch_pmax_campaigns")
    @patch("pmax_audit.fetcher._fetch_account_name", return_value="Acme Running Co.")
    def test_campaign_filter(
        self, mock_name, mock_pmax, mock_ag, mock_assets,
        mock_signals, mock_search, mock_terms,
    ) -> None:
        from pmax_audit.models import CampaignData

        mock_pmax.return_value = [
            CampaignData(
                id=1, name="Campaign A", status="ENABLED",
                bidding_strategy_type="TARGET_CPA",
            ),
            CampaignData(
                id=2, name="Campaign B", status="ENABLED",
                bidding_strategy_type="TARGET_CPA",
            ),
        ]

        client = MagicMock()
        data = fetch_account_data(client, "123-456-7890", campaign_ids=[1])

        assert len(data.pmax_campaigns) == 1
        assert data.pmax_campaigns[0].id == 1
