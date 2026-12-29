# LoginCheck test plan

Use the built-in form to compare one sign-in scenario across Chrome and Firefox. Record the browser versions and any differences you can reproduce.

## Scope and risks

| Priority | Check | Expected result |
|---|---|---|
| P0 | Test both valid and invalid sign-ins with matching and opposite expectations. | A match passes. An opposite outcome fails. |
| P0 | Run the missing, conflicting and preexisting outcome tests. | Each returns Inconclusive. |
| P0 | Simulate one unavailable browser in the dashboard tests. | The report shows both browser results and an Inconclusive verdict if the other passes. |
| P0 | Select each public exercise and test request overrides without submitting to the site. | The fields stay read-only and the server uses the published examples. |
| P1 | Run TC-05 through TC-16 in `tests/test_check.py`. | The practice form rejects nonmatching inputs. Empty fields block submission. |
| P1 | Inspect a failed comparison and its screenshots. | The report omits credentials and the screenshots hide input fields. |
| P2 | Manually resize the dashboard to a phone width. | You can reach the controls and read results without scrolling sideways. |

The suite checks the visible result of a single sign-in. Server-side session security, production accounts, MFA, SSO, performance and mobile browser certification are outside this plan.

## Test environment and data

- Record the operating system, commit, Python, Selenium, browser and driver versions. Use a fresh headless session for each login check and the same input values for every browser.
- Target desktop Chrome and Firefox. Use the built-in page for regression. Its only accepted pair is `tester` and `practice123`. Use synthetic data for all other cases.
- For an optional public smoke check, use one of the listed exercises and the supplied example only. Stop on a usage restriction, CAPTCHA or unexpected redirect. Record unavailable services as blocked.
- Before starting, confirm that the dashboard opens, the chosen drivers start and the reports directory is writable. Record any missing environment as blocked.

## Execution

1. **Smoke** — Select both browsers and the built-in form. Run with the supplied credentials, then change the password to `wrong` and run again. Check that the expected and observed outcomes both read Accepted on the first run and Rejected on the second. Both runs should pass.
2. **Regression** — Run `python run_tests.py --browsers chrome firefox`. Review each row and expand grouped edge cases. Configuration checks repeat per browser. They do not establish browser compatibility on their own.
3. **Failure evidence** — The automated case `test_unexpected_rejection_saves_png` sets an explicit expectation of acceptance with a wrong password. It checks that LoginCheck reports a failure and links a temporary PNG. The case passes when those checks succeed. Review any screenshots from actual suite failures for visible input values before sharing.
4. **Investigation** — Repeat a difference once on the local form in the affected browser and a passing browser. Record exact steps, environment, observed behavior and sanitized files. Distinguish an application defect from a driver issue or a changed exercise.
5. **Retest** — Repeat the failing case on the fixed build, rerun related cases in the other browsers and link the new report to the original defect.

## Exit criteria

All required browsers must complete the P0 checks without an unexplained discrepancy. Every failure must have evidence or a recorded capture limitation. No unresolved P0 defect may remain. Record failed, blocked or skipped cases separately and explain any accepted lower-priority risk. A missing browser or an inconclusive result leaves coverage incomplete.

Attach `Automation_Report.html` and referenced screenshots to the run record after reviewing them. Keep historical results separate from the current run.
