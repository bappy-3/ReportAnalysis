# Changelog

All notable changes to ReportAnalysis will be documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/).

---

## [Unreleased]

### Security
- HTML export now escapes text taken from the analyzed report

### Fixed
- Download `maxent_ne_chunker_tab`, needed for named entities on newer NLTK versions
- Download `stopwords`, needed for RAKE keyphrases
- Legacy `.doc` files now fail with a clear message

### Changed
- Moved to a `src/` layout; packaging consolidated in `pyproject.toml` (hatchling)

### Added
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
