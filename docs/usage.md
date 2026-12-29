# Running LoginCheck

[Overview](../README.md) · [Test plan](test-plan.md)

## Setup

Install Python 3.10 or later and at least one desktop browser. From the project root, create a virtual environment with `python -m venv .venv`. Activate it with `.venv\Scripts\Activate.ps1` in Windows PowerShell or `source .venv/bin/activate` on macOS or Linux. Use `python3` if required.

```sh
python -m pip install -r requirements.txt
python app.py
```

Open the private address printed in the terminal if the dashboard does not open automatically. The port and private link change after a restart. Keep the terminal open and stop the server with Ctrl+C.

## One form for all sites

![Website selection and browser controls](screenshots/setup.png)

On the built-in form, LoginCheck expects a successful sign-in only when both fields match `tester` and `practice123` exactly. A different letter case or an extra space changes the expectation to **Rejected**. Empty fields block submission. Use synthetic data only.

For a public exercise, choose **Valid account** or **Incorrect password**. The server supplies the example credentials and both fields stay read-only. You can open the site link to inspect the exercise without submitting a login.

LoginCheck runs one browser at a time. **Browser results** shows the expected and observed outcomes for each run. Select **View comparison report** to review browser versions, outcomes, timings and available screenshots. **Unknown** means the browser did not show a reliable outcome. Copy the report and any screenshots before another run replaces `reports/Automation_Report.html`.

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

Each browser repeats the same suite, including configuration checks that do not launch a browser. The suite starts its own local server. It checks public website selections without submitting anything to those websites. In the suite, a test that deliberately triggers a mismatch passes when LoginCheck correctly reports failure. The report counts each parent test once. Expand a test to see its checks and open a screenshot beside the check that failed. A skipped check makes an otherwise passing test **Incomplete**. A failure takes priority over a skip.

The command prints the HTML path and exits with a nonzero status for errors, failures or no tests. Use `python -m unittest discover -v` for terminal output only.

## Troubleshooting and evidence

- **Browser cannot start** — Check the selected browser installation. On restricted networks, install a matching ChromeDriver or geckodriver on PATH. Nonstandard browser locations can be specified with `CHROME_BINARY` or `FIREFOX_BINARY`. With Snap geckodriver, LoginCheck looks for the Firefox executable inside the Snap. Set `FIREFOX_BINARY` to override that choice.
- **No screenshot** — A browser must reach the intended page. Startup errors, an origin change, a closed window or a write failure can leave no image. The original result still stands.
- **Public page changes** — Check the published exercise manually. Update its selectors in `logincheck/sites.py` only after confirming the page changed. Keep automated reruns on the built-in form.
- **Evidence handling** — Reports omit entered credentials. The runner hides input controls before capture, but screenshots may still show messages or other page text. Review and redact evidence before sharing. Keep the reports and their relative `screenshots/` directory together. Delete local evidence when no longer required.
