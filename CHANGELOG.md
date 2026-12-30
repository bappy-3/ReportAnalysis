# Changelog

All notable changes to ReportAnalysis will be documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/).

---

## [Unreleased]

### Fixed
- Average VADER scores per sentence so long reports do not saturate compound sentiment; retain existing label/confidence thresholds and report optional TextBlob scores separately (#30, #29).

---

## [1.1.1] — 2026-12-30

### Fixed
- Decimals and common abbreviations no longer split sentences (#25)
- Text inside DOCX tables is now read (#26)
- Named entity failures now raise a `RuntimeWarning` instead of passing silently (#28)
- CLI exports from stdin or a URL use `analysis.<ext>` instead of `analysis_analysis.<ext>` (#27).

### Added
- Offline PDF and DOCX loader tests cover ordered extraction, empty documents,
  missing paths and helpful errors for missing optional dependencies (#32).

---

## [1.1.0] — 2026-12-30

### Security
- CSV export now stops report text from running as a spreadsheet formula
- HTML export now escapes text taken from the analyzed report

### Fixed
- CLI `compare` and `summarize` work with URLs alone
- Unknown module names raise `ValueError` instead of being ignored
- A missing report file raises `FileNotFoundError` instead of being analyzed as text
- Text in square brackets is shown literally in terminal output
- URLs that return non-text content, such as PDFs, are rejected with a clear message
- Accented words and contractions count as single words
- Zero or negative summary and keyword counts raise `ValueError`
- Language detection gives the same result every run and keeps a confidence of 0.0
- Comparison words are ranked by frequency instead of alphabetically
- Download `maxent_ne_chunker_tab`, needed for named entities on newer NLTK versions
- Download `stopwords`, needed for RAKE keyphrases
- Legacy `.doc` files now fail with a clear message

### Changed
- Removed unused imports; lint now checks for them
- Moved to a `src/` layout; packaging consolidated in `pyproject.toml` (hatchling)

### Added
- SMOG, ARI and named entities in CSV export
- README notes on supported files and offline NLTK setup
- Contributing guide, code of conduct, security policy and docs
- GitHub CI, release workflow, issue and pull request templates
- `py.typed` marker

---

## [1.0.0] — 2026-03-05

### Added
- `ReportAnalyzer` class for unified high-level API
- **Sentiment analysis** — VADER + TextBlob ensemble with confidence scoring
- **Readability** — Flesch Reading Ease, Flesch-Kincaid Grade, Gunning Fog, SMOG, ARI
- **Keyword extraction** — TF-IDF ranked keywords + RAKE multi-word keyphrases
- **Extractive summarization** — frequency-weighted sentence scoring
- **Text statistics** — word/sentence/paragraph counts, reading time, vocabulary richness
- **Named Entity Recognition** — People, Organizations, Locations via NLTK
- **Language detection** — via langdetect with ISO 639-1 codes
- **Report comparison** — cosine similarity (TF-IDF) with Jaccard fallback
- **Multi-format loaders** — plain text, PDF (pdfplumber), DOCX (python-docx), URL
- **Rich terminal output** — colored panels and tables via `rich`
- **Export** — JSON, CSV, HTML self-contained report
- **CLI** — `report-analysis analyze / compare / summarize` subcommands
- Full type annotations and docstrings throughout

### Changed
- Complete rewrite from v0.2 single-file proof of concept

---

## [0.2] — 2024

### Added
- Basic VADER sentiment analysis on raw text input
