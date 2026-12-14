![DocCase](doccase.svg)

# DocCase

Catch Markdown links that work on a case-insensitive Mac but break on GitHub or Linux. DocCase compares each path component with the names on disk. It runs offline and only edits files with `--fix`.

[中文说明](README.zh-CN.md) · [MIT](LICENSE)

[Try DocCase online](https://doccase-yangeddo.slategrouse16.chatgpt.site/?lang=en) · Switch languages without uploading local files.

## GitHub Action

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
      - uses: yangeddo-cpu/DOCCASE@v1.1.0
        with:
          root: '.'
          bilingual: 'true'
```

## Browser edition

[Download DocCase.html](https://github.com/yangeddo-cpu/DOCCASE/releases/download/v1.1.0/DocCase.html) and open it in a desktop browser. Click Run example for a demo or Choose folder to scan a folder locally. Enter a public GitHub repository URL for a default-branch scan using GitHub's API (40 Markdown files maximum, 2 MB each, subject to rate limits). The bilingual browser UI checks common inline paths and exports a static SVG badge. Regenerate it after changes. Use the CLI for repairs and bilingual outlines.

## Install the CLI

```sh
python3 -m pip install https://github.com/yangeddo-cpu/DOCCASE/releases/download/v1.1.0/doccase-1.1.0-py3-none-any.whl
doccase . --bilingual
```

Use a virtual environment or run the standalone script below.

## Quick start

Download [doccase.py](doccase.py) and run it with Python 3.9 or newer. No package installation required.

```sh
python3 doccase.py /path/to/repository
```

If README.md links to docs/setup.md but the file is Docs/Setup.md, you get a suggested replacement:

```text
README.md:8: docs/setup.md#install — case mismatch -> Docs/Setup.md#install
DocCase 1.1.0 | 0 fixed | 1 issue(s)
```

Exit codes are 0 for clean, 1 for findings and 2 for input errors. See the [CI example](.github/workflows/check.yml).

## Offline report · 0.3.0

```sh
python3 doccase.py . --html report.html
python3 doccase.py . --bilingual
```

Open the new HTML file in any browser. Choose a fresh filename each time. The report contains local paths, so review it before sharing. Link health is the percentage of checked local references that passed, rounded down. Repeated links count separately. No references gives N/A.

Both commands compare matching pairs such as guide.md and guide.zh-CN.md in the same folder. Differences in the sequence of heading levels are advisory. Only headings starting with one to six # characters at column one followed by whitespace are compared. Missing translations and meaning are outside this check.

## What's new in 0.2.0

Run the first command to preview. Review the diff after using the second on a clean Git working tree.

```sh
python3 doccase.py .
python3 doccase.py . --fix
git diff
```

Only unique case mismatches with an existing target are rewritten. Files are replaced individually, then rescanned. Missing and ambiguous paths remain findings. A failure can leave earlier files updated. URLs may be percent-encoded during repair.

In AGENTS.md and CLAUDE.md, DocCase also checks whitespace-delimited references like `@./docs/guide.md`. Use a file extension and no spaces. Plain prose and shell commands are not interpreted. Lines containing HTML comments and indented code are skipped.

Yellow indicates a suggested correction, red an unresolved issue and green a repair or clean result. Use `--color always` or `--color never` to override automatic terminal detection. Auto mode respects `NO_COLOR`.

## Scope

Scans UTF-8 .md files for common single-line relative links and images. Supports percent escapes and angle-bracket paths with spaces. Ignores fenced code, simple inline code, external URLs and root-relative links. Does not validate anchors, Git tracking or reference definitions. Complex Markdown can produce false positives. Symlink targets and paths outside the root are flagged without following them.

## Contribute

Run `python3 -m unittest -v`. Please include a minimal Markdown example, file tree and expected output with bug reports.
