import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

from logincheck.exports import FILES
from logincheck.reports import Entry, save_report


def values(path):
    with ZipFile(path) as book:
        sheet = ElementTree.fromstring(book.read("xl/worksheets/sheet1.xml"))
        return list(sheet.itertext())


class ExportTests(unittest.TestCase):
    def test_report_bundle_and_replacement(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            now = datetime.now(timezone.utc)
            case = Entry("TC-09 Leading space", "Failed", 0.5, screenshot="screenshots/one.png")
            rows = [Entry("Credentials", "Failed", 1, cases=[case], browser="Chrome 156"),
                    Entry("Credentials", "Passed", 2, browser="Firefox 153")]
            html = save_report(rows, now, 3, folder, suite=True)
            self.assertEqual({p.name for p in folder.iterdir()}, {*FILES, "screenshots"})
            self.assertTrue((folder / "Test_Summary.pdf").read_bytes().startswith(b"%PDF"))
            self.assertIn("Different", values(folder / "Cross_Browser_Report.xlsx"))
            self.assertIn("TC-09", values(folder / "Edge_Cases.xlsx"))
            self.assertIn(case.screenshot, values(folder / "Bug_Reports.xlsx"))
            self.assertIn(case.screenshot, html.read_text(encoding="utf8"))
            save_report(rows[1:], now, 2, folder)
            self.assertIn("Not run", values(folder / "Cross_Browser_Report.xlsx"))
            self.assertNotIn(case.screenshot, values(folder / "Bug_Reports.xlsx"))
            self.assertNotIn("TC-09", values(folder / "Edge_Cases.xlsx"))
