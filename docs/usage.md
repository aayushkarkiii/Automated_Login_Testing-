# LoginCheck usage guide

[Back to the project overview](../README.md)

Run one browser-based sign-in test from a local dashboard. Each run opens a fresh headless Chrome session, submits the form once and compares the visible result to the expected outcome.

## Start the dashboard

Install Python 3.10 or newer and Google Chrome. Clone this repository or extract its ZIP. Open a terminal in the repository root, where `app.py` and `requirements.txt` are located.

**Windows**

```powershell
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app.py
```

**macOS or Linux**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
```

After setup, use just the last command to start the dashboard. Keep the terminal open. If your browser does not open automatically, copy the full local link printed in the terminal. The port and private link change on restart. Stop with Ctrl+C.

Selenium Manager may need internet access on the first test to obtain a matching ChromeDriver. You can also install a matching ChromeDriver on your PATH. Use an up-to-date browser for the dashboard.

## Try these checks

1. Choose **Local practice** and click **Run login test**. The built-in form accepts `tester` with `practice123`. This is a UI simulation with no real account.
2. Select **Sign-in is rejected**. This preset fills a deliberately incorrect password. Run again. A visible error is the expected result, so the test passes.
3. Keep **Sign-in is rejected** selected and change the local password back to `practice123`. The sign-in succeeds, so this test fails.
4. Open **View report**. Reports are also available in the project's `reports/` folder after shutdown.

## Online demo

Select **Online demo** to try [Practice Test Automation](https://practicetestautomation.com/practice-test-login/). This public exercise requires internet access. Use only the example credentials it provides.

| Expected outcome | Username | Prefilled password | Evidence of a passing test |
| --- | --- | --- | --- |
| Sign-in succeeds | `student` | `Password123` | The Log out link appears on the success page. |
| Sign-in is rejected | `student` | `incorrectPassword` | The login page displays an error. |

Choose the expected outcome and click **Run login test**. If the site is unavailable or its layout changes, the result may be inconclusive.

## Test an authorized site

Use a trusted staging site and a dedicated test account. Select **Custom site**, enter the final login URL and test credentials, choose the expected result and confirm you have permission. A rejection test requires an error selector and test inputs that the site should reject. Check your site's lockout policy first.

For a local walkthrough, copy the URL shown under **Local practice**, switch to **Custom site**, and paste the URL. Enter the practice credentials above. You can leave the form controls blank. Use `#logout` for the signed-in element and `[role=alert]` for the error.

| Field | Default behavior | Example CSS override |
| --- | --- | --- |
| Username | One visible text or email input | `#username` |
| Password | One visible password input | `#password` |
| Submit button | One visible submit control | `button[type=submit]` |
| Signed-in element | Common logout IDs, test attributes and links | `[data-testid="account-menu"]` |
| Login error element | No error detection unless supplied | `#login-error` |

For reliable results, provide both outcome selectors. Inspect the element in the browser's developer tools and choose a stable ID or test attribute that becomes visible only after submission. Expand **Form controls** if the auto-detected inputs are ambiguous.

- **Passed** means the expected marker appeared.
- **Failed** means the opposite marker appeared.
- **Inconclusive** means the test could not establish a result. Check the selectors, browser, page and network. A timeout alone never counts as a rejection. A submission may already have occurred.

This checks visible UI behavior. It does not verify server-side session security. Use a single-step, top-level form on HTTPS (HTTP is allowed for loopback). The login page, declared form target and result must share the same origin. Cross-site SSO, popups, iframes, MFA and CAPTCHAs are unsupported. Sites can use JavaScript to send form data elsewhere. Only test sites you trust.

## Local data

The dashboard listens on 127.0.0.1. Keep its link private. The runner processes the credentials in memory and provides them to the selected site. The custom password field clears on submission. Decline any browser prompt to save passwords. HTML reports contain the site origin or practice label, time, duration, expected outcome, steps and result. They omit credentials, URL paths, query strings, screenshots and page contents. The test site may maintain its own logs. Delete reports you no longer need.

## Verify the project

Run the checks from the repository root with the same virtual environment. The suite uses the local practice page and requires Chrome. It does not submit data to external login sites.

On Windows, run `.venv\Scripts\python.exe run_tests.py --open`.

On macOS or Linux, run `.venv/bin/python run_tests.py --open`.

Each run saves `reports/suite-<timestamp>.html`, including when tests fail. Omit `--open` for unattended runs. The terminal prints the saved path and any tracebacks. The HTML file lists outcomes and elapsed times by test. Expand a group to review individual checks. The two manual bug reproductions are separate. For terminal output only, use `python -m unittest discover -v`.
