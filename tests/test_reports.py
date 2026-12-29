import io
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from logincheck.reports import REPORT_NAME, Entry, overall, save_report
from run_tests import ReportResult


class ReportTests(unittest.TestCase):
    def test_html_report_and_replacement(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            now = datetime.now(timezone.utc)
            case = Entry("TC-09 Leading space", "Failed", 0.5, screenshot="screenshots/one.png")
            rows = [Entry("Credentials", "Failed", 1, cases=[case], browser="Chrome 156"),
                    Entry("Credentials", "Passed", 2, browser="Firefox 153")]
            html = save_report(rows, now, 3, folder, suite=True)
            self.assertEqual({p.name for p in folder.iterdir()}, {REPORT_NAME})
            text = html.read_text(encoding="utf8")
            self.assertIn("Failed", text)
            self.assertIn("TC-09 Leading space", text)
            self.assertRegex(text, r'TC-09 Leading space[^\n]*?<a href="screenshots/one.png">Screenshot</a></li>')
            save_report(rows[1:], now, 2, folder)
            updated = html.read_text(encoding="utf8")
            self.assertIn("Passed · 1 result</h1>", updated)
            self.assertNotIn(case.screenshot, updated)

    def test_skipped_check_marks_parent_incomplete_unless_another_check_fails(self):
        class Example(unittest.TestCase):
            def runTest(self):
                with self.subTest(case="Unavailable"):
                    self.skipTest("Missing browser")
                with self.subTest(case="Available"):
                    self.assertTrue(passes)

        for passes, expected in [(True, "Incomplete"), (False, "Failed")]:
            with self.subTest(passes=passes):
                runner = unittest.TextTestRunner(stream=io.StringIO(), resultclass=ReportResult)
                result = runner.run(Example())
                self.assertEqual(result.entries[0].status, expected)
                self.assertEqual(overall(result.entries), expected)
