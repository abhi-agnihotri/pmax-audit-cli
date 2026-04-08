"""Realistic mock search term data for cannibalization tests."""

from pmax_audit.models import SearchTermData


def make_search_terms_with_brand() -> list[SearchTermData]:
    """Search terms that include brand terms."""
    return [
        SearchTermData(
            campaign_id=99887766001,
            campaign_name="Acme | Search | Non-Brand",
            search_term="running shoes mens",
            impressions=1500,
            landing_page_url="https://www.acme.com/running/mens",
        ),
        SearchTermData(
            campaign_id=99887766001,
            campaign_name="Acme | Search | Non-Brand",
            search_term="best trail running shoes 2026",
            impressions=820,
            landing_page_url="https://www.acme.com/running/trail",
        ),
        SearchTermData(
            campaign_id=99887766001,
            campaign_name="Acme | Search | Non-Brand",
            search_term="acme running shoes review",
            impressions=340,
            landing_page_url="https://www.acme.com/running",
        ),
        SearchTermData(
            campaign_id=99887766001,
            campaign_name="Acme | Search | Non-Brand",
            search_term="acme shoes discount code",
            impressions=210,
            landing_page_url="https://www.acme.com/sale",
        ),
        SearchTermData(
            campaign_id=99887766001,
            campaign_name="Acme | Search | Non-Brand",
            search_term="lightweight running shoes under 100",
            impressions=1100,
            landing_page_url="https://www.acme.com/running/budget",
        ),
    ]


def make_search_terms_no_brand() -> list[SearchTermData]:
    """Search terms with no brand mentions."""
    return [
        SearchTermData(
            campaign_id=99887766001,
            campaign_name="Acme | Search | Non-Brand",
            search_term="running shoes mens",
            impressions=1500,
        ),
        SearchTermData(
            campaign_id=99887766001,
            campaign_name="Acme | Search | Non-Brand",
            search_term="best trail running shoes",
            impressions=820,
        ),
        SearchTermData(
            campaign_id=99887766001,
            campaign_name="Acme | Search | Non-Brand",
            search_term="marathon training shoes",
            impressions=450,
        ),
    ]
