"""Check repository-relative Markdown links without network access."""
import sys
import tempfile
import argparse
import os
import re
from pathlib import Path
from urllib.parse import unquote, quote

LINK = re.compile(r'\[[^\]]*\]\(\s*(?:<([^>]+)>|((?:[^()\s]|\([^()\s]*\))+))(?:\s+"[^"]*")?\s*\)')
FENCE = re.compile(r'^ {0,3}(`{3,}|~{3,})')


IMPORT = re.compile(r'(?<!\S)@((?:\.{1,2}/)?[\w.-]+(?:/[\w.-]+)*\.[a-zA-Z0-9]+)(?=\s|$)')
INLINE = re.compile(r'(`+).*?\1')
VERSION = '0.2.0'


def references(lines, instructions):
    fence = None
    comment = False
    for index, line in enumerate(lines):
        if fence:
            if re.fullmatch(r' {0,3}' + fence[0] + '{' + str(len(fence)) + r',}\s*', line):
                fence = None
            continue
        if comment:
            comment = '-->' not in line
            continue
        match = FENCE.match(line)
        if match:
            fence = match[1]
            continue
        if '<!--' in line:
            comment = '-->' not in line.split('<!--')[-1]
            continue
        if line.startswith(('    ', '\t')):
            continue
        masked = INLINE.sub(lambda m: ' ' * len(m[0]), line)
        occupied = []
        for match in LINK.finditer(masked):
            occupied.append(match.span())
            start, end = match.span(1 if match[1] else 2)
            if line[start:end] == masked[start:end]:
                yield index, start, end, False
        if instructions:
            for match in IMPORT.finditer(masked):
                if not any(a <= match.start() < b for a, b in occupied):
                    yield index, *match.span(1), True


def check(root, parent, url):
    path = re.split('[?#]', url, 1)[0]
    if not path or re.match(r'^([a-zA-Z][\w+.-]*:|/)', path):
        return
    current = parent
    corrected = []
    changed = False
    for part in unquote(path, errors='surrogateescape').split('/'):
        if '/' in part or '\x00' in part or any(0xdc80 <= ord(c) <= 0xdcff for c in part):
            return 'invalid path'
        if part in ('', '.'):
            corrected.append(part)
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


def replace_file(file, original, updated):
    with tempfile.NamedTemporaryFile(dir=file.parent, delete=False) as out:
        temp = Path(out.name)
        try:
            out.write(updated)
            out.close()
            if file.is_symlink() or file.read_bytes() != original:
                raise OSError(f'{file} changed during scan')
            temp.chmod(file.stat().st_mode & 0o777)
            temp.replace(file)
        finally:
            temp.unlink(missing_ok=True)


def scan(root, fixes=None):
    for folder, dirs, files in os.walk(root, onerror=raise_error):
        dirs[:] = sorted(set(dirs) - {'.git', 'node_modules', '.venv'})
        for name in sorted(files):
            file = Path(folder) / name
            if file.suffix.lower() != '.md' or file.is_symlink():
                continue
            if not file.is_file():
                continue
            original = file.read_bytes()
            lines = original.decode('utf-8').splitlines(keepends=True)
            instructions = name.upper() in {'CLAUDE.MD', 'AGENTS.MD'}
            edits = []
            for i, start, end, literal in references(lines, instructions):
                url = lines[i][start:end]
                issue = check(root, file.parent, url)
                if not issue:
                    continue
                label = f'{file.relative_to(root)}:{i+1}: {url} — {issue}'
                if fixes is not None and issue.startswith('case mismatch -> '):
                    target = issue.split(' -> ', 1)[1]
                    edits.append((i, start, end, unquote(target) if literal else target))
                    fixes.append(label)
                else:
                    yield label
            if edits:
                for i, start, end, target in sorted(edits, reverse=True):
                    lines[i] = lines[i][:start] + target + lines[i][end:]
                replace_file(file, original, ''.join(lines).encode('utf-8'))


def raise_error(error):
    raise error


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', nargs='?', default='.', type=Path)
    parser.add_argument('--version', action='version', version='DocCase ' + VERSION)
    parser.add_argument('--fix', action='store_true', help='write unique case corrections')
    parser.add_argument('--color', choices=['auto', 'always', 'never'], default='auto')
    args = parser.parse_args()
    color = args.color == 'always' or (args.color == 'auto' and sys.stdout.isatty()
                                      and 'NO_COLOR' not in os.environ)

    def report(message, code):
        print(f'\033[{code}m{message}\033[0m' if color else message)

    fixes = []
    try:
        root = args.root.resolve()
        issues = list(scan(root, fixes if args.fix else None))
        if fixes:
            issues = list(scan(root))
    except (OSError, UnicodeError) as error:
        parser.error(str(error))
    for fix in fixes:
        report('Fixed ' + fix, 32)
    for issue in issues:
        report(issue, 33 if 'case mismatch -> ' in issue else 31)
    report(f'DocCase {VERSION} | {len(fixes)} fixed | {len(issues)} issue(s)', 31 if issues else 32)
    raise SystemExit(int(bool(issues)))
