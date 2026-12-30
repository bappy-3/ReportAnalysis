# ReportAnalysis

[![CI](https://github.com/bappy-3/ReportAnalysis/actions/workflows/ci.yml/badge.svg)](https://github.com/bappy-3/ReportAnalysis/actions/workflows/ci.yml)
[![PyPI version](https://badge.fury.io/py/ReportAnalysis.svg)](https://badge.fury.io/py/ReportAnalysis)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**A powerful, batteries-included Python package for analyzing reports.**

Drop in any report — as a text string, PDF, Word document (.docx), or URL — and instantly get sentiment analysis, readability scores, keywords, summaries, named entities, language detection, and much more. Ships with a full CLI and export to JSON, CSV, and HTML.

---

## Features

| Feature | Description |
|---|---|
| Sentiment Analysis | VADER + TextBlob ensemble with confidence scoring |
| Readability Scores | Flesch, Gunning Fog, SMOG, ARI — all computed offline |
| Keyword Extraction | TF-IDF keywords + RAKE multi-word keyphrases |
| Extractive Summary | Top N most informative sentences |
| Text Statistics | Word count, reading time, vocabulary richness, and more |
| Named Entity Recognition | People, Organizations, Locations via NLTK |
| Language Detection | Detects 50+ languages with ISO codes |
| Report Comparison | Cosine similarity score between two reports |
| Multi-format Loaders | Plain text, PDF, DOCX, and web URLs |
| CLI | `analyze` / `compare` / `summarize` subcommands |
| Export | JSON, CSV, and self-contained HTML reports |

---

## Installation

### Minimal install (core only)

```bash
pip install ReportAnalysis
```

### Full install (with PDF, DOCX, URL loaders and all analysis features)

```bash
pip install "ReportAnalysis[full]"
```

---

## Quick Start

### From a text string

```python
from report_analysis import ReportAnalyzer

ra = ReportAnalyzer("The quarterly results exceeded all expectations. Revenue grew 30%.")
result = ra.analyze()
result.show()  # Prints a formatted report to the terminal
```

### From a file

```python
from report_analysis import ReportAnalyzer

# Supports .txt, .pdf, .docx
ra = ReportAnalyzer("annual_report.pdf")
result = ra.analyze()

print(result.sentiment.label)          # "positive"
print(result.readability.grade_level)  # "College"
print(result.keywords.top_keywords[:5])

result.export("analysis.html")  # Export as a standalone HTML report
```

### From a URL

```python
ra = ReportAnalyzer(url="https://example.com/annual-report")
result = ra.analyze()
result.export("results.json")
```

### From a DOCX file

```python
ra = ReportAnalyzer("report.docx")
result = ra.analyze()
print(result.summary.text)
```

### Run only specific modules

```python
result = ra.analyze(
    include=["sentiment", "readability", "keywords"],
    top_keywords=15,
    summary_sentences=5,
)
```

### Compare two reports

```python
ra1 = ReportAnalyzer("Q1 report text here...")
ra2 = ReportAnalyzer("Q2 report text here...")

comparison = ra1.compare_with(ra2)
print(f"Similarity: {comparison.similarity_score:.1%}")  # e.g. "72.3%"
print(comparison.similarity_label)                        # "Similar"
print("Common words:", comparison.common_words[:10])
```

### Export results

```python
result.export("analysis.json")  # Machine-readable JSON
result.export("analysis.csv")   # Spreadsheet-friendly CSV
result.export("analysis.html")  # Standalone HTML report
```

---

## CLI Usage

```bash
# Analyze a file
report-analysis analyze report.pdf

# Analyze from a URL
report-analysis analyze --url https://example.com/annual-report

# Read from stdin
echo "Revenue increased by 30% this quarter." | report-analysis analyze -

# Run only specific modules
report-analysis analyze report.txt --include sentiment --include keywords

# Export results to HTML
report-analysis analyze report.pdf --export html --output results.html

# Compare two reports
report-analysis compare q1.pdf q2.pdf

# Summarize with 10 sentences
report-analysis summarize report.docx --sentences 10

# Show help
report-analysis --help
report-analysis analyze --help
```

---

## API Reference

### `ReportAnalyzer(source="", *, url="")`

| Parameter | Type | Description |
|---|---|---|
| `source` | `str` | Raw text string, or a path to a `.txt`, `.pdf`, or `.docx` file |
| `url` | `str` | URL to fetch and analyze (keyword-only argument) |

### `.analyze(include=None, summary_sentences=5, top_keywords=20)`

Runs the analysis pipeline and returns an `AnalysisResult` object.

| Parameter | Default | Description |
|---|---|---|
| `include` | `None` (all modules) | List of module names to run |
| `summary_sentences` | `5` | Number of sentences to include in the summary |
| `top_keywords` | `20` | Number of keywords to extract |

**Available modules:** `"stats"`, `"language"`, `"sentiment"`, `"readability"`, `"keywords"`, `"summary"`, `"entities"`

Sentiment, readability, keywords, summaries and named entities assume English. If language detection identifies non-English text while one of these modules is requested, results are retained with an `AnalysisResult.warnings` message. Warnings appear in the terminal and JSON, CSV and HTML exports. English or unknown language results do not trigger this warning; unknown detection does not establish that the text is English. Statistics-only analysis does not run language detection. The optional `langdetect` dependency improves detection; without it, many non-English inputs remain unknown.

### `AnalysisResult` — Fields

| Field | Type | Description |
|---|---|---|
| `.stats` | `StatsResult` | Word count, sentence count, reading time, vocabulary richness |
| `.sentiment` | `SentimentResult` | Label (positive/negative/neutral), compound score, confidence |
| `.readability` | `ReadabilityResult` | Flesch reading ease, Gunning Fog index, grade level |
| `.keywords` | `KeywordsResult` | TF-IDF scored keywords and RAKE keyphrases |
| `.summary` | `SummaryResult` | Extractive summary as sentence list |
| `.entities` | `EntitiesResult` | Named entities grouped by type |
| `.language` | `LanguageResult` | ISO language code and human-readable name |
| `.warnings` | `list[str]` | Limitations of the requested analysis |

### `AnalysisResult` — Methods

| Method | Description |
|---|---|
| `.show()` | Print a rich formatted report to the terminal |
| `.export(path)` | Export to `.json`, `.csv`, or `.html` |
| `.to_dict()` | Return the full result as a Python `dict` |

---

## Result Details

#### Sentiment

```python
result.sentiment.label             # "positive" | "negative" | "neutral"
result.sentiment.compound          # -1.0 to 1.0
result.sentiment.positive          # 0.0 to 1.0
result.sentiment.confidence        # "high" | "medium" | "low"
result.sentiment.textblob_polarity      # TextBlob polarity score
result.sentiment.textblob_subjectivity  # TextBlob subjectivity score
```

#### Readability

```python
result.readability.flesch_reading_ease   # 0-100 (higher = easier to read)
result.readability.flesch_kincaid_grade  # US school grade level
result.readability.gunning_fog           # Years of education needed
result.readability.smog_index            # SMOG grade level
result.readability.reading_ease_label    # "Very Easy", "Standard", "Difficult", etc.
result.readability.grade_level           # "High School", "College", etc.
```

#### Keywords

```python
result.keywords.tfidf_keywords   # [(word, score), ...]
result.keywords.rake_phrases     # [(phrase, score), ...]
result.keywords.top_keywords     # [word, ...] — plain list
result.keywords.top_phrases      # [phrase, ...] — plain list
```

#### Summary

```python
result.summary.sentences         # ["sentence 1", "sentence 2", ...]
result.summary.text              # Joined summary as a single string
result.summary.reduction_ratio   # 0.0-1.0 (proportion of text removed)
```

#### Named Entities

```python
result.entities.people           # ["Steve Jobs", ...]
result.entities.organizations    # ["Apple Inc.", ...]
result.entities.locations        # ["Cupertino", ...]
result.entities.entities         # {"PERSON": [...], "ORGANIZATION": [...], ...}
```

---

## Troubleshooting

### Offline or firewalled machines

NLTK data is downloaded on first use. To fetch it ahead of time, run this once while online:

```bash
python -m nltk.downloader vader_lexicon punkt punkt_tab stopwords words \
    averaged_perceptron_tagger averaged_perceptron_tagger_eng \
    maxent_ne_chunker maxent_ne_chunker_tab
```

### Supported files

Text files, `.pdf` and `.docx` are supported. Legacy `.doc` files are not: save them as `.docx`.
Scanned PDFs contain images rather than text, so run OCR on them first.

---

## Dependencies

**Installed with the core package:**
- `nltk` — tokenization, VADER sentiment, named entity recognition
- `click` — CLI framework
- `rich` — terminal output formatting

**Installed with `[full]` extras:**
- `textblob` — secondary sentiment signal and subjectivity scoring
- `scikit-learn` — TF-IDF keyword extraction and cosine similarity
- `rake-nltk` — RAKE multi-word keyphrase extraction
- `langdetect` — language detection
- `pdfplumber` — PDF text extraction
- `python-docx` — Word document (.docx) loading
- `requests` and `beautifulsoup4` — web page fetching and parsing

---

## Contributing

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for setup, tests and the branch model.

- [Architecture](docs/architecture.md)
- [Releasing](docs/releasing.md)
- [Changelog](CHANGELOG.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)
- [Security policy](SECURITY.md)

---

## License

MIT License — see [LICENSE](LICENSE) for details.

## Author

**Al Mustafiz Bappy**

- Website: [almustafizbappy.zerodevs.com](https://almustafizbappy.zerodevs.com/)
- GitHub: [@bappy-3](https://github.com/bappy-3)
- PyPI: [pypi.org/project/ReportAnalysis](https://pypi.org/project/ReportAnalysis/)
