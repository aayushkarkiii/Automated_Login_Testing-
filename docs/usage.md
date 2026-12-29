# Running LoginCheck

[Overview](../README.md) · [Test plan](test-plan.md) · [Case catalog](../logincheck/templates/Test_Cases.xlsx)

## Setup

Install Python 3.10 or later and at least one desktop browser. From the project root, create a virtual environment with `python -m venv .venv`. Activate it with `.venv\Scripts\Activate.ps1` in Windows PowerShell or `source .venv/bin/activate` on macOS or Linux. Use `python3` if required.

```sh
python -m pip install -r requirements.txt
python app.py
```

Open the private address printed in the terminal if the dashboard does not open automatically. The port and private link change after a restart. Keep the terminal open and stop the server with Ctrl+C.

## One form for all sites

![Website selection and browser controls](screenshots/setup.png)

The site link opens the exercise for manual inspection. Selecting a site alone does not submit a login. Choose the expected outcome before editing local input values. Changing the outcome resets the password. For public exercises, both input fields are read-only and the server supplies the example data. Never enter personal credentials.

Each selected browser runs sequentially. The status panel shows the active browser and step. **Browser results** lists each completed check. Open **View comparison report** to compare browser versions, observed outcomes, elapsed time and screenshots. The latest report is available from the status panel. Use the links in the HTML report to download the Excel workbooks and PDF. The latest run replaces the six files under `reports/`. Copy the folder before editing or running again.

| Result | Interpretation |
|---|---|
| Passed | A visible success or rejection marker matched the expected outcome. |
| Failed | The opposite marker appeared. Review the screenshot and verify the test expectation. |
| Inconclusive | No reliable verdict. Check the browser, driver, page or selectors. A timeout alone cannot establish rejection. |

A failed check takes precedence in a combined verdict. Otherwise any inconclusive result makes the comparison inconclusive. Inspect every row before reporting a browser discrepancy.

## Automated runs

```sh
python run_tests.py --browsers chrome firefox --open
python run_tests.py --browsers firefox
```

Each browser repeats the same suite, including configuration checks that do not launch a browser. The suite starts its own local server. It checks public website selections without submitting anything to those websites. In the suite, a test that deliberately triggers a mismatch passes when LoginCheck correctly reports failure. Nested checks are part of their parent test.

The command prints the HTML path and exits with a nonzero status for errors, failures or no tests. Use `python -m unittest discover -v` for terminal output only.

## Troubleshooting and evidence

- **Browser cannot start** — Check the selected browser installation. On restricted networks, install a matching ChromeDriver or geckodriver on PATH. Nonstandard browser locations can be specified with `CHROME_BINARY` or `FIREFOX_BINARY`.
- **No screenshot** — A browser must reach the intended page. Startup errors, an origin change, a closed window or a write failure can leave no image. The original result still stands.
- **Public page changes** — Check the published exercise manually. Update its selectors in `logincheck/sites.py` only after confirming the page changed. Keep automated reruns on the built-in form.
- **Evidence handling** — Reports omit entered credentials. The runner hides input controls before capture, but screenshots may still show messages or other page text. Review and redact evidence before sharing. Keep the reports and their relative `screenshots/` directory together. Delete local evidence when no longer required.
