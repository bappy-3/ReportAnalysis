"""
CLI entry point for ReportAnalysis.

Usage:
    report-analysis analyze report.pdf
    report-analysis analyze --url https://example.com/report
    report-analysis compare report1.txt report2.txt
    report-analysis summarize report.docx --sentences 5
"""

from __future__ import annotations

import sys

try:
    import click
except ImportError:
    print("ERROR: 'click' is required for the CLI. Install it with: pip install click", file=sys.stderr)
    sys.exit(1)


def _get_console():
    try:
        from rich.console import Console
        return Console()
    except ImportError:
        return None


@click.group()
@click.version_option(package_name="ReportAnalysis")
def main():
    """
    ReportAnalysis CLI

    Analyze reports from text files, PDFs, Word docs, or URLs.
    """
    pass


@main.command()
@click.argument("source", default="-")
@click.option("--url", "-u", default="", help="Analyze text from a URL instead.")
@click.option("--include", "-i", multiple=True,
              help="Modules to run (stats, language, sentiment, readability, keywords, summary, entities). "
                   "Repeat for multiple. Default: all.")
@click.option("--summary-sentences", "-s", default=5, show_default=True,
              help="Number of sentences in summary.")
@click.option("--top-keywords", "-k", default=20, show_default=True,
              help="Number of keywords to extract.")
@click.option("--export", "-e", "export_format",
              type=click.Choice(["json", "csv", "html"], case_sensitive=False),
              default=None, help="Export results to a file.")
@click.option("--output", "-o", default=None,
              help="Output path for the exported file (auto-named if not given).")
def analyze(source, url, include, summary_sentences, top_keywords, export_format, output):
    """
    Analyze a report from SOURCE (file path or '-' for stdin).

    \b
    Examples:
      report-analysis analyze report.pdf
      report-analysis analyze --url https://example.com/report
      report-analysis analyze report.txt --export html --output results.html
      echo "Revenue grew 30%" | report-analysis analyze -
    """
    from report_analysis import ReportAnalyzer

    console = _get_console()

    # Load from stdin
    if source == "-" and not url:
        if console:
            console.print("[dim]Reading from stdin...[/dim]")
        text = sys.stdin.read()
        ra = ReportAnalyzer(text)
    elif url:
        ra = ReportAnalyzer(url=url)
    else:
        ra = ReportAnalyzer(source)

    modules = list(include) if include else None

    try:
        if console:
            with console.status("[bold cyan]Analyzing...[/bold cyan]"):
                result = ra.analyze(
                    include=modules,
                    summary_sentences=summary_sentences,
                    top_keywords=top_keywords,
                )
        else:
            print("Analyzing report...")
            result = ra.analyze(
                include=modules,
                summary_sentences=summary_sentences,
                top_keywords=top_keywords,
            )

        result.show()

        if export_format:
            import os
            if not output:
                base = (f"{os.path.splitext(os.path.basename(source))[0]}_analysis"
                        if source != "-" and not url else "analysis")
                output = f"{base}.{export_format}"
            saved = result.export(output)
            if console:
                console.print(f"[green]✓ Exported results to:[/green] {saved}")
            else:
                print(f"Exported results to: {saved}")

    except Exception as e:
        if console:
            console.print(f"[bold red]Error:[/bold red] {e}")
        else:
            print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


@main.command()
@click.argument("sources", nargs=-1)
@click.option("--url1", default="", help="First report from URL.")
@click.option("--url2", default="", help="Second report from URL.")
def compare(sources, url1, url2):
    """
    Compare two reports and show similarity analysis.

    \b
    Examples:
      report-analysis compare q1_report.pdf q2_report.pdf
      report-analysis compare q1_report.pdf --url2 https://example.com/q2
    """
    from report_analysis import ReportAnalyzer

    console = _get_console()

    remaining = list(sources)
    if len(remaining) != (not url1) + (not url2):
        raise click.UsageError("Give two reports, each as a file path or with --url1 / --url2.")

    ra1 = ReportAnalyzer(url=url1) if url1 else ReportAnalyzer(remaining.pop(0))
    ra2 = ReportAnalyzer(url=url2) if url2 else ReportAnalyzer(remaining.pop(0))

    try:
        if console:
            with console.status("[bold cyan]Comparing reports...[/bold cyan]"):
                result = ra1.compare_with(ra2)
        else:
            result = ra1.compare_with(ra2)

        if console:
            from rich.panel import Panel
            from rich.table import Table
            from rich import box

            score_pct = f"{result.similarity_score:.1%}"
            color = "green" if result.similarity_score >= 0.5 else ("yellow" if result.similarity_score >= 0.25 else "red")

            t = Table(box=box.ROUNDED, show_header=False, border_style="dim")
            t.add_column("Metric", style="bold")
            t.add_column("Value")
            t.add_row("Similarity Score", f"[bold {color}]{score_pct}[/bold {color}]")
            t.add_row("Label", result.similarity_label)
            t.add_row("Common Words", ", ".join(result.common_words[:15]) or "—")
            t.add_row("Unique to Report 1", ", ".join(result.unique_to_first[:10]) or "—")
            t.add_row("Unique to Report 2", ", ".join(result.unique_to_second[:10]) or "—")
            console.print(Panel(t, title="[bold]Report Comparison[/bold]", border_style=color))
        else:
            print(f"Similarity: {result.similarity_score:.1%} ({result.similarity_label})")
            print(f"Common words: {', '.join(result.common_words[:15])}")

    except Exception as e:
        if console:
            console.print(f"[bold red]Error:[/bold red] {e}")
        else:
            print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


@main.command()
@click.argument("source", required=False)
@click.option("--sentences", "-s", default=5, show_default=True,
              help="Number of sentences to include in the summary.")
@click.option("--url", "-u", default="", help="Summarize text from a URL.")
def summarize(source, sentences, url):
    """
    Generate an extractive summary of a report.

    \b
    Examples:
      report-analysis summarize annual_report.pdf --sentences 10
      report-analysis summarize --url https://example.com/report -s 3
    """
    from report_analysis import ReportAnalyzer

    if bool(source) == bool(url):
        raise click.UsageError("Give either a SOURCE or --url.")

    console = _get_console()
    ra = ReportAnalyzer(url=url) if url else ReportAnalyzer(source)

    try:
        if console:
            with console.status("[bold cyan]Summarizing...[/bold cyan]"):
                result = ra.analyze(include=["summary"], summary_sentences=sentences)
        else:
            result = ra.analyze(include=["summary"], summary_sentences=sentences)

        if result.summary:
            if console:
                from rich.markup import escape
                from rich.panel import Panel
                text = "\n\n".join(
                    f"[bold cyan]{i}.[/bold cyan] {escape(s)}"
                    for i, s in enumerate(result.summary.sentences, 1)
                )
                console.print(Panel(text, title=f"[bold]Summary ({sentences} sentences)[/bold]",
                                    border_style="green"))
            else:
                for i, s in enumerate(result.summary.sentences, 1):
                    print(f"{i}. {s}")

    except Exception as e:
        if console:
            console.print(f"[bold red]Error:[/bold red] {e}")
        else:
            print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
