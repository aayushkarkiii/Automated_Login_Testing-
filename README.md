# LoginCheck

Compare one sign-in scenario across Chrome and Firefox. Each selected browser runs once in a fresh headless session. LoginCheck saves an HTML report and available failure screenshots.

[![LoginCheck comparison results](docs/screenshots/results.png)](docs/screenshots/results.png)

## Run a check

Install Python 3.10+ and the browsers you want to use. From the project folder, [create and activate a virtual environment](docs/usage.md#setup), then run

```sh
python -m pip install -r requirements.txt
python app.py
```

1. Choose a practice website and one or more browsers.
2. On the built-in form, enter test credentials. On a public site, choose **Valid account** or **Incorrect password**.
3. Click **Run login test**, then **View comparison report**.

Try the built-in form with `tester` and `practice123`, then change the password to `wrong` and run again. Both tests should **pass**. The first should show **Accepted** and the second **Rejected** under both expected and observed outcomes.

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

Both the dashboard and the suite refresh `reports/Automation_Report.html`. **Save a copy before running another test if you want to keep a previous run.**

| Output | Contents |
|---|---|
| `reports/Automation_Report.html` | Detailed results with links to evidence |
| `reports/screenshots/` | Created when LoginCheck saves a masked screenshot |

See the [test plan](docs/test-plan.md) for scope, risks and release criteria.

## Project layout

```text
app.py                  Local dashboard server
run_tests.py            Command-line suite runner
logincheck/
  browsers.py           Browser setup and masked screenshots
  sites.py              Website list, selectors and practice data
  runner.py             Login actions and outcome checks
  reports.py            HTML report generation
web/                    Dashboard and built-in practice form
tests/                  Automated regression tests
docs/                   QA plan, setup guide and dashboard images
reports/                Generated reports, excluded from Git
  screenshots/          Failure evidence, excluded from Git
```

Keep each report beside its screenshots folder. Review the page content before sharing screenshots.
