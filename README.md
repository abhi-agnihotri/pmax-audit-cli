# pmax-audit-cli

**A CLI audit tool for Google Performance Max campaigns.**

[![PyPI version](https://img.shields.io/pypi/v/pmax-audit-cli)](https://pypi.org/project/pmax-audit-cli/)
[![Python versions](https://img.shields.io/pypi/pyversions/pmax-audit-cli)](https://pypi.org/project/pmax-audit-cli/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![CI](https://github.com/jupyter-analytica/pmax-audit-cli/actions/workflows/ci.yml/badge.svg)](https://github.com/jupyter-analytica/pmax-audit-cli/actions/workflows/ci.yml)

## Why This Exists

Performance Max is Google's most opaque campaign type. Advertisers hand over creative assets, audience signals, and budget — and Google decides everything else. There is almost no native tooling to audit what's actually happening inside a PMax campaign. This tool connects to the Google Ads API, pulls your PMax data, runs a structured audit across five dimensions, and gives you a scored report you can act on.

## Installation

```bash
pip install pmax-audit-cli
```

Requires Python 3.10+.

## Quick Start

### 1. Set up authentication

Create `~/google-ads.yaml` with your API credentials (see [docs/authentication.md](docs/authentication.md) for step-by-step instructions):

```yaml
developer_token: YOUR_TOKEN
client_id: YOUR_CLIENT_ID
client_secret: YOUR_CLIENT_SECRET
refresh_token: YOUR_REFRESH_TOKEN
use_proto_plus: true
```

### 2. Verify your credentials

```bash
pmax-audit auth-check --account-id 123-456-7890
```

### 3. Run an audit

```bash
pmax-audit run --account-id 123-456-7890
```

Example terminal output:

```
╭────────────────────────── PMax Audit Report ──────────────────────────╮
│ Account: Acme Running Co. (123-456-7890)                              │
│ Date: 2026-04-07                                                      │
│ Campaigns Audited: 2                                                  │
│ Overall Score: 68/100 (Needs Work)                                    │
╰��──────────────────────────────────────────────────────────────────────╯

          Dimension Scores
��━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━┓
┃ Dimension                 ┃ Score ┃ Band       ┃ Issues┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━┩
│ Asset Group Completeness  │    65 │ Needs Work │     7 │
│ Creative Quality          │    75 │ Good       │     5 │
│ Audience Signals          │    60 │ Needs Work │     8 │
│ Budget & Bidding          │    70 │ Needs Work │     6 │
│ Search Cannibalization    │    88 │ Good       │     2 │
└───────────────────────────��───────┴────────────┴───────┘
```

## CLI Reference

### `pmax-audit run`

Run a full PMax audit.

| Option | Short | Description |
|--------|-------|-------------|
| `--account-id` | `-a` | Google Ads customer account ID (required) |
| `--config` | `-c` | Path to google-ads.yaml (default: `~/google-ads.yaml`) |
| `--output` | `-o` | Output format: `terminal` (default), `json`, `html` |
| `--output-file` | | Save output to a file |
| `--campaigns` | | Comma-separated campaign IDs to audit (default: all active PMax) |
| `--severity` | | Minimum severity: `error`, `warning` (default), `info` |
| `--no-score` | | Skip scoring, show findings only |
| `--days` | | Lookback window for metrics (default: 30, max: 90) |

### `pmax-audit auth-check`

Verify Google Ads API credentials are working and show the account name.

| Option | Short | Description |
|--------|-------|-------------|
| `--account-id` | `-a` | Google Ads customer account ID (required) |
| `--config` | `-c` | Path to google-ads.yaml |

### `pmax-audit list-campaigns`

List all PMax campaigns in the account with basic stats (budget, spend, conversions).

| Option | Short | Description |
|--------|-------|-------------|
| `--account-id` | `-a` | Google Ads customer account ID (required) |
| `--config` | `-c` | Path to google-ads.yaml |

### `pmax-audit version`

Show the installed version.

## Audit Dimensions

The tool audits five dimensions of your PMax campaigns:

| Dimension | Weight | Checks |
|-----------|--------|--------|
| **Asset Group Completeness** | 25% | Asset counts vs Google's requirements, final URLs, ad strength |
| **Creative Quality** | 20% | Headline diversity, video presence, CTA language, copy length |
| **Audience Signals** | 25% | Signal count, search themes, customer list usage |
| **Budget & Bidding** | 20% | Bidding strategy, budget levels, conversion volume |
| **Search Cannibalization** | 10% | URL overlap with Search campaigns, brand term routing |

See [docs/audit-checks-reference.md](docs/audit-checks-reference.md) for the full list of checks.

## Output Formats

**Terminal** — Rich-formatted tables with colour-coded severity levels. Best for quick reviews.

**JSON** — Full structured report for integration with other tools or dashboards. See [examples/sample_report.json](examples/sample_report.json).

**HTML** — Self-contained single-file report with inline CSS. Shareable with clients and stakeholders. No external dependencies needed to view.

```bash
# Generate an HTML report
pmax-audit run --account-id 123-456-7890 --output html --output-file report.html
```

## Scoring

Each dimension starts at 100 and loses points per finding:
- **ERROR**: -10 points
- **WARNING**: -5 points
- **INFO**: -2 points

Score bands: **Excellent** (90-100), **Good** (75-89), **Needs Work** (60-74), **Critical Issues** (below 60).

The overall score is a weighted average of all dimension scores.

## Limitations

Be upfront about what this tool cannot do:

- **No PMax search term data.** Google does not expose search terms for PMax through the API. Cannibalization checks are proxy-based (URL overlap and brand term detection).
- **No asset-level serving data.** We can check what assets exist, but not which ones Google is actually showing.
- **No visual quality assessment.** The tool checks metadata (count, length, diversity) — not whether your images or videos are compelling.
- **Bidding strategy detection is basic.** We detect the strategy type but cannot see target CPA/ROAS values through the standard API fields used.

See [docs/interpreting-results.md](docs/interpreting-results.md) for guidance on what to do with findings.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for development setup, how to add new audit checks, and PR guidelines.

## License

MIT — see [LICENSE](LICENSE).
