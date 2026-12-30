"""
Export analysis results to JSON, CSV, and HTML.
"""

from __future__ import annotations

import json
import csv
import datetime
from html import escape
from pathlib import Path
from typing import TYPE_CHECKING

from report_analysis._version import __version__

if TYPE_CHECKING:
    from report_analysis.analyzer import AnalysisResult


def export_json(result: "AnalysisResult", output_path: str) -> str:
    """Export analysis result to JSON file."""
    data = _result_to_dict(result)
    path = Path(output_path)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return str(path.resolve())


def export_csv(result: "AnalysisResult", output_path: str) -> str:
    """Export analysis result summary to CSV file."""
    rows = _result_to_flat_rows(result)
    path = Path(output_path)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Metric", "Value"])
        writer.writerows([(name, _safe_cell(value)) for name, value in rows])
    return str(path.resolve())


def export_html(result: "AnalysisResult", output_path: str) -> str:
    """Export analysis result to a self-contained HTML report."""
    html = _build_html(result)
    path = Path(output_path)
    path.write_text(html, encoding="utf-8")
    return str(path.resolve())


def _safe_cell(value):
    """Stop spreadsheet apps from running report text as a formula."""
    if isinstance(value, str) and value.startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + value
    return value


def _result_to_dict(result: "AnalysisResult") -> dict:
    data: dict = {
        "generated_at": datetime.datetime.now().isoformat(),
        "text_preview": (result.text or "")[:300] + "..." if result.text and len(result.text) > 300 else result.text,
    }
    if result.stats:
        data["stats"] = result.stats.to_dict()
    if result.language:
        data["language"] = result.language.to_dict()
    if result.sentiment:
        data["sentiment"] = result.sentiment.to_dict()
    if result.readability:
        data["readability"] = result.readability.to_dict()
    if result.keywords:
        data["keywords"] = result.keywords.to_dict()
    if result.summary:
        data["summary"] = result.summary.to_dict()
    if result.entities:
        data["entities"] = result.entities.to_dict()
    if result.warnings:
        data["warnings"] = list(result.warnings)
    return data


def _result_to_flat_rows(result: "AnalysisResult") -> list:
    rows = []
    if result.stats:
        s = result.stats
        rows += [
            ("Word Count", s.word_count),
            ("Sentence Count", s.sentence_count),
            ("Reading Time", s.reading_time_label),
            ("Vocabulary Richness", f"{s.vocabulary_richness:.2%}"),
        ]
    if result.language:
        rows.append(("Language", result.language.name))
    if result.sentiment:
        s = result.sentiment
        rows += [
            ("Sentiment Label", s.label),
            ("Sentiment Compound", round(s.compound, 4)),
            ("Sentiment Confidence", s.confidence),
        ]
    if result.readability:
        r = result.readability
        rows += [
            ("Flesch Reading Ease", round(r.flesch_reading_ease, 2)),
            ("Flesch-Kincaid Grade", round(r.flesch_kincaid_grade, 2)),
            ("Gunning Fog", round(r.gunning_fog, 2)),
            ("SMOG Index", round(r.smog_index, 2)),
            ("Automated Readability Index", round(r.automated_readability_index, 2)),
            ("Reading Ease Label", r.reading_ease_label),
            ("Grade Level", r.grade_level),
        ]
    if result.keywords:
        top_kws = ", ".join(result.keywords.top_keywords[:10])
        rows.append(("Top Keywords", top_kws))
    if result.summary:
        rows.append(("Summary", result.summary.text[:500]))
    if result.entities:
        for entity_type, names in result.entities.entities.items():
            rows.append((f"Entities: {entity_type}", ", ".join(names)))
    rows.extend(("Warning", warning) for warning in result.warnings)
    return rows


def _build_html(result: "AnalysisResult") -> str:
    d = _result_to_dict(result)

    def section(title: str, content: str) -> str:
        return f"""
        <div class="section">
            <h2>{title}</h2>
            {content}
        </div>"""

    def table(rows: list, headers=("Metric", "Value")) -> str:
        rows_html = "".join(
            f"<tr><td><strong>{escape(str(k))}</strong></td><td>{escape(str(v))}</td></tr>"
            for k, v in rows
        )
        return f"<table><thead><tr><th>{headers[0]}</th><th>{headers[1]}</th></tr></thead><tbody>{rows_html}</tbody></table>"

    sections_html = ""

    if result.warnings:
        sections_html += section("Analysis warnings", "<ul>" + "".join(
            f"<li>{escape(warning)}</li>" for warning in result.warnings
        ) + "</ul>")

    if result.stats:
        s = result.stats
        sections_html += section("📝 Text Statistics", table([
            ("Words", s.word_count), ("Unique Words", s.unique_word_count),
            ("Sentences", s.sentence_count), ("Paragraphs", s.paragraph_count),
            ("Reading Time", s.reading_time_label),
            ("Vocabulary Richness", f"{s.vocabulary_richness:.1%}"),
        ]))

    if result.language:
        sections_html += section("🌐 Language", table([
            ("Detected Language", result.language.name),
            ("Code", result.language.code),
        ]))

    if result.sentiment:
        s = result.sentiment
        color = {"positive": "#2ecc71", "negative": "#e74c3c", "neutral": "#f39c12"}.get(s.label, "#95a5a6")
        badge = f'<span class="badge" style="background:{color}">{s.label.upper()}</span>'
        sections_html += section("😊 Sentiment Analysis", f"{badge}" + table([
            ("Label", s.label.upper()), ("Confidence", s.confidence),
            ("Compound", round(s.compound, 4)), ("Positive", f"{s.positive:.1%}"),
            ("Negative", f"{s.negative:.1%}"), ("Neutral", f"{s.neutral:.1%}"),
        ]))

    if result.readability:
        r = result.readability
        sections_html += section("📖 Readability", table([
            ("Flesch Reading Ease", f"{r.flesch_reading_ease:.1f} ({r.reading_ease_label})"),
            ("Flesch-Kincaid Grade", f"{r.flesch_kincaid_grade:.1f}"),
            ("Gunning Fog", f"{r.gunning_fog:.1f}"),
            ("SMOG Index", f"{r.smog_index:.1f}"),
            ("Grade Level", r.grade_level),
        ]))

    if result.keywords:
        kw_rows = [(kw, f"{sc:.4f}") for kw, sc in result.keywords.tfidf_keywords[:15]]
        sections_html += section("🔑 Top Keywords", table(kw_rows, ("Keyword", "Score")))

    if result.summary and result.summary.sentences:
        sents_html = "<ol>" + "".join(f"<li>{escape(s)}</li>" for s in result.summary.sentences) + "</ol>"
        sections_html += section("📋 Summary", sents_html)

    if result.entities and result.entities.entities:
        ent_rows = [(t, ", ".join(ns[:8])) for t, ns in result.entities.entities.items()]
        sections_html += section("🏷️ Named Entities", table(ent_rows, ("Type", "Entities")))

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Report Analysis Results</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
          background: #0f172a; color: #e2e8f0; padding: 2rem; line-height: 1.6; }}
  h1 {{ text-align: center; font-size: 2rem; margin-bottom: 0.5rem;
        background: linear-gradient(135deg, #38bdf8, #818cf8); -webkit-background-clip: text;
        -webkit-text-fill-color: transparent; }}
  .subtitle {{ text-align: center; color: #94a3b8; margin-bottom: 2rem; font-size: 0.9rem; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(400px, 1fr)); gap: 1.5rem; }}
  .section {{ background: #1e293b; border-radius: 12px; padding: 1.5rem;
              border: 1px solid #334155; }}
  .section h2 {{ font-size: 1rem; color: #38bdf8; margin-bottom: 1rem;
                 padding-bottom: 0.5rem; border-bottom: 1px solid #334155; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.9rem; }}
  th {{ background: #0f172a; color: #94a3b8; text-align: left;
        padding: 0.5rem 0.75rem; font-weight: 600; }}
  td {{ padding: 0.5rem 0.75rem; border-bottom: 1px solid #1e293b; }}
  tr:last-child td {{ border-bottom: none; }}
  tr:hover td {{ background: #0f172a; }}
  ol {{ padding-left: 1.5rem; }}
  ol li {{ margin-bottom: 0.5rem; color: #cbd5e1; }}
  .badge {{ display: inline-block; padding: 0.25rem 0.75rem; border-radius: 999px;
            font-weight: 700; font-size: 0.8rem; margin-bottom: 0.75rem; color: #fff; }}
</style>
</head>
<body>
<h1>Report Analysis</h1>
<p class="subtitle">Generated by ReportAnalysis v{__version__} · {d['generated_at']}</p>
<div class="grid">
{sections_html}
</div>
</body>
</html>"""
