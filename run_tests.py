"""Run LoginCheck's local unittest suite and save an HTML report with links to failure evidence."""
import argparse
import unittest
import webbrowser
from datetime import datetime, timezone
from time import monotonic

from logincheck.browsers import BROWSERS, ROOT, save_png, suite_browser, suite_evidence
from logincheck.reports import Entry, save_report


class ReportResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.entries = []
        self.current = None

    def startTest(self, test):
        super().startTest(test)
        self.started = self.previous = monotonic()
        self.token = suite_evidence.set({})
        self.current = Entry(test.id(), browser=BROWSERS[suite_browser.get()])
        self.entries.append(self.current)

    def stopTest(self, test):
        evidence = suite_evidence.get()
        if evidence.get("version"):
            self.current.browser += " " + evidence["version"]
        if self.current.status in ("Error", "Failed") and evidence.get("png"):
            self.current.screenshot = save_png(evidence.get("png"))
        suite_evidence.reset(self.token)
        self.current.seconds = monotonic() - self.started
        self.current = None
        super().stopTest(test)

    def record(self, test, status, err=None):
        # A class fixture can fail outside startTest/stopTest.
        row = self.current
        if row is None:
            row = Entry(test.id(), browser=BROWSERS[suite_browser.get()])
            self.entries.append(row)
        if row.status != "Error":
            row.status = status
            if err:
                row.problem = err[0].__name__

    def addError(self, test, err):
        super().addError(test, err)
        self.record(test, "Error", err)

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.record(test, "Failed", err)

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        if self.current and hasattr(test, "params"):
            if self.current.status == "Passed":
                self.current.status = "Incomplete"
            self.case(test, "Skipped")
        else:
            self.record(test, "Skipped")

    def addExpectedFailure(self, test, err):
        super().addExpectedFailure(test, err)
        self.record(test, "Expected failure")

    def addUnexpectedSuccess(self, test):
        super().addUnexpectedSuccess(test)
        self.record(test, "Failed")
        self.current.problem = "Unexpected success"

    def case(self, subtest, status):
        now = monotonic()
        # Only include descriptive case labels. Raw parameters may contain test inputs.
        label = getattr(subtest, "params", {}).get("case")
        label = label or f"Check {len(self.current.cases) + 1}"
        case = Entry(str(label), status, now - self.previous)
        data = suite_evidence.get().pop("png", None)
        if status in ("Failed", "Error"):
            case.screenshot = save_png(data)
        self.current.cases.append(case)
        self.previous = now

    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        status = "Passed"
        if err:
            status = "Failed" if issubclass(err[0], test.failureException) else "Error"
            self.record(test, status, err)
        self.case(subtest, status)


class BrowserSuite(unittest.TestSuite):
    def __init__(self, name):
        super().__init__([unittest.TestLoader().discover(str(ROOT / "tests"), top_level_dir=str(ROOT))])
        self.name = name

    def run(self, result, debug=False):
        token = suite_browser.set(self.name)
        try:
            print(f"\nTesting with {BROWSERS[self.name]}", flush=True)
            return super().run(result, debug)
        finally:
            suite_browser.reset(token)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--open", action="store_true", help="Open the report in your browser")
    parser.add_argument("--browsers", nargs="+", choices=list(BROWSERS), default=["chrome"])
    args = parser.parse_args()
    started = datetime.now(timezone.utc)
    start = monotonic()
    suite = unittest.TestSuite(BrowserSuite(name) for name in dict.fromkeys(args.browsers))
    result = unittest.TextTestRunner(verbosity=2, resultclass=ReportResult).run(suite)
    path = save_report(result.entries, started, monotonic() - start, suite=True)
    print(f"HTML report: {path}")
    if args.open:
        webbrowser.open(path.as_uri())
    return 0 if result.wasSuccessful() and result.testsRun else 1


if __name__ == "__main__":
    raise SystemExit(main())
