"""Regression tests for the public pricing contract."""

from backend.app.services.billing import get_pricing_catalog


def test_public_catalog_matches_published_inr_plan_prices():
    catalog = get_pricing_catalog("INR")
    assert [(tier["name"], tier["price"]) for tier in catalog["tiers"]] == [
        ("Basic", 599),
        ("Growth", 999),
        ("Professional", 1999),
        ("Business", 2999),
        ("Enterprise", 0),
    ]


def test_internal_legacy_trial_is_not_publicly_listed():
    catalog = get_pricing_catalog("INR")
    assert all(tier["id"] != "tier_0_trial" for tier in catalog["tiers"])


def test_public_plan_user_limits_match_contract():
    catalog = get_pricing_catalog("INR")
    assert [tier["max_users"] for tier in catalog["tiers"]] == [3, 8, 20, 50, -1]
