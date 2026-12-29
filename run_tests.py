"""Run LoginCheck's local unittest suite and save a self-contained HTML report."""
import argparse
import unittest
import webbrowser
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from time import monotonic

ROOT = Path(__file__).resolve().parent


@dataclass
class Entry:
    name: str
    status: str = "Passed"
    seconds: float = 0
    cases: list = field(default_factory=list)
    problem: str = ""


class ReportResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.entries = []
        self.current = None

    def startTest(self, test):
        super().startTest(test)
        self.started = self.previous = monotonic()
        self.current = Entry(test.id())
        self.entries.append(self.current)

    def stopTest(self, test):
        self.current.seconds = monotonic() - self.started
        self.current = None
        super().stopTest(test)

    def record(self, test, status, err=None):
        # A class fixture can fail outside startTest/stopTest.
        row = self.current
        if row is None:
            row = Entry(test.id())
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
        self.current.cases.append(Entry(str(label), status, now - self.previous))
        self.previous = now

    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        status = "Passed"
        if err:
            status = "Failed" if issubclass(err[0], test.failureException) else "Error"
            self.record(test, status, err)
        self.case(subtest, status)


def row_html(entry):
    name = entry.name if "(" in entry.name else entry.name.rsplit(".", 1)[-1]
    title = escape(name.removeprefix("test_").replace("_", " ").capitalize())
    if entry.cases:
        cases = "".join(f"<li>{escape(c.name)} · <b class='{c.status}'>{c.status}</b> · "
                        f"{c.seconds:.3f} s</li>" for c in entry.cases)
        title = (f"<details open><summary>{title} ({len(entry.cases)})</summary>"
                 f"<ul>{cases}</ul></details>")
    if entry.problem:
        title += f"<small>{escape(entry.problem)} · See terminal for details</small>"
    return (f"<tr><td>{title}</td><td><b class='{entry.status}'>{entry.status}</b></td>"
            f"<td>{entry.seconds:.3f} s</td></tr>")


def save_report(result, started, elapsed, folder=ROOT / "reports"):
    folder.mkdir(exist_ok=True, parents=True)
    path = folder / started.strftime("suite-%Y%m%d-%H%M%S-%f.html")
    counts = Counter(r.status for r in result.entries)
    status = "Passed" if result.wasSuccessful() else "Failed"
    if not result.entries:
        status = "No tests"
    elif status == "Passed" and not counts["Passed"]:
        status = "No passes"
    summary = "".join(f"<span>{key} · {counts[key]}</span>"
                      for key in ("Passed", "Failed", "Error", "Skipped", "Expected failure")
                      if key != "Expected failure" or counts[key])
    rows = "".join(row_html(r) for r in result.entries)
    path.write_text(f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>LoginCheck · Suite report · {status}</title>
<style>
body{{background:#f3f6fc;color:#182139;margin:0;font:16px/1.5 system-ui}}
main{{max-width:900px;margin:4vh auto;padding:0 4%}}
header{{background:#192954;color:white;padding:24px;border-radius:18px}}
h1{{margin:8px 0;font-size:28px}}header div{{display:flex;flex-wrap:wrap;gap:12px;margin-top:16px}}
span{{background:#304475;padding:5px 12px;border-radius:8px}}
table{{background:white;width:100%;border-collapse:collapse;margin:20px 0}}
td,th{{padding:14px;text-align:left;vertical-align:top;border-bottom:1px solid #dbe2ef}}
th{{color:#536183}}td:last-child,th:last-child{{text-align:right;white-space:nowrap}}
summary{{cursor:pointer}}ul{{font-size:14px;padding-left:22px;color:#54617c}}
small{{display:block;color:#8d2441}}.Passed{{color:#087451}}.Failed,.Error{{color:#b31c40}}
@media(max-width:560px){{body,ul{{font-size:13px}}td,th{{padding:6px}}td{{overflow-wrap:anywhere}}}}
</style>
<main><header>LoginCheck &nbsp; / &nbsp; Automated tests
<h1>{status} · {result.testsRun} tests run</h1>
{started:%Y-%m-%d %H:%M:%S UTC} &nbsp; · &nbsp; {elapsed:.2f} seconds
<div>{summary}</div></header>
<table><thead><tr><th>Test</th><th>Result</th><th>Time</th></tr></thead><tbody>{rows}</tbody></table>
<p>Nested checks are included in their parent test. Their times include setup or work since
the previous check. Manual bug reproductions are outside this suite.</p></main></html>""",
                    encoding="utf-8")
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--open", action="store_true", help="Open the report in your browser")
    args = parser.parse_args()
    started = datetime.now(timezone.utc)
    start = monotonic()
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"), top_level_dir=str(ROOT))
    result = unittest.TextTestRunner(verbosity=2, resultclass=ReportResult).run(suite)
    path = save_report(result, started, monotonic() - start)
    print(f"HTML report: {path}")
    if args.open:
        webbrowser.open(path.as_uri())
    return 0 if result.wasSuccessful() and result.testsRun else 1


if __name__ == "__main__":
    raise SystemExit(main())
