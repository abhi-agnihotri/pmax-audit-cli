# Interpreting Audit Results

This guide explains how to read your PMax audit report and what to do about common findings.

## Understanding the Score

Your overall score is a weighted average of five dimensions:

| Dimension | Weight | What It Measures |
|-----------|--------|-----------------|
| Asset Group Completeness | 25% | Whether your asset groups have enough assets of each type |
| Creative Quality | 20% | Diversity, length, and effectiveness of your creative assets |
| Audience Signals | 25% | Whether you're giving Google enough targeting direction |
| Budget & Bidding | 20% | Bidding strategy setup and conversion volume |
| Search Cannibalization | 10% | Potential overlap with your Search campaigns |

### Score Bands

| Score | Band | What It Means |
|-------|------|---------------|
| 90-100 | Excellent | Campaign is well-configured. Focus on ongoing optimization. |
| 75-89 | Good | Solid foundation with some areas to improve. |
| 60-74 | Needs Work | Several issues that likely impact performance. Address warnings. |
| Below 60 | Critical Issues | Significant problems that need immediate attention. |

## Common Findings and What to Do

### "Asset group has N Headlines (minimum required: M)"

Google uses your headlines to create different ad combinations across Search, Display, YouTube, Gmail, and Discover. With too few headlines, Google has less to work with and will show the same combinations repeatedly.

**What to do:** Add headlines with different angles — feature-focused, benefit-focused, urgency-driven, brand-reinforcement. Aim for the full 15.

### "No video assets present"

When you don't provide video, Google auto-generates video ads from your images and text. These auto-generated videos are typically low quality and can reflect poorly on your brand.

**What to do:** Upload at least one 15-30 second YouTube video. Even a simple slideshow with music is better than Google's auto-generated version.

### "No audience signals set"

Audience signals tell Google who your ideal customer is. Without them, PMax starts from scratch and takes longer (and more budget) to find the right audience.

**What to do:** Add custom segments based on your customers' search behavior, add in-market audiences relevant to your product, and upload a customer list if you have one.

### "Maximize Conversions with no Target CPA"

Without a Target CPA, Google will spend your budget to get as many conversions as possible at any cost. This often leads to high CPAs and volatile spend.

**What to do:** Set a Target CPA based on your historical average CPA. Start conservative (10-20% above your target) and tighten over time.

### "Zero conversions in the lookback period"

Smart bidding needs conversion data to optimize. With zero conversions, the bidding algorithm has nothing to learn from.

**What to do:**
1. Verify your conversion tracking is set up correctly (Google Tag, import from GA4, etc.)
2. Check that your landing page is working and converts
3. Consider using a broader conversion action temporarily (e.g., add-to-cart instead of purchase)

### "Multiple PMax campaigns targeting same domains"

When two PMax campaigns target the same URLs, they compete against each other in the auction, driving up your costs.

**What to do:** Consolidate into one PMax campaign with multiple asset groups, or use URL exclusions to segment traffic clearly.

### "Brand terms routed to PMax instead of Brand Search"

PMax can pick up brand search traffic, often at a higher CPA than a dedicated Brand Search campaign. You lose the control that exact-match keywords and custom ad copy give you.

**What to do:** Create a dedicated Brand Search campaign with exact-match brand keywords. Add brand exclusion lists to your PMax campaigns (available in PMax settings).

## What This Tool Cannot Tell You

This audit is based on campaign configuration and aggregate metrics. It cannot:

- See which specific assets Google is actually serving (asset-level performance is only partially available in the Google Ads UI)
- Access PMax-specific search term data (Google does not expose this through the API)
- Determine true cannibalization (only proxy detection based on URL overlap)
- Measure landing page quality or conversion rate issues
- Evaluate creative quality visually (it checks metadata, not whether your images are compelling)

For a complete PMax review, combine this tool's findings with the Google Ads UI, Google Ads Editor, and your analytics platform.
