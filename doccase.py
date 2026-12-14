"""Check repository-relative Markdown links without network access."""
import argparse
import os
import re
from pathlib import Path
from urllib.parse import unquote, quote

LINK = re.compile(r'\[[^\]]*\]\(\s*(?:<([^>]+)>|((?:[^()\s]|\([^()\s]*\))+))(?:\s+"[^"]*")?\s*\)')
FENCE = re.compile(r'^ {0,3}(`{3,}|~{3,})')


def links(source):
    fence = None
    for number, line in enumerate(source.splitlines(), 1):
        if fence:
            if re.fullmatch(r' {0,3}' + fence[0] + '{' + str(len(fence)) + r',}\s*', line):
                fence = None
            continue
        match = FENCE.match(line)
        if match:
            fence = match[1]
            continue
        line = re.sub(r'(`+).*?\1', '', line)
        for match in LINK.finditer(line):
            yield number, match[1] or match[2]


def check(root, parent, url):
    path = re.split('[?#]', url, 1)[0]
    if not path or re.match(r'^([a-zA-Z][\w+.-]*:|/)', path):
        return
    current = parent
    corrected = []
    changed = False
    for part in unquote(path).split('/'):
        if part in ('', '.'):
            continue
        if part == '..':
            if current == root:
                return 'outside repository'
            current = current.parent
        else:
            if not current.is_dir():
                return 'not a directory'
            names = [p.name for p in current.iterdir()]
            if part not in names:
                matches = [n for n in names if n.casefold() == part.casefold()]
                if not matches:
                    return 'missing'
                if len(matches) > 1:
                    return 'ambiguous case'
                part = matches[0]
                changed = True
            current = current / part
            if current.is_symlink():
                return 'symlink skipped'
        corrected.append(part)
    if changed:
        return 'case mismatch -> ' + quote('/'.join(corrected)) + url[len(path):]


def scan(root):
    for folder, dirs, files in os.walk(root, onerror=raise_error):
        dirs[:] = sorted(set(dirs) - {'.git', 'node_modules', '.venv'})
        for name in sorted(files):
            file = Path(folder) / name
            if file.suffix.lower() != '.md' or file.is_symlink():
                continue
            for line, url in links(file.read_text(encoding='utf-8')):
                issue = check(root, file.parent, url)
                if issue:
                    yield f'{file.relative_to(root)}:{line}: {url} — {issue}'


def raise_error(error):
    raise error


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', nargs='?', default='.', type=Path)
    args = parser.parse_args()
    try:
        issues = list(scan(args.root.resolve()))
    except (OSError, UnicodeError) as error:
        parser.error(str(error))
    for issue in issues:
        print(issue)
    print(f'{len(issues)} issue(s)')
    raise SystemExit(int(bool(issues)))
