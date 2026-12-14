# DocCase

Catch Markdown links that work on a case-insensitive Mac but break on GitHub or Linux. DocCase compares each path component with the names on disk. It runs offline and never edits your files.

[中文说明](README.zh-CN.md) · [MIT](LICENSE)

## Quick start

Download [doccase.py](doccase.py) and run it with Python 3.9 or newer. No package installation required.

```sh
python3 doccase.py /path/to/repository
```

If README.md links to docs/setup.md but the file is Docs/Setup.md, you get a suggested replacement:

```text
README.md:8: docs/setup.md#install — case mismatch -> Docs/Setup.md#install
DocCase 0.2.0 | 0 fixed | 1 issue(s)
```

Exit codes are 0 for clean, 1 for findings and 2 for input errors. See the [CI example](.github/workflows/check.yml).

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
