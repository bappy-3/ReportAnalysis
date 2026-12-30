# Contributing to ReportAnalysis

Thanks for helping out. Bug reports, documentation fixes and code are all welcome.

## Setup

```bash
git clone https://github.com/bappy-3/ReportAnalysis.git
cd ReportAnalysis
git switch develop
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
python -m nltk.downloader vader_lexicon punkt punkt_tab averaged_perceptron_tagger averaged_perceptron_tagger_eng maxent_ne_chunker maxent_ne_chunker_tab words stopwords
```

## Checks

```bash
ruff check .
pytest
```

CI runs the same checks on every pull request.

## Branches

| Branch | Purpose |
|---|---|
| `main` | Released code. Each release is tagged `vX.Y.Z`. |
| `develop` | Next release. Pull requests go here. |
| `feature/<name>`, `fix/<name>` | Your work, branched from `develop`. |
| `hotfix/<name>` | Urgent fix, branched from `main`, merged into `main` and `develop`. |

## Pull requests

1. Open an issue first for large changes.
2. Keep each pull request to one topic.
3. Use [Conventional Commits](https://www.conventionalcommits.org/) (`feat:`, `fix:`, `docs:`, ...).
4. Add tests and a line in `CHANGELOG.md` under "Unreleased".

Keep optional dependencies optional: import them inside the function that needs them.

By contributing you agree that your work is released under the [MIT License](LICENSE)
and that you will follow the [Code of Conduct](CODE_OF_CONDUCT.md).
