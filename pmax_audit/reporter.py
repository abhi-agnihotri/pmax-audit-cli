"""Output formatting for terminal, JSON, and HTML reports."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from jinja2 import Environment, FileSystemLoader
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from pmax_audit.models import AuditReport

logger = logging.getLogger(__name__)

SEVERITY_COLORS = {
    "ERROR": "red",
    "WARNING": "yellow",
    "INFO": "blue",
}

BAND_COLORS = {
    "Excellent": "green",
    "Good": "bright_green",
    "Needs Work": "yellow",
    "Critical Issues": "red",
}

TEMPLATES_DIR = Path(__file__).parent.parent / "templates"


def report_terminal(report: AuditReport, *, console: Console | None = None) -> None:
    """Print the audit report to the terminal using Rich."""
    con = console or Console()

    # Header
    band_color = BAND_COLORS.get(report.overall_band.value, "white")
    header = (
        f"[bold]Account:[/bold] {report.account_name} ({report.account_id})\n"
        f"[bold]Date:[/bold] {report.audit_date}\n"
        f"[bold]Campaigns Audited:[/bold] {report.campaigns_audited}\n"
        f"[bold]Overall Score:[/bold] [{band_color}]{report.overall_score}/100 "
        f"({report.overall_band.value})[/{band_color}]"
    )
    con.print(Panel(header, title="PMax Audit Report", border_style="bright_blue"))
    con.print()

    # Dimension scores
    dim_table = Table(title="Dimension Scores", show_lines=True)
    dim_table.add_column("Dimension", min_width=25)
    dim_table.add_column("Score", justify="right", width=7)
    dim_table.add_column("Band", width=16)
    dim_table.add_column("Issues", justify="right", width=7)

    for ds in report.dimension_scores:
        band_color = BAND_COLORS.get(ds.band.value, "white")
        dim_table.add_row(
            ds.dimension.value,
            str(ds.score),
            Text(ds.band.value, style=band_color),
            str(ds.finding_count),
        )

    con.print(dim_table)
    con.print()

    # Findings grouped by campaign
    _print_findings(report, con)

    # Summary
    stats = report.summary_stats
    summary_text = (
        f"[bold]Total Findings:[/bold] {stats.total_findings}  |  "
        f"[red]Errors: {stats.errors}[/red]  |  "
        f"[yellow]Warnings: {stats.warnings}[/yellow]  |  "
        f"[blue]Info: {stats.infos}[/blue]"
    )
    con.print(Panel(summary_text, title="Summary", border_style="bright_blue"))


def report_json(report: AuditReport, output_file: Path | None = None) -> str:
    """Generate JSON report and optionally write to file."""
    json_str = report.model_dump_json(indent=2)

    if output_file:
        output_file.write_text(json_str, encoding="utf-8")
        logger.info("JSON report written to %s", output_file)

    return json_str


def report_html(report: AuditReport, output_file: Path | None = None) -> str:
    """Render an HTML report using the Jinja2 template."""
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        autoescape=True,
    )
    template = env.get_template("report.html.j2")

    report_data = json.loads(report.model_dump_json())
    html = template.render(
        report=report_data,
        band_colors={
            "Excellent": "#22c55e",
            "Good": "#84cc16",
            "Needs Work": "#eab308",
            "Critical Issues": "#ef4444",
        },
        severity_colors={
            "ERROR": "#ef4444",
            "WARNING": "#eab308",
            "INFO": "#3b82f6",
        },
    )

    if output_file:
        output_file.write_text(html, encoding="utf-8")
        logger.info("HTML report written to %s", output_file)

    return html


def _print_findings(report: AuditReport, con: Console) -> None:
    """Print findings grouped by campaign."""
    # Group by campaign name
    by_campaign: dict[str, list] = {}
    for f in report.findings:
        by_campaign.setdefault(f.campaign_name, []).append(f)

    for campaign_name, findings in by_campaign.items():
        con.print(f"[bold]{campaign_name}[/bold]")

        findings_table = Table(show_lines=False, expand=True, padding=(0, 1))
        findings_table.add_column("Check", width=14)
        findings_table.add_column("Severity", width=9)
        findings_table.add_column("Asset Group", width=20, overflow="ellipsis")
        findings_table.add_column("Message", overflow="fold")

        for f in findings:
            color = SEVERITY_COLORS.get(f.severity.value, "white")
            findings_table.add_row(
                f.rule_id,
                Text(f.severity.value, style=color),
                f.asset_group_name or "-",
                f.message,
            )

        con.print(findings_table)
        con.print()
