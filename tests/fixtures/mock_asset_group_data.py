"""Realistic mock asset group data for tests."""

from pmax_audit.models import AssetData, AssetGroupData


def _make_headlines(texts: list[str]) -> list[AssetData]:
    return [
        AssetData(id=1000 + i, field_type="HEADLINE", asset_type="TEXT", text=t)
        for i, t in enumerate(texts)
    ]


def _make_long_headlines(texts: list[str]) -> list[AssetData]:
    return [
        AssetData(id=2000 + i, field_type="LONG_HEADLINE", asset_type="TEXT", text=t)
        for i, t in enumerate(texts)
    ]


def _make_descriptions(texts: list[str]) -> list[AssetData]:
    return [
        AssetData(id=3000 + i, field_type="DESCRIPTION", asset_type="TEXT", text=t)
        for i, t in enumerate(texts)
    ]


def _make_images(count: int, field_type: str = "MARKETING_IMAGE") -> list[AssetData]:
    return [
        AssetData(
            id=4000 + i, field_type=field_type, asset_type="IMAGE",
            image_url=f"https://images.example.com/img_{i}.jpg",
        )
        for i in range(count)
    ]


def _make_logos(count: int) -> list[AssetData]:
    return _make_images(count, field_type="LOGO")


def _make_videos(count: int) -> list[AssetData]:
    return [
        AssetData(
            id=6000 + i, field_type="YOUTUBE_VIDEO", asset_type="YOUTUBE_VIDEO",
            youtube_video_id=f"dQw4w9WgXc{i}",
        )
        for i in range(count)
    ]


def make_complete_asset_group() -> AssetGroupData:
    """Asset group meeting all recommended thresholds."""
    headlines = [
        "Shop Acme Running Shoes Today",
        "Free Shipping on All Acme Orders",
        "Discover the New Acme Spring Collection",
        "Get 20% Off Your First Acme Purchase",
        "Lightweight Running Shoes for Every Terrain",
        "Acme Shoes — Designed for Performance",
        "Try Our Best-Selling Trail Runners",
        "Premium Running Gear at Acme Prices",
        "Start Your Run with Acme Comfort",
        "Shop Men's and Women's Running Shoes",
        "Acme: Where Performance Meets Style",
        "Buy Running Shoes Built to Last",
        "Book Your Fitting at an Acme Store",
        "Claim Your Acme Welcome Discount Now",
        "Learn Why Athletes Choose Acme Shoes",
    ]
    long_headlines = [
        "Shop the Complete Acme Running Collection — Free Shipping Over $75",
        "Discover Why Over 500,000 Runners Trust Acme for Their Daily Miles",
        "Get 20% Off Your First Order — Lightweight Shoes Engineered for Speed",
        "Acme Running Shoes: Carbon-Plated Technology for Your Personal Best",
        "From Road to Trail — Find Your Perfect Pair at Acme Today",
    ]
    descriptions = [
        "Explore our full range of running shoes designed for comfort and speed. Free returns on every order.",
        "Acme running shoes feature proprietary cushioning technology trusted by professional athletes worldwide.",
        "Whether you run roads or trails, Acme has the perfect shoe. Shop now and get free shipping over $75.",
        "Join 500,000+ runners who trust Acme. Our shoes are built to perform mile after mile.",
        "Lightweight, responsive, and durable. Discover why Acme is the fastest-growing running brand.",
    ]

    assets = (
        _make_headlines(headlines)
        + _make_long_headlines(long_headlines)
        + _make_descriptions(descriptions)
        + _make_images(5, "MARKETING_IMAGE")
        + _make_images(4, "SQUARE_MARKETING_IMAGE")
        + _make_logos(3)
        + _make_videos(2)
    )

    return AssetGroupData(
        id=10001,
        name="All Products — Running",
        status="ENABLED",
        campaign_id=12345678901,
        campaign_name="Acme | PMax | All Products",
        final_urls=["https://www.acme.com/running"],
        ad_strength="EXCELLENT",
        assets=assets,
        audience_signals=["custom_segment_runners", "in_market_running_shoes", "customer_list_buyers"],
        search_themes=["running shoes", "trail runners", "athletic footwear"],
        has_customer_list=True,
    )


def make_sparse_asset_group() -> AssetGroupData:
    """Asset group below minimum thresholds — triggers errors."""
    headlines = [
        "Acme Shoes",
        "Buy Shoes",
    ]
    descriptions = [
        "Shop now.",
    ]

    assets = (
        _make_headlines(headlines)
        + _make_descriptions(descriptions)
    )

    return AssetGroupData(
        id=10002,
        name="Clearance Items",
        status="ENABLED",
        campaign_id=12345678902,
        campaign_name="Acme | PMax | Test Campaign",
        final_urls=["https://www.acme.com/clearance"],
        ad_strength="POOR",
        assets=assets,
        audience_signals=[],
        search_themes=[],
        has_customer_list=False,
    )


def make_low_quality_asset_group() -> AssetGroupData:
    """Asset group with similar headlines, no video, short copy."""
    headlines = [
        "Acme shoes sale",
        "Acme shoes sale now",
        "Acme shoes sale today",
        "Acme shoes big sale",
    ]
    long_headlines = [
        "Acme Shoes Are on Sale Now — Shop the Best Deals Today",
    ]
    descriptions = [
        "Shoes on sale.",
        "Sale on shoes now.",
    ]

    assets = (
        _make_headlines(headlines)
        + _make_long_headlines(long_headlines)
        + _make_descriptions(descriptions)
        + _make_images(2, "MARKETING_IMAGE")
        + _make_images(1, "SQUARE_MARKETING_IMAGE")
        + _make_logos(1)
    )

    return AssetGroupData(
        id=10003,
        name="Sale — All Categories",
        status="ENABLED",
        campaign_id=12345678901,
        campaign_name="Acme | PMax | All Products",
        final_urls=["https://www.acme.com/sale"],
        ad_strength="AVERAGE",
        assets=assets,
        audience_signals=["in_market_shoes"],
        search_themes=[],
        has_customer_list=False,
    )


def make_paused_asset_group() -> AssetGroupData:
    """A paused asset group."""
    return AssetGroupData(
        id=10004,
        name="Seasonal — Winter Boots",
        status="PAUSED",
        campaign_id=12345678901,
        campaign_name="Acme | PMax | All Products",
        final_urls=["https://www.acme.com/winter-boots"],
        ad_strength="GOOD",
        assets=_make_headlines(["Winter Boots Sale", "Shop Warm Boots", "Acme Winter Collection"]),
        audience_signals=["custom_segment_winter"],
        search_themes=["winter boots"],
        has_customer_list=False,
    )


def make_no_url_asset_group() -> AssetGroupData:
    """Asset group with no final URL."""
    return AssetGroupData(
        id=10005,
        name="New Arrivals",
        status="ENABLED",
        campaign_id=12345678901,
        campaign_name="Acme | PMax | All Products",
        final_urls=[],
        ad_strength="POOR",
        assets=_make_headlines(["New Shoes", "Latest Arrivals", "Shop New"]),
        audience_signals=[],
        search_themes=[],
        has_customer_list=False,
    )
