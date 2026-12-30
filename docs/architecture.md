# Architecture

```
src/report_analysis/
├── __init__.py      public API: ReportAnalyzer, __version__
├── _version.py      single source of the version number
├── analyzer.py      orchestration: load text, run modules, build AnalysisResult
├── cli.py           `report-analysis` command (click)
├── loaders/         input → plain text (txt, pdf, docx, url)
├── core/            one analysis per module, text → result dataclass
└── output/          terminal display and JSON / CSV / HTML export
```

Data flows one way: `loaders` → `analyzer` → `core` → `output`.

## Adding an analysis module

1. Create `core/<name>.py` with a result dataclass (with `to_dict()`) and a function taking text.
2. In `analyzer.py`, add the name to `ALL_MODULES`, a field to `AnalysisResult`, and the call in `analyze()`.
3. Display it in `output/formatter.py` and export it in `output/exporter.py`.
4. Add `tests/test_<name>.py`.

## Adding a loader

Create `loaders/<type>_loader.py` returning a string, and route the file extension in
`ReportAnalyzer._load_text`.

## Dependencies

Only `nltk`, `click` and `rich` are required. Everything else is in the `full` extra and is
imported lazily. NLTK data is downloaded on first use.
