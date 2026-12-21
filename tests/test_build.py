import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build import ROOT, build, metadata
from guides import washroom_coverage


class BuildTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        shutil.copytree(ROOT / "web", self.root / "web")
        shutil.copyfile(ROOT / "tool.json", self.root / "tool.json")
        shutil.copyfile(ROOT / "README.md", self.root / "README.md")

    def edit(self, **changes):
        tool = json.loads((self.root / "tool.json").read_text())
        tool.update(changes)
        (self.root / "tool.json").write_text(json.dumps(tool))

    def test_build_is_scoped_to_web_and_escapes_metadata(self):
        (self.root / "private.txt").write_text("must not publish")
        self.edit(title='<img src=x onerror="bad()">')
        build(self.root)
        page = (self.root / "dist/index.html").read_text()
        self.assertIn('&lt;img', page)
        self.assertNotIn('<img', page)
        self.assertNotIn('{{', page)
        self.assertIn('href="./style.css"', page)
        self.assertFalse((self.root / "dist/private.txt").exists())
        self.assertTrue((self.root / "dist/.nojekyll").exists())

    def test_url_matches_tool_id(self):
        self.edit(url="/different/")
        with self.assertRaises(ValueError): metadata(self.root)

    def test_vancouver_reports_missing_hours_without_losing_facilities(self):
        listed = dict(kind='Washroom', winter='10:00 am - Dusk', summer='8:00 am - Dusk', accessible='No')
        blank = dict(kind='Washroom', winter=None, summer=None, accessible=None)
        status = dict(washrooms=2, fountains=1, count=3)
        rows = [listed, blank, dict(kind='Fountain')]
        self.assertEqual(washroom_coverage(rows, status), dict(winter=1, summer=1, accessible=1))
        for invalid in [rows[1:], [blank, blank, rows[-1]], [listed, dict(kind='Washroom'), rows[-1]],
                        [listed, dict(blank, winter=7), rows[-1]]]:
            with self.assertRaises(ValueError):
                washroom_coverage(invalid, status)
        build(self.root)
        output = self.root / 'dist'
        actual = json.loads((output / 'status.json').read_text())
        coverage = actual['washroom_coverage']
        self.assertIn(f"winter hours for {coverage['winter']} of {actual['washrooms']} washrooms",
                      (output / 'cities/vancouver/index.html').read_text())

    def test_requires_a_source_sentence_and_a_guide_note(self):
        (self.root / "README.md").write_text("# A tool")
        with self.assertRaisesRegex(ValueError, "README note"):
            metadata(self.root)
        self.edit(data_info={"mode": "local", "detail": ""})
        with self.assertRaisesRegex(ValueError, "homepage card"):
            metadata(self.root)

    def test_browser_access_is_explicit(self):
        self.edit(access="install")
        with self.assertRaisesRegex(ValueError, "immediately usable"):
            metadata(self.root)

    def test_failed_build_keeps_existing_output(self):
        build(self.root)
        existing = (self.root / "dist/index.html").read_bytes()
        self.edit(source="javascript:bad()")
        with self.assertRaises(ValueError): build(self.root)
        self.assertEqual((self.root / "dist/index.html").read_bytes(), existing)


if __name__ == "__main__": unittest.main()
