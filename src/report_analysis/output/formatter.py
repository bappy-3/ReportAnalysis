"""
Rich terminal output formatter.

Uses the `rich` library to display analysis results as beautiful
colored tables and panels in the terminal.
Falls back to plain print() if rich is not installed.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from report_analysis.analyzer import AnalysisResult


def _print_plain(result: "AnalysisResult") -> None:
    """Plain text fallback output."""
    print("\n" + "=" * 60)
    print("  REPORT ANALYSIS RESULTS")
    print("=" * 60)

    for warning in result.warnings:
        print(f"Warning: {warning}")

    if result.stats:
        s = result.stats
        print(f"\n[TEXT STATISTICS]")
        print(f"  Words         : {s.word_count}")
        print(f"  Sentences     : {s.sentence_count}")
        print(f"  Reading Time  : {s.reading_time_label}")
        print(f"  Vocabulary    : {s.vocabulary_richness:.1%} unique")

    if result.language:
        print(f"\n[LANGUAGE]")
        print(f"  Detected      : {result.language.name} ({result.language.code})")

    if result.sentiment:
        s = result.sentiment
        print(f"\n[SENTIMENT]")
        print(f"  Label         : {s.label.upper()} ({s.confidence} confidence)")
        print(f"  Compound      : {s.compound:.3f}")
        print(f"  Positive      : {s.positive:.1%}")
        print(f"  Negative      : {s.negative:.1%}")
        print(f"  Neutral       : {s.neutral:.1%}")

    if result.readability:
        r = result.readability
        print(f"\n[READABILITY]")
        print(f"  Ease          : {r.flesch_reading_ease:.1f} ({r.reading_ease_label})")
        print(f"  Grade Level   : {r.flesch_kincaid_grade:.1f} ({r.grade_level})")
        print(f"  Gunning Fog   : {r.gunning_fog:.1f}")

    if result.keywords:
        print(f"\n[KEYWORDS]")
        top = result.keywords.tfidf_keywords[:10]
        for kw, score in top:
            print(f"  {kw:<25} {score:.4f}")

    if result.summary:
        print(f"\n[SUMMARY]")
        for i, sent in enumerate(result.summary.sentences, 1):
            print(f"  {i}. {sent}")

    if result.entities:
        ents = result.entities.entities
        if ents:
            print(f"\n[NAMED ENTITIES]")
            for etype, names in ents.items():
                print(f"  {etype:<20}: {', '.join(names[:5])}")

    print("\n" + "=" * 60 + "\n")


def show_results(result: "AnalysisResult") -> None:
    """
    Display analysis results in the terminal using rich formatting.

    Args:
        result: AnalysisResult object from ReportAnalyzer.analyze().
    """
    try:
        from rich.console import Console
        from rich.table import Table
        from rich.panel import Panel
        from rich.columns import Columns
        from rich import box
        from rich.text import Text
        from rich.markup import escape

        console = Console()

        console.print()
        console.rule("[bold cyan]Report Analysis Results[/bold cyan]")
        console.print()

        for warning in result.warnings:
            console.print(Text(f"Warning: {warning}", style="yellow"))

        # ── Stats + Language ──────────────────────────────────────────
        if result.stats or result.language:
            stats_table = Table(box=box.ROUNDED, show_header=False, pad_edge=True,
                                border_style="dim")
            stats_table.add_column("Metric", style="bold cyan", no_wrap=True)
            stats_table.add_column("Value", style="white")

            if result.stats:
                s = result.stats
                stats_table.add_row("Words", str(s.word_count))
                stats_table.add_row("Unique Words", str(s.unique_word_count))
                stats_table.add_row("Sentences", str(s.sentence_count))
                stats_table.add_row("Paragraphs", str(s.paragraph_count))
                stats_table.add_row("Reading Time", s.reading_time_label)
                stats_table.add_row("Vocabulary Richness", f"{s.vocabulary_richness:.1%}")
                stats_table.add_row("Avg Word Length", f"{s.avg_word_length:.1f} chars")
                stats_table.add_row("Avg Sentence Length", f"{s.avg_sentence_length:.1f} words")

            if result.language:
                stats_table.add_row("Language", f"{result.language.name} ({result.language.code})")

            console.print(Panel(stats_table, title="[bold]Text Statistics[/bold]",
                                border_style="cyan"))

        # ── Sentiment ─────────────────────────────────────────────────
        if result.sentiment:
            s = result.sentiment
            label_color = {"positive": "green", "negative": "red", "neutral": "yellow"}.get(
                s.label, "white"
            )
            sent_table = Table(box=box.ROUNDED, show_header=False, border_style="dim")
            sent_table.add_column("Metric", style="bold", no_wrap=True)
            sent_table.add_column("Value")
            sent_table.add_row("Label", Text(s.label.upper(), style=f"bold {label_color}"))
            sent_table.add_row("Confidence", s.confidence or "—")
            sent_table.add_row("Compound Score", f"{s.compound:.4f}")
            sent_table.add_row("Positive", f"{s.positive:.1%}")
            sent_table.add_row("Negative", f"{s.negative:.1%}")
            sent_table.add_row("Neutral", f"{s.neutral:.1%}")
            if s.textblob_polarity is not None:
                sent_table.add_row("TextBlob Polarity", f"{s.textblob_polarity:.4f}")
                sent_table.add_row("TextBlob Subjectivity", f"{s.textblob_subjectivity:.4f}")
            console.print(Panel(sent_table, title="[bold]Sentiment Analysis[/bold]",
                                border_style=label_color))

        # ── Readability ───────────────────────────────────────────────
        if result.readability:
            r = result.readability
            read_table = Table(box=box.ROUNDED, show_header=False, border_style="dim")
            read_table.add_column("Score", style="bold", no_wrap=True)
            read_table.add_column("Value")
            read_table.add_row("Flesch Reading Ease", f"{r.flesch_reading_ease:.1f} — {r.reading_ease_label}")
            read_table.add_row("Flesch-Kincaid Grade", f"{r.flesch_kincaid_grade:.1f}")
            read_table.add_row("Gunning Fog Index", f"{r.gunning_fog:.1f}")
            read_table.add_row("SMOG Index", f"{r.smog_index:.1f}")
            read_table.add_row("Auto Readability Index", f"{r.automated_readability_index:.1f}")
            read_table.add_row("Estimated Grade Level", r.grade_level)
            console.print(Panel(read_table, title="[bold]Readability[/bold]",
                                border_style="blue"))

        # ── Keywords ──────────────────────────────────────────────────
        if result.keywords:
            kw_table = Table("Rank", "Keyword", "Score", box=box.ROUNDED,
                             border_style="dim", header_style="bold magenta")
            for i, (kw, score) in enumerate(result.keywords.tfidf_keywords[:15], 1):
                kw_table.add_row(str(i), escape(kw), f"{score:.4f}")

            ph_table = Table("Rank", "Keyphrase", "Score", box=box.ROUNDED,
                             border_style="dim", header_style="bold magenta")
            for i, (ph, score) in enumerate(result.keywords.rake_phrases[:10], 1):
                ph_table.add_row(str(i), escape(ph), f"{score:.1f}")

            console.print(Panel(Columns([kw_table, ph_table]),
                                title="[bold]Keywords & Phrases[/bold]",
                                border_style="magenta"))

        # ── Summary ───────────────────────────────────────────────────
        if result.summary and result.summary.sentences:
            summary_text = ""
            for i, sent in enumerate(result.summary.sentences, 1):
                summary_text += f"[bold cyan]{i}.[/bold cyan] {escape(sent)}\n\n"
            reduction = f"({result.summary.reduction_ratio:.0%} reduction from {result.summary.num_sentences_original} sentences)"
            console.print(Panel(summary_text.strip(),
                                title=f"[bold]Summary {reduction}[/bold]",
                                border_style="green"))

        # ── Named Entities ────────────────────────────────────────────
        if result.entities and result.entities.entities:
            ent_table = Table("Type", "Entities", box=box.ROUNDED,
                              border_style="dim", header_style="bold yellow")
            for etype, names in result.entities.entities.items():
                ent_table.add_row(etype, escape(", ".join(names[:8])))
            console.print(Panel(ent_table, title="[bold]Named Entities[/bold]",
                                border_style="yellow"))

        console.print()

    except ImportError:
        _print_plain(result)
