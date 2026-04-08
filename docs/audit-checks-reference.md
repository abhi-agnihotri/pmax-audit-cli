# Audit Checks Reference

Complete list of all checks performed by `pmax-audit-cli`.

## Asset Group Completeness

| Check ID | Description | Severity | Recommendation |
|----------|-------------|----------|----------------|
| CHECK_AG_001 | Asset count below Google's minimum requirement | ERROR | Add more assets of the specified type |
| CHECK_AG_002 | Asset count below Google's recommended count | WARNING | Add more assets to maximize ad combinations |
| CHECK_AG_003 | Asset group has no final URL set | ERROR | Set a final URL for the asset group |
| CHECK_AG_004 | Final URL is not a valid URL | ERROR | Fix the URL format |
| CHECK_AG_005 | Ad Strength is "Poor" or "Average" | WARNING | Improve assets to boost ad strength |
| CHECK_AG_006 | Ad Strength is "Good" (not yet Excellent) | INFO | Consider adding more diverse assets |
| CHECK_AG_007 | Asset group is paused | INFO | Review whether to re-enable or remove |

### Google's Asset Requirements

| Asset Type | Minimum | Recommended | Maximum |
|-----------|---------|-------------|---------|
| Headlines | 3 | 15 | 15 |
| Long Headlines | 1 | 5 | 5 |
| Descriptions | 2 | 5 | 5 |
| Landscape Images | 1 | 3+ | 20 |
| Square Images | 1 | 3+ | 20 |
| Logos | 1 | 3+ | 5 |
| Videos | 0 | 1+ | 5 |

## Creative Quality

| Check ID | Description | Severity | Recommendation |
|----------|-------------|----------|----------------|
| CHECK_CQ_001 | Headlines are too similar (avg Jaccard similarity > 60%) | WARNING | Write diverse headlines with different angles |
| CHECK_CQ_002 | No video assets present | WARNING | Add YouTube videos to avoid auto-generated ones |
| CHECK_CQ_003 | Brand name missing from most headlines | INFO | Include brand name in at least 2 headlines |
| CHECK_CQ_004 | Average description length under 50 characters | WARNING | Write longer, more detailed descriptions |
| CHECK_CQ_005 | Average headline length under 20 characters | WARNING | Use more of the available character limit |
| CHECK_CQ_006 | No call-to-action language in headlines/descriptions | WARNING | Add CTAs like "Shop", "Get", "Discover" |

## Audience Signals

| Check ID | Description | Severity | Recommendation |
|----------|-------------|----------|----------------|
| CHECK_AS_001 | No audience signals set | ERROR | Add custom segments, your data, or interest audiences |
| CHECK_AS_002 | Fewer than 2 audience signals | WARNING | Add more signals for better targeting |
| CHECK_AS_003 | No search theme signals set | WARNING | Add search themes (PMax's equivalent of keywords) |
| CHECK_AS_004 | No customer list / first-party data signal | INFO | Upload customer lists for better targeting quality |

## Budget & Bidding

| Check ID | Description | Severity | Recommendation |
|----------|-------------|----------|----------------|
| CHECK_BB_001 | Campaign using Maximize Clicks | WARNING | Switch to conversion-based bidding |
| CHECK_BB_002 | Maximize Conversions with no Target CPA | WARNING | Set a Target CPA to constrain spend |
| CHECK_BB_003 | Maximize Conversion Value with no Target ROAS | WARNING | Set a Target ROAS for efficiency |
| CHECK_BB_004 | Daily budget below $10 | WARNING | Increase budget for effective optimization |
| CHECK_BB_005 | Zero conversions in lookback period | ERROR | Check conversion tracking and landing pages |
| CHECK_BB_006 | Fewer than 30 conversions in lookback period | WARNING | Smart bidding needs ~30 conversions/month |
| CHECK_BB_007 | Multiple PMax campaigns targeting same domains | WARNING | Consolidate or use URL exclusions |

## Search Cannibalization

| Check ID | Description | Severity | Recommendation |
|----------|-------------|----------|----------------|
| CHECK_CAN_001 | PMax and Search share the same URL domains | WARNING | Review URL exclusions and brand lists |
| CHECK_CAN_002 | Brand terms routed to PMax instead of Brand Search | WARNING | Create dedicated Brand Search campaign |
| CHECK_CAN_003 | No URL exclusions advisory | INFO | Review brand exclusion lists |

### Cannibalization Limitations

These checks are **proxies**, not definitive proof of cannibalization. Google does not expose PMax search term data through the API. The checks detect:

- URL domain overlap between PMax and Search campaigns
- Absence of a dedicated Brand Search campaign when brand terms appear in Search data

For definitive cannibalization analysis, use Google Ads' built-in "Insights" and "Search terms" reports in the UI, and compare PMax vs Search performance during hold-out tests.
