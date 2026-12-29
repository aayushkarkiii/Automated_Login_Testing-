"""Populate the first sheet of each Excel template and render a one-page run summary."""
from collections import Counter, defaultdict
from copy import deepcopy
from pathlib import Path
from textwrap import wrap
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

TEMPLATES = Path(__file__).with_name("templates")
XML = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
BOOKS = ("Test_Cases.xlsx", "Bug_Reports.xlsx", "Edge_Cases.xlsx", "Cross_Browser_Report.xlsx")
FILES = ("Automation_Report.html", *BOOKS, "Test_Summary.pdf")


def fill_sheet(xml, rows, stamp):
    """Repeat the styled row 7. Treat all strings as literal text, never formulas."""
    root = ET.fromstring(xml)
    data = root.find(XML + "sheetData")
    note = data.find(f".//{XML}c[@r='B5']/{XML}v")
    note.text = stamp + "    " + note.text
    seed = data.find(f"{XML}row[@r='7']")
    data.remove(seed)
    widths = [int(float(c.get("width")) * .8) for c in root.find(XML + "cols")][1:]
    for index, values in enumerate(rows, 7):
        row = deepcopy(seed)
        row.set("r", str(index))
        row[0].set("r", f"A{index}")
        lines = 1
        for cell, value, width in zip(row[1:], values, widths, strict=True):
            cell.set("r", cell.get("r")[:-1] + str(index))
            if value is None or value == "":
                continue
            if isinstance(value, str):
                cell.set("t", "inlineStr")
                ET.SubElement(ET.SubElement(cell, XML + "is"), XML + "t").text = value
                lines = max(lines, len(wrap(value, width)))
            else:
                ET.SubElement(cell, XML + "v").text = str(value)
        row.set("ht", str(lines * 14))
        data.append(row)
    last = seed[-1].get("r")[0]
    root.insert(list(root).index(data) + 1, ET.Element(XML + "autoFilter",
                ref=f"B6:{last}{6 + len(rows)}"))
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def workbook(path, rows, stamp):
    with ZipFile(TEMPLATES / path.name) as src, ZipFile(path, "w", ZIP_DEFLATED) as dest:
        for name in src.namelist():
            content = src.read(name)
            if name == "xl/worksheets/sheet1.xml":
                content = fill_sheet(content, rows, stamp)
            dest.writestr(name, content)


def label(entry):
    if ".test_" in entry.name:
        return entry.name.split(".test_")[-1].replace("_", " ").capitalize()
    return entry.name.replace(" · ", " / ")


def tables(entries):
    tests, issues, edges, matrix = [], [], [], []
    grouped = defaultdict(dict)
    for i, e in enumerate(entries, 1):
        title = label(e)
        grouped[e.name][e.browser.split(" ")[0]] = e
        tests.append([f"RUN-{i:03}", title, e.browser, e.status, e.seconds,
                      e.problem or (f"{len(e.cases)} nested checks" if e.cases else ""),
                      e.screenshot])
        failures = [c for c in e.cases if c.status in ("Failed", "Error")]
        if e.status in ("Failed", "Error", "Inconclusive"):
            for item in failures or [e]:
                issues.append([f"OBS-{len(issues)+1:03}", title if item is e else item.name,
                               e.browser, item.status, item.problem or e.problem,
                               item.screenshot or e.screenshot, "Needs review"])
        for case in e.cases:
            if case.name.startswith("TC-"):
                code, scenario = case.name.split(" ", 1)
                expected = "Block submission" if code in ("TC-15", "TC-16") else "Reject sign-in"
                edges.append([code, scenario, e.browser, case.status, case.seconds, expected, case.screenshot])
    for pair in grouped.values():
        chrome, firefox = pair.get("Chrome"), pair.get("Firefox")
        row = [label(next(iter(pair.values())))]
        for e in (chrome, firefox):
            row.extend([e.status, e.seconds] if e else ["Not run", None])
        comparison = "Partial"
        if chrome and firefox:
            comparison = "Same status" if chrome.status == firefox.status else "Different"
        matrix.append([*row, comparison])
    return (tests or [["", "No tests ran", "", "", None, "", ""]],
            issues or [["", "No findings to review" if tests else "No tests ran", "", "", "", "", ""]],
            edges or [["", "No edge checks in this run", "", "Not run", None, "See Reference for scenarios.", ""]],
            matrix or [["No tests ran", "Not run", None, "Not run", None, "Partial"]])


def summary(path, entries, status, stamp, elapsed, suite):
    for name in ("Vera", "VeraBd"):
        pdfmetrics.registerFont(TTFont(name, name + ".ttf"))
    pdf = Canvas(str(path), pagesize=A4)
    pdf.setTitle("LoginCheck | Test summary")
    navy, blue, grey = "#182952", "#3757CF", "#50627A"

    def text(x, y, value, size=11, color=navy, bold=False):
        pdf.setFont("VeraBd" if bold else "Vera", size)
        pdf.setFillColor(color)
        pdf.drawString(x, y, str(value))

    pdf.setFillColor(navy)
    pdf.rect(0, 685, 596, 157, fill=1, stroke=0)
    text(42, 797, "LOGINCHECK     /     QA REPORT", 11, "#B7CEFF", True)
    text(42, 746, "Test summary", 32, "white", True)
    text(42, 712, f"{stamp}     /     {elapsed:.2f} seconds", 11, "white")
    text(42, 640, "Regression suite" if suite else "Dashboard sign-in", 18, navy, True)
    text(432, 640, status, 15, "#007453" if status == "Passed" else "#AA3538", True)
    counts = Counter(e.status for e in entries)
    bad = counts["Failed"] + counts["Error"]
    other = len(entries) - counts["Passed"] - bad
    for x, name, n in zip([42, 175, 300, 445], ["Results", "Passed", "Failed or error", "Other"],
                          [len(entries), counts["Passed"], bad, other], strict=True):
        text(x, 588, name, 11, grey)
        text(x, 554, n, 23, blue, True)
    text(42, 495, "Browser results", 16, navy, True)
    for x, heading in zip([42, 264, 343, 420, 500], ["Browser", "Total", "Passed", "Failed*", "Other"], strict=True):
        text(x, 465, heading, 10, grey, True)
    for j, browser in enumerate(("Chrome", "Firefox")):
        items = [e for e in entries if e.browser.split(" ")[0] == browser]
        y = 430 - j * 37
        passed = sum(e.status == "Passed" for e in items)
        failed = sum(e.status in ("Failed", "Error") for e in items)
        text(42, y, max((e.browser for e in items), key=len, default=browser))
        if items:
            for x, n in zip([264, 343, 420, 500], [len(items), passed, failed, len(items)-passed-failed], strict=True):
                text(x, y, n)
        else:
            text(264, y, "Not run", 11, grey)
    text(42, 358, "* Includes errors. Other includes inconclusive, skipped and expected failures.", 10, grey)
    text(42, 305, "What to review", 16, navy, True)
    findings = [e for e in entries if e.status != "Passed"]
    notes = [f"{e.browser} / {e.status} / {label(e)}" for e in findings[:3]]
    if not notes:
        notes = ["All recorded checks passed." if entries else "No tests ran. Check test discovery."]
    if not suite and entries:
        notes.insert(0, label(entries[0]))
    for j, note in enumerate(notes):
        text(42, 274 - 25*j, note[:75], 10)
    text(42, 145, "Review the full results in Automation_Report.html.", 11, blue, True)
    text(42, 122, "Nested checks count once under their parent test." if suite else
         "Confirm the expected sign-in outcome before logging a defect.", 10, grey)
    text(42, 48, "LoginCheck     /     Test summary", 9, grey)
    text(533, 48, "1 / 1", 9, grey)
    pdf.save()
