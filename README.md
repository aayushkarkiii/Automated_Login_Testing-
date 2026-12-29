# LoginCheck

Compare one sign-in scenario across Chrome, Firefox and Microsoft Edge. Each selected browser runs once in a fresh headless session. LoginCheck saves one HTML report and links screenshots when it can capture a failure.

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
python run_tests.py --browsers chrome firefox edge --open
```

List only browsers you have installed. The default is Chrome. Omit `--open` to save without opening the report. Selenium Manager may need internet access to obtain matching drivers. See the [setup and troubleshooting guide](docs/usage.md).

## QA documentation

- [Test plan](docs/test-plan.md) covers scope, risks, browser coverage and release criteria.
- [Test cases](docs/test-cases.md) include negative scenarios, edge cases and evidence checks.
- [Execution template](docs/execution-template.md) records a manual comparison and any defect in one place.
- [Bug history](docs/bug-reports.md) preserves the original reports for the retired selector controls.

## Project layout

```text
app.py                  Local dashboard server
run_tests.py            Command-line suite runner
logincheck/
  browsers.py           Browser setup and masked screenshots
  sites.py              Website list, selectors and practice data
  runner.py             Login actions and outcome checks
  reports.py            Shared HTML report template
web/                    Dashboard and built-in practice form
tests/                  Automated regression tests
docs/                   QA plan, cases, template and dashboard images
reports/                Local HTML reports, excluded from Git
  screenshots/          Failure evidence, excluded from Git
```

Keep each report beside its screenshots folder. Review the page content before sharing screenshots.
