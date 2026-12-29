"""Single HTML template for interactive runs and regression suites."""
from collections import Counter
from dataclasses import dataclass, field
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory

from .browsers import REPORTS
from .exports import BOOKS, FILES, tables, workbook
from .exports import summary as pdf_summary
from .runner import STEPS


@dataclass
class Entry:
    name: str
    status: str = "Passed"
    seconds: float = 0
    cases: list = field(default_factory=list)
    problem: str = ""
    browser: str = ""
    screenshot: str = ""


def overall(entries):
    states = {r.status for r in entries}
    if states.intersection({"Failed", "Error"}):
        return "Failed"
    if "Inconclusive" in states or not states:
        return "Inconclusive"
    if "Skipped" in states or "Expected failure" in states:
        return "Incomplete"
    return "Passed"


def login_entry(result):
    label = f"{result.browser} {result.version}".strip()
    entry = Entry(f"{result.site} · Expected {result.expected.lower()} login",
                  result.status, result.seconds, browser=label, screenshot=result.screenshot)
    entry.problem = f"{STEPS[result.step]} · {result.message}"
    if result.status != "Passed" and not result.screenshot:
        entry.problem += " Screenshot unavailable."
    return entry


def row_html(entry):
    name = entry.name
    if ".test_" in name:
        name = name.rsplit(".", 1)[-1]
        name = name.removeprefix("test_").replace("_", " ").capitalize()
    title = escape(name)
    if entry.browser:
        title = f"<strong>{escape(entry.browser)}</strong><br>{title}"
    if entry.cases:
        cases = "".join(f"<li>{escape(c.name)} · <b class='{c.status}'>{c.status}</b> · "
                        f"{c.seconds:.3f} s</li>" for c in entry.cases)
        title = (f"<details open><summary>{title} ({len(entry.cases)})</summary>"
                 f"<ul>{cases}</ul></details>")
    if entry.problem:
        title += f"<small>{escape(entry.problem)}</small>"
    images = [r for r in [entry, *entry.cases] if r.screenshot]
    for i, item in enumerate(images, 1):
        title += f'<br><a href="{escape(item.screenshot)}">Failure screenshot {i}</a>'
    return (f"<tr><td>{title}</td><td><b class='{entry.status}'>{entry.status}</b></td>"
            f"<td>{entry.seconds:.3f} s</td></tr>")


def save_report(entries, started, elapsed, folder=REPORTS, *, suite=False):
    folder.mkdir(exist_ok=True, parents=True)
    (folder / "screenshots").mkdir(exist_ok=True)
    stamp = started.strftime("%Y-%m-%d %H:%M:%S UTC")
    with TemporaryDirectory(dir=folder) as tmp:
        stage = Path(tmp)
        for filename, rows in zip(BOOKS, tables(entries), strict=True):
            workbook(stage / filename, rows, stamp)
        pdf_summary(stage / FILES[-1], entries, overall(entries), stamp, elapsed, suite)
        write_html(stage / FILES[0], entries, started, elapsed, suite)
        for name in FILES:
            (stage / name).replace(folder / name)
    return folder / FILES[0]


def write_html(path, entries, started, elapsed, suite):
    links = " &nbsp; ".join(f'<a href="{n}">{n}</a>' for n in FILES[1:])
    counts = Counter(r.status for r in entries)
    status = overall(entries)
    summary = "".join(f"<span>{escape(key)} · {count}</span>" for key, count in counts.items())
    rows = "".join(row_html(r) for r in entries)
    heading = "Automated tests" if suite else "Browser comparison"
    note = ("Nested checks are included in their parent test. Times include setup or work "
            "since the previous check. See the terminal for failure details." if suite else
            "A missing outcome is inconclusive. Only a visible opposite outcome fails a check.")
    path.write_text(f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>LoginCheck · {heading} · {status}</title>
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
small{{display:block;color:#526582}}a{{color:#344ecf}}.Inconclusive{{color:#875410}}.Passed{{color:#087451}}.Failed,.Error{{color:#b31c40}}
@media(max-width:560px){{body,ul{{font-size:13px}}td,th{{padding:6px}}td{{overflow-wrap:anywhere}}}}
</style>
<main><header>LoginCheck &nbsp; / &nbsp; {heading}
<h1>{status} · {len(entries)} results</h1>
{started:%Y-%m-%d %H:%M:%S UTC} &nbsp; · &nbsp; {elapsed:.2f} seconds
<div>{summary}</div></header>
<p>{links}</p>
<table><thead><tr><th>Test</th><th>Result</th><th>Time</th></tr></thead><tbody>{rows}</tbody></table>
<p>{note} Keep the screenshots folder beside this file.</p></main></html>""",
                    encoding="utf-8")
