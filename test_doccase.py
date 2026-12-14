import tempfile
import unittest
from pathlib import Path
from doccase import scan


class Tests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / 'Docs').mkdir()
        (self.root / 'Docs/A B.txt').touch()

    def run_scan(self, text):
        (self.root / 'README.md').write_text(text, encoding='utf8')
        return list(scan(self.root))

    def test_case(self):
        self.assertEqual(self.run_scan('hi\n![x](docs/a%20b.txt#one)'),
                         ['README.md:2: docs/a%20b.txt#one — case mismatch -> Docs/A%20B.txt#one'])

    def test_valid(self):
        self.assertFalse(self.run_scan('[a](<Docs/A B.txt>) [b](https://example.org) [c](#a)'))

    def test_code(self):
        self.assertFalse(self.run_scan('~~~md\n[x](bad)\n~~~\n`[x](bad)`'))

    def test_missing(self):
        self.assertIn('missing', self.run_scan('[x](missing.png "title")')[0])

    def test_escape(self):
        self.assertIn('outside', self.run_scan('[x](../x)')[0])

    def test_nested(self):
        (self.root / 'Docs/index.md').write_text('[home](../README.md)')
        self.assertFalse(self.run_scan(''))

    def test_fix_preserves_text(self):
        file = self.root / 'README.md'
        old = '`[x](bad)` [x](docs/A%20b.txt?q=1#x) ![](docs/a%20b.txt)\r\n'
        file.write_bytes(old.encode())
        fixes = []
        self.assertEqual(list(scan(self.root, fixes)), [])
        self.assertEqual(len(fixes), 2)
        self.assertEqual(file.read_bytes(), b'`[x](bad)` [x](Docs/A%20B.txt?q=1#x) ![](Docs/A%20B.txt)\r\n')
        self.assertEqual(list(scan(self.root)), [])

    def test_instructions(self):
        (self.root / 'Docs/规则.md').touch()
        for name in ('AGENTS.md', 'CLAUDE.md'):
            (self.root / name).write_text('@./docs/规则.md\n`@fake.md`\n@missing.txt\n')
        self.assertEqual(len(self.run_scan('@ignore.md')), 4)
        fixes = []
        self.assertEqual(len(list(scan(self.root, fixes))), 2)
        self.assertEqual(len(fixes), 2)
        self.assertTrue((self.root / 'CLAUDE.md').read_text().startswith('@./Docs/规则.md'))

    def test_no_write_by_default(self):
        source = '[x](docs/a%20b.txt)'
        self.assertTrue(self.run_scan(source))
        self.assertEqual((self.root / 'README.md').read_text(), source)

    def test_ignored(self):
        self.assertFalse(self.run_scan('<!--\n[x](bad)\n-->\n    [x](bad)'))

    def test_symlink(self):
        (self.root / 'alias').symlink_to(self.root / 'Docs')
        self.assertIn('symlink', self.run_scan('[x](alias/A%20B.txt)')[0])

    def test_cli(self):
        import subprocess
        import sys
        script = Path(__file__).with_name('doccase.py')
        self.run_scan('[x](docs/a%20b.txt)')
        def run(*args):
            return subprocess.run([sys.executable, script, self.root, *args],
                                  capture_output=True, text=True)
        preview = run('--color', 'always')
        self.assertEqual(preview.returncode, 1)
        self.assertIn('\033[33m', preview.stdout)
        self.assertIn("\033[0m", preview.stdout)
        fixed = run('--fix', '--color', 'never')
        self.assertEqual(fixed.returncode, 0)
        self.assertNotIn('\033', fixed.stdout)
        self.assertIn('1 fixed', fixed.stdout)
        self.assertIn('0 fixed', run('--fix').stdout)

    def test_health(self):
        from doccase import health
        self.assertEqual(health(0, 0), 'N/A')
        self.assertEqual(health(3, 1), '66%')

    def test_outline(self):
        from doccase import compare
        self.run_scan('# Title\n~~~\n## ignored\n~~~')
        other = self.root / 'README.zh-CN.md'
        other.write_text('# 标题\n', encoding='utf8')
        stats = {'files': {}, 'links': 0}
        list(scan(self.root, stats=stats))
        self.assertEqual(compare(stats['files']), (1, []))
        other.write_text('# 标题\n## 示例', encoding='utf8')
        list(scan(self.root, stats=stats))
        self.assertEqual(len(compare(stats['files'])[1]), 1)

    def test_report(self):
        import subprocess
        import sys
        self.run_scan('[a](README.md) [b](bad&name) [c](https://example.org) [d](#x)')
        output = self.root / 'report.html'
        cmd = [sys.executable, Path(__file__).with_name('doccase.py'), self.root, '--html', output]
        self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 1)
        page = output.read_text(encoding='utf8')
        self.assertIn('50%', page)
        self.assertIn('bad&amp;name', page)
        self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 2)
        self.assertEqual(output.read_text(encoding='utf8'), page)
