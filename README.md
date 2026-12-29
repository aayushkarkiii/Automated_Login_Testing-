# LoginCheck

Compare one sign-in scenario across Chrome and Firefox. Each selected browser runs once in a fresh headless session. LoginCheck saves four Excel workbooks, an HTML report, a PDF summary and available failure screenshots.

[![LoginCheck comparison results](docs/screenshots/results.png)](docs/screenshots/results.png)

## Run a check

Install Python 3.10+ and the browsers you want to use. From the extracted project folder, run

```sh
python -m pip install -r requirements.txt
python app.py
```

1. Choose a practice website and one or more browsers.
2. Choose **Sign-in succeeds** or **Sign-in is rejected**. The form fills in matching test data.
3. Click **Run login test**, then **View comparison report**.

To see the failure workflow, select **Built-in practice form**, keep **Sign-in succeeds** and change the password to `wrong`. The form should reject the login. The dashboard should show **Failed** and offer a screenshot for each available browser.

## Practice websites

| Website | Suitable for | Test data |
|---|---|---|
| Built-in practice form | Repeatable regression tests and edge cases | Editable synthetic inputs on this computer |
| [Practice Test Automation](https://practicetestautomation.com/practice-test-login/) | A successful sign-in or a visible login error | Published example account |
| [The Internet](https://the-internet.herokuapp.com/login) | Form submission, redirect and flash message | Published example account |

The public exercises are free to access. Availability and page layouts can change. Use them occasionally and follow each site's terms. Automated regression runs stay local.

## Run the automated suite

```sh
python run_tests.py --browsers chrome firefox --open
```

List only browsers you have installed. The default is Chrome. Omit `--open` to save without opening the report. Selenium Manager may need internet access to obtain matching drivers. See the [setup and troubleshooting guide](docs/usage.md).

## Reports

Both the dashboard and the suite refresh the same files in `reports/`. Close open workbooks before running. **Save a copy before making manual edits or running another test.** The HTML report links to the other five files.

| Output | Contents |
|---|---|
| [Test_Cases.xlsx](logincheck/templates/Test_Cases.xlsx) | Execution results, the case catalog and a manual run sheet |
| [Bug_Reports.xlsx](logincheck/templates/Bug_Reports.xlsx) | Findings to review, retired defects, reproduction steps and a defect log |
| [Edge_Cases.xlsx](logincheck/templates/Edge_Cases.xlsx) | Automated input checks and the boundary checklist |
| [Cross_Browser_Report.xlsx](logincheck/templates/Cross_Browser_Report.xlsx) | Chrome and Firefox verdicts and timings side by side |
| Automation_Report.html | Detailed results with links to evidence |
| Test_Summary.pdf | One-page summary by browser |
| screenshots/ | Masked PNG captures when available |

The links above open the source templates. Run the suite to populate them. Only the suite runs the edge case groups. A single dashboard run leaves those checks unexecuted. Investigate findings before recording a confirmed defect.

See the [test plan](docs/test-plan.md) for scope, risks and release criteria.

## Project layout

```text
app.py                  Local dashboard server
run_tests.py            Command-line suite runner
logincheck/
  browsers.py           Browser setup and masked screenshots
  sites.py              Website list, selectors and practice data
  runner.py             Login actions and outcome checks
  reports.py            Report generation and HTML output
  exports.py            Workbook data and PDF summary
  templates/            Excel layouts and QA records
web/                    Dashboard and built-in practice form
tests/                  Automated regression tests
docs/                   QA plan, setup guide and dashboard images
reports/                Generated reports, excluded from Git
  screenshots/          Failure evidence, excluded from Git
```

Keep each report beside its screenshots folder. Review the page content before sharing screenshots.
