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
