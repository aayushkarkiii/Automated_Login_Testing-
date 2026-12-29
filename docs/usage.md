# Using LoginCheck

[Quick start](../README.md) · [Test plan](test-plan.md)

## Setup

From the project folder, run `python -m venv .venv`. Use `python3` if needed. Activate the environment in your terminal.

| Terminal | Command |
|---|---|
| macOS or Linux | `source .venv/bin/activate` |
| Windows PowerShell | `.venv\Scripts\Activate.ps1` |

Follow the [quick start](../README.md#quick-start) to install Selenium and start the dashboard. If it doesn't open, use the address printed in the terminal. Press Ctrl+C to stop the server.

## Choose a scenario

- **Built-in practice form** accepts only `tester` with `practice123`. Case and spaces matter. Empty fields block submission. Use test data only.
- **Practice Test Automation** and **The Internet** offer two presets, **Valid account** and **Incorrect password**. Both fields are read-only. Use these sites for occasional practice and respect their usage limits.

![Practice site and browser selection](screenshots/setup.png)

## Read a dashboard result

| Test result | What happened |
|---|---|
| Passed | The observed outcome matched the expectation, including an expected rejection. |
| Failed | The site accepted a login that should fail or rejected one that should succeed. |
| Inconclusive | LoginCheck couldn't verify the outcome. A timeout counts as Unknown. |

A failure takes priority in a browser comparison. Otherwise, one inconclusive check makes the comparison inconclusive.

## Troubleshooting

- **Report looks unchanged.** Reopen the report and check the UTC timestamp. It shows the latest run, even if the dashboard lists earlier checks.
- **No screenshot.** Passed dashboard checks save no image. For failed or inconclusive checks, look in `reports/screenshots/`. Capture requires an open browser on the selected site. Review page text before sharing.
- **Browser won't start.** Selenium Manager may need internet access to download a driver. For offline use, put a matching ChromeDriver or geckodriver on your PATH. Set `CHROME_BINARY` or `FIREFOX_BINARY` for a custom executable.
