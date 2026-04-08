"""Tests for search cannibalization audit."""

from pmax_audit.audits.cannibalization import audit_cannibalization
from tests.fixtures.mock_asset_group_data import make_complete_asset_group
from tests.fixtures.mock_campaign_data import (
    make_brand_search_campaign,
    make_healthy_pmax_campaign,
    make_search_campaign,
)
from tests.fixtures.mock_search_term_data import (
    make_search_terms_no_brand,
    make_search_terms_with_brand,
)


class TestCannibalization:
    def test_domain_overlap_detected(self) -> None:
        pmax = [make_healthy_pmax_campaign()]
        search = [make_search_campaign()]
        ag = make_complete_asset_group()
        terms = make_search_terms_no_brand()

        findings = audit_cannibalization(pmax, [ag], search, terms)
        can_001 = [f for f in findings if f.rule_id == "CHECK_CAN_001"]
        assert len(can_001) == 1

    def test_no_search_campaigns_no_overlap(self) -> None:
        pmax = [make_healthy_pmax_campaign()]
        ag = make_complete_asset_group()

        findings = audit_cannibalization(pmax, [ag], [], [])
        can_001 = [f for f in findings if f.rule_id == "CHECK_CAN_001"]
        assert len(can_001) == 0

    def test_brand_terms_without_brand_campaign(self) -> None:
        pmax = [make_healthy_pmax_campaign()]
        search = [make_search_campaign()]  # Non-brand search only
        ag = make_complete_asset_group()
        terms = make_search_terms_with_brand()

        findings = audit_cannibalization(
            pmax, [ag], search, terms,
            account_name="Acme",
        )
        can_002 = [f for f in findings if f.rule_id == "CHECK_CAN_002"]
        assert len(can_002) == 1

    def test_brand_terms_with_brand_campaign_no_flag(self) -> None:
        pmax = [make_healthy_pmax_campaign()]
        search = [make_search_campaign(), make_brand_search_campaign()]
        ag = make_complete_asset_group()
        terms = make_search_terms_with_brand()

        findings = audit_cannibalization(
            pmax, [ag], search, terms,
            account_name="Acme",
        )
        can_002 = [f for f in findings if f.rule_id == "CHECK_CAN_002"]
        assert len(can_002) == 0

    def test_url_exclusion_advisory(self) -> None:
        pmax = [make_healthy_pmax_campaign()]
        search = [make_search_campaign()]
        ag = make_complete_asset_group()

        findings = audit_cannibalization(pmax, [ag], search, [])
        can_003 = [f for f in findings if f.rule_id == "CHECK_CAN_003"]
        assert len(can_003) == 1
        assert can_003[0].severity.value == "INFO"

    def test_no_pmax_campaigns_returns_empty(self) -> None:
        findings = audit_cannibalization([], [], [], [])
        assert len(findings) == 0

    def test_brand_keywords_override(self) -> None:
        pmax = [make_healthy_pmax_campaign()]
        search = [make_search_campaign()]
        ag = make_complete_asset_group()
        terms = make_search_terms_with_brand()

        findings = audit_cannibalization(
            pmax, [ag], search, terms,
            brand_keywords=["acme", "acme shoes"],
        )
        can_002 = [f for f in findings if f.rule_id == "CHECK_CAN_002"]
        assert len(can_002) == 1
