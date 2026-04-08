"""Tests for audience signals audit."""

from pmax_audit.audits.audience_signals import audit_audience_signals
from tests.fixtures.mock_asset_group_data import (
    make_complete_asset_group,
    make_no_url_asset_group,
    make_sparse_asset_group,
)


class TestAudienceSignals:
    def test_complete_signals_no_errors(self) -> None:
        ag = make_complete_asset_group()
        findings = audit_audience_signals([ag])
        errors = [f for f in findings if f.severity.value == "ERROR"]
        assert len(errors) == 0

    def test_no_signals_error(self) -> None:
        ag = make_sparse_asset_group()
        assert len(ag.audience_signals) == 0
        findings = audit_audience_signals([ag])
        as_001 = [f for f in findings if f.rule_id == "CHECK_AS_001"]
        assert len(as_001) == 1
        assert as_001[0].severity.value == "ERROR"

    def test_too_few_signals_warning(self) -> None:
        ag = make_complete_asset_group()
        ag.audience_signals = ["single_signal"]
        findings = audit_audience_signals([ag])
        as_002 = [f for f in findings if f.rule_id == "CHECK_AS_002"]
        assert len(as_002) == 1
        assert as_002[0].severity.value == "WARNING"

    def test_no_search_themes_warning(self) -> None:
        ag = make_complete_asset_group()
        ag.search_themes = []
        findings = audit_audience_signals([ag])
        as_003 = [f for f in findings if f.rule_id == "CHECK_AS_003"]
        assert len(as_003) == 1

    def test_search_themes_present_no_flag(self) -> None:
        ag = make_complete_asset_group()
        findings = audit_audience_signals([ag])
        as_003 = [f for f in findings if f.rule_id == "CHECK_AS_003"]
        assert len(as_003) == 0

    def test_no_customer_list_info(self) -> None:
        ag = make_no_url_asset_group()
        assert ag.has_customer_list is False
        findings = audit_audience_signals([ag])
        as_004 = [f for f in findings if f.rule_id == "CHECK_AS_004"]
        assert len(as_004) == 1
        assert as_004[0].severity.value == "INFO"

    def test_customer_list_present_no_flag(self) -> None:
        ag = make_complete_asset_group()
        assert ag.has_customer_list is True
        findings = audit_audience_signals([ag])
        as_004 = [f for f in findings if f.rule_id == "CHECK_AS_004"]
        assert len(as_004) == 0
