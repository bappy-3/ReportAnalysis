# Releasing

One-time setup:

1. On PyPI, open the `ReportAnalysis` project, then *Publishing*, and add a GitHub trusted
   publisher: owner `bappy-3`, repository `ReportAnalysis`, workflow `release.yml`,
   environment `pypi`.
2. On GitHub, create an environment named `pypi` under *Settings → Environments*.

For each release:

1. On `develop`, set the version in `src/report_analysis/_version.py`.
2. Move the "Unreleased" entries in `CHANGELOG.md` under the new version and date.
3. Open a pull request from `develop` to `main` and merge it once CI passes.
4. Publish a GitHub release with tag `vX.Y.Z` on `main`. The release workflow uploads to PyPI.
