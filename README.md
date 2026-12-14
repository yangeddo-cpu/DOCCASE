# DocCase

[![PyPI](https://img.shields.io/pypi/v/doccase)](https://pypi.org/project/doccase/)
[![GitHub release downloads](https://img.shields.io/github/downloads/yangeddo-cpu/DOCCASE/total?label=GitHub%20downloads)](https://github.com/yangeddo-cpu/DOCCASE/releases)
[![Check](https://github.com/yangeddo-cpu/DOCCASE/actions/workflows/check.yml/badge.svg)](https://github.com/yangeddo-cpu/DOCCASE/actions/workflows/check.yml)
[![MIT](https://img.shields.io/badge/license-MIT-126451)](LICENSE)

[中文说明](README.zh-CN.md) · [Download the browser edition](https://github.com/yangeddo-cpu/DOCCASE/releases/download/v1.1.0/DocCase.html) · [Report an issue](https://github.com/yangeddo-cpu/DOCCASE/issues)

Your README links to `docs/start.md`. Git tracks `Docs/Start.md`. The link works on a case-insensitive Mac and breaks on GitHub. DocCase checks local Markdown links and images one path component at a time, then prints the file, line and suggested spelling.

## Quick start

Use Python 3.9 or newer, preferably in a virtual environment.

```sh
python3 -m pip install doccase
doccase .
```

![DocCase CLI demo](demo.svg)

Scans are read-only by default. Review the suggestions before running `doccase . --fix`. Only unique case matches are repaired. Missing files need manual attention. You can also download [the standalone script](doccase.py) and run `python3 doccase.py .`. Exit codes are 0 for clean, 1 for findings and 2 for input errors.

## Browser edition

[Download DocCase.html](https://github.com/yangeddo-cpu/DOCCASE/releases/download/v1.1.0/DocCase.html) and open it in a desktop browser. Click Run example for a demo or Choose folder to scan a folder locally. Enter a public GitHub repository URL for a default-branch scan using GitHub's API (40 Markdown files maximum, 2 MB each, subject to rate limits). The bilingual browser UI checks common inline paths and exports a static SVG badge. Regenerate it after changes. Use the CLI for repairs and bilingual outlines.

## GitHub Action

[GitHub Marketplace · DocCase Markdown check](https://github.com/marketplace/actions/doccase-markdown-check)

Save as `.github/workflows/docs.yml`. Missing paths and case mismatches fail the check. Outline differences are advisory. Use Ubuntu with Python 3.9+.

```yaml
name: Documentation
on: [push, pull_request]
permissions:
  contents: read
jobs:
  links:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: yangeddo-cpu/doccase-action@v1.1.0
        with:
          root: '.'
          bilingual: 'true'
```

## Offline report

```sh
doccase . --html report.html
doccase . --bilingual
```

Open the new HTML file in any browser. Choose a fresh filename each time. The report contains local paths, so review it before sharing. Link health is the percentage of checked local references that passed, rounded down. Repeated links count separately. No references gives N/A.

Both commands compare matching pairs such as guide.md and guide.zh-CN.md in the same folder. Differences in the sequence of heading levels are advisory. Only headings starting with one to six # characters at column one followed by whitespace are compared. Missing translations and meaning are outside this check.

## Repairs and AI instruction files

Run the first command to preview. Review the diff after using the second on a clean Git working tree.

```sh
doccase .
doccase . --fix
git diff
```

Only unique case mismatches with an existing target are rewritten. Files are replaced individually, then rescanned. Missing and ambiguous paths remain findings. A failure can leave earlier files updated. URLs may be percent-encoded during repair.

In AGENTS.md and CLAUDE.md, DocCase also checks whitespace-delimited references like `@./docs/guide.md`. Use a file extension and no spaces. Plain prose and shell commands are not interpreted. Lines containing HTML comments and indented code are skipped.

Yellow indicates a suggested correction, red an unresolved issue and green a repair or clean result. Use `--color always` or `--color never` to override automatic terminal detection. Auto mode respects `NO_COLOR`.

## Scope

Scans UTF-8 .md files for common single-line relative links and images. Supports percent escapes and angle-bracket paths with spaces. Ignores fenced code, simple inline code, external URLs and root-relative links. Does not validate anchors, Git tracking or reference definitions. Complex Markdown can produce false positives. Symlink targets and paths outside the root are flagged without following them.

## Contribute

Run `python3 -m unittest -v`. Please include a minimal Markdown example, file tree and expected output with bug reports.
