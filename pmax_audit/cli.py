"""Typer CLI entry point for pmax-audit-cli."""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console

from pmax_audit import __version__
from pmax_audit.audits.asset_groups import audit_asset_groups
from pmax_audit.audits.audience_signals import audit_audience_signals
from pmax_audit.audits.budget_bidding import audit_budget_bidding
from pmax_audit.audits.cannibalization import audit_cannibalization
from pmax_audit.audits.creative_quality import audit_creative_quality
from pmax_audit.auth import AuthError, get_client, verify_access
from pmax_audit.fetcher import fetch_account_data
from pmax_audit.models import (
    AuditFinding,
    AuditReport,
    Severity,
    SummaryStats,
    classify_band,
)
from pmax_audit.reporter import report_html, report_json, report_terminal
from pmax_audit.scorer import compute_overall_score, score_findings

app = typer.Typer(
    name="pmax-audit",
    help="Audit tool for Google Performance Max campaigns.",
    no_args_is_help=True,
    add_completion=False,
)

console = Console()
err_console = Console(stderr=True)


@app.command()
def run(
    account_id: Annotated[
        str,
        typer.Option("--account-id", "-a", help="Google Ads customer account ID"),
    ],
    config: Annotated[
        Path | None,
        typer.Option("--config", "-c", help="Path to google-ads.yaml"),
    ] = None,
    output: Annotated[
        str,
        typer.Option("--output", "-o", help="Output format: terminal, json, html"),
    ] = "terminal",
    output_file: Annotated[
        Path | None,
        typer.Option("--output-file", help="Save output to file"),
    ] = None,
    campaigns: Annotated[
        str | None,
        typer.Option("--campaigns", help="Comma-separated campaign IDs to audit"),
    ] = None,
    severity: Annotated[
        str,
        typer.Option("--severity", help="Minimum severity: error, warning, info"),
    ] = "warning",
    no_score: Annotated[
        bool,
        typer.Option("--no-score", help="Skip scoring, show findings only"),
    ] = False,
    days: Annotated[
        int,
        typer.Option("--days", help="Lookback window for metrics (max: 90)"),
    ] = 30,
) -> None:
    """Run a full PMax audit on a Google Ads account."""
    if days < 1 or days > 90:
        err_console.print("[red]--days must be between 1 and 90[/red]")
        raise typer.Exit(code=1)

    # Authenticate
    try:
        client = get_client(config)
        account_name = verify_access(client, account_id)
    except AuthError as exc:
        err_console.print(f"[red]Authentication error:[/red] {exc}")
        raise typer.Exit(code=1) from exc

    console.print(f"[dim]Authenticated. Auditing account: {account_name}[/dim]")

    # Parse campaign filter
    campaign_ids: list[int] | None = None
    if campaigns:
        try:
            campaign_ids = [int(c.strip()) for c in campaigns.split(",")]
        except ValueError as exc:
            err_console.print(f"[red]Invalid campaign ID format:[/red] {exc}")
            raise typer.Exit(code=1) from exc

    # Fetch data
    console.print("[dim]Fetching campaign data...[/dim]")
    data = fetch_account_data(client, account_id, campaign_ids=campaign_ids, days=days)

    if not data.pmax_campaigns:
        console.print("[yellow]No Performance Max campaigns found in this account.[/yellow]")
        raise typer.Exit(code=0)

    console.print(
        f"[dim]Found {len(data.pmax_campaigns)} PMax campaign(s), "
        f"{len(data.asset_groups)} asset group(s)[/dim]"
    )

    # Run audits
    console.print("[dim]Running audits...[/dim]")
    findings: list[AuditFinding] = []
    findings.extend(audit_asset_groups(data.asset_groups))
    findings.extend(audit_creative_quality(data.asset_groups, brand_name=account_name))
    findings.extend(audit_audience_signals(data.asset_groups))
    findings.extend(audit_budget_bidding(data.pmax_campaigns, data.asset_groups))
    findings.extend(audit_cannibalization(
        data.pmax_campaigns, data.asset_groups,
        data.search_campaigns, data.search_terms,
        account_name=account_name,
    ))

    # Filter by severity
    severity_order = {"ERROR": 0, "WARNING": 1, "INFO": 2}
    min_order = severity_order.get(severity.upper(), 1)
    findings = [f for f in findings if severity_order.get(f.severity.value, 1) <= min_order]

    # Score
    dimension_scores = score_findings(findings)
    overall_score = compute_overall_score(dimension_scores) if not no_score else 0
    overall_band = classify_band(overall_score)

    # Build summary
    stats = SummaryStats(
        total_campaigns=len(data.pmax_campaigns),
        total_asset_groups=len(data.asset_groups),
        total_findings=len(findings),
        errors=sum(1 for f in findings if f.severity == Severity.ERROR),
        warnings=sum(1 for f in findings if f.severity == Severity.WARNING),
        infos=sum(1 for f in findings if f.severity == Severity.INFO),
    )

    report = AuditReport(
        account_id=account_id,
        account_name=account_name,
        audit_date=date.today(),
        tool_version=__version__,
        campaigns_audited=len(data.pmax_campaigns),
        overall_score=overall_score,
        overall_band=overall_band,
        dimension_scores=dimension_scores,
        findings=findings,
        summary_stats=stats,
    )

    # Output
    output_lower = output.lower()
    if output_lower == "json":
        json_str = report_json(report, output_file)
        if not output_file:
            console.print(json_str)
    elif output_lower == "html":
        report_html(report, output_file or Path("pmax-audit-report.html"))
        target = output_file or Path("pmax-audit-report.html")
        console.print(f"[green]HTML report written to {target}[/green]")
    else:
        report_terminal(report, console=console)


@app.command("auth-check")
def auth_check(
    account_id: Annotated[
        str,
        typer.Option("--account-id", "-a", help="Google Ads customer account ID"),
    ],
    config: Annotated[
        Path | None,
        typer.Option("--config", "-c", help="Path to google-ads.yaml"),
    ] = None,
) -> None:
    """Verify Google Ads API credentials and show account info."""
    try:
        client = get_client(config)
        name = verify_access(client, account_id)
        console.print("[green]Authentication successful.[/green]")
        console.print(f"[bold]Account:[/bold] {name} ({account_id})")
    except AuthError as exc:
        err_console.print(f"[red]Authentication failed:[/red] {exc}")
        raise typer.Exit(code=1) from exc


@app.command("list-campaigns")
def list_campaigns(
    account_id: Annotated[
        str,
        typer.Option("--account-id", "-a", help="Google Ads customer account ID"),
    ],
    config: Annotated[
        Path | None,
        typer.Option("--config", "-c", help="Path to google-ads.yaml"),
    ] = None,
) -> None:
    """List all PMax campaigns in the account with basic stats."""
    try:
        client = get_client(config)
        verify_access(client, account_id)
    except AuthError as exc:
        err_console.print(f"[red]Authentication error:[/red] {exc}")
        raise typer.Exit(code=1) from exc

    data = fetch_account_data(client, account_id)

    if not data.pmax_campaigns:
        console.print("[yellow]No Performance Max campaigns found.[/yellow]")
        raise typer.Exit(code=0)

    from rich.table import Table

    table = Table(title=f"PMax Campaigns — {data.account_name}")
    table.add_column("ID", justify="right")
    table.add_column("Name")
    table.add_column("Status")
    table.add_column("Bidding")
    table.add_column("Budget/day", justify="right")
    table.add_column("Spend (30d)", justify="right")
    table.add_column("Conv.", justify="right")

    for c in data.pmax_campaigns:
        budget = f"${c.budget_amount_micros / 1_000_000:.2f}"
        spend = f"${c.cost_micros / 1_000_000:.2f}"
        table.add_row(
            str(c.id), c.name, c.status, c.bidding_strategy_type,
            budget, spend, f"{c.conversions:.0f}",
        )

    console.print(table)


@app.command("version")
def version() -> None:
    """Show the current version."""
    console.print(f"pmax-audit-cli v{__version__}")


if __name__ == "__main__":
    app()
