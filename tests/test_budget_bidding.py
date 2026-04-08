"""Tests for budget and bidding audit."""

from pmax_audit.audits.budget_bidding import audit_budget_bidding
from tests.fixtures.mock_asset_group_data import make_complete_asset_group
from tests.fixtures.mock_campaign_data import (
    make_healthy_pmax_campaign,
    make_max_conv_value_campaign,
    make_maximize_clicks_campaign,
    make_underfunded_pmax_campaign,
)


class TestBudgetBidding:
    def test_healthy_campaign_no_errors(self) -> None:
        campaign = make_healthy_pmax_campaign()
        findings = audit_budget_bidding([campaign], [make_complete_asset_group()])
        errors = [f for f in findings if f.severity.value == "ERROR"]
        assert len(errors) == 0

    def test_maximize_clicks_warning(self) -> None:
        campaign = make_maximize_clicks_campaign()
        findings = audit_budget_bidding([campaign], [])
        bb_001 = [f for f in findings if f.rule_id == "CHECK_BB_001"]
        assert len(bb_001) == 1
        assert bb_001[0].severity.value == "WARNING"

    def test_maximize_conversions_no_target_cpa(self) -> None:
        campaign = make_underfunded_pmax_campaign()
        assert campaign.bidding_strategy_type == "MAXIMIZE_CONVERSIONS"
        findings = audit_budget_bidding([campaign], [])
        bb_002 = [f for f in findings if f.rule_id == "CHECK_BB_002"]
        assert len(bb_002) == 1

    def test_maximize_conv_value_no_target_roas(self) -> None:
        campaign = make_max_conv_value_campaign()
        findings = audit_budget_bidding([campaign], [])
        bb_003 = [f for f in findings if f.rule_id == "CHECK_BB_003"]
        assert len(bb_003) == 1

    def test_low_budget_warning(self) -> None:
        campaign = make_underfunded_pmax_campaign()
        assert campaign.budget_amount_micros < 10_000_000
        findings = audit_budget_bidding([campaign], [])
        bb_004 = [f for f in findings if f.rule_id == "CHECK_BB_004"]
        assert len(bb_004) == 1

    def test_zero_conversions_error(self) -> None:
        campaign = make_underfunded_pmax_campaign()
        assert campaign.conversions == 0
        findings = audit_budget_bidding([campaign], [])
        bb_005 = [f for f in findings if f.rule_id == "CHECK_BB_005"]
        assert len(bb_005) == 1
        assert bb_005[0].severity.value == "ERROR"

    def test_low_conversions_warning(self) -> None:
        campaign = make_maximize_clicks_campaign()
        assert 0 < campaign.conversions < 30
        findings = audit_budget_bidding([campaign], [])
        bb_006 = [f for f in findings if f.rule_id == "CHECK_BB_006"]
        assert len(bb_006) == 1

    def test_sufficient_conversions_no_flag(self) -> None:
        campaign = make_healthy_pmax_campaign()
        assert campaign.conversions >= 30
        findings = audit_budget_bidding([campaign], [make_complete_asset_group()])
        bb_005 = [f for f in findings if f.rule_id in ("CHECK_BB_005", "CHECK_BB_006")]
        assert len(bb_005) == 0

    def test_internal_competition_detected(self) -> None:
        c1 = make_healthy_pmax_campaign()
        c2 = make_underfunded_pmax_campaign()

        ag1 = make_complete_asset_group()
        ag1.campaign_name = c1.name

        ag2 = make_complete_asset_group()
        ag2.id = 99999
        ag2.campaign_id = c2.id
        ag2.campaign_name = c2.name
        ag2.final_urls = ["https://www.acme.com/sale"]  # same domain

        findings = audit_budget_bidding([c1, c2], [ag1, ag2])
        bb_007 = [f for f in findings if f.rule_id == "CHECK_BB_007"]
        assert len(bb_007) == 1

    def test_no_competition_single_campaign(self) -> None:
        campaign = make_healthy_pmax_campaign()
        findings = audit_budget_bidding([campaign], [make_complete_asset_group()])
        bb_007 = [f for f in findings if f.rule_id == "CHECK_BB_007"]
        assert len(bb_007) == 0
