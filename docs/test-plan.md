# LoginCheck test plan

**Objective** — Verify that the same sign-in scenario yields a reliable verdict in each selected browser, with enough evidence to investigate differences.

**Owner** — The QA engineer executing the run records the build, environment and evidence. A developer reviews reproducible defects. QA repeats the affected case after a fix.

## Scope and risks

| Priority | Risk | Verification |
|---|---|---|
| P0 | A rejected sign-in is reported as accepted or a timeout counts as success | TC-01–04, TC-19–21 |
| P0 | A browser failure hides another result or produces a false pass | CB-01–03 |
| P0 | A public exercise receives a user's own test values | CB-04 and the server-side override check |
| P1 | A case, whitespace, Unicode or long input changes behavior | TC-05–16 |
| P1 | A failure has no usable evidence or the report contains credentials | TC-17, CB-05–06 |
| P2 | The dashboard is difficult to use at a narrow width | CB-07 |

The suite checks the visible result of a single sign-in. Server-side session security, production accounts, MFA, SSO, performance and mobile browser certification are outside this plan.

## Test environment and data

- Record the operating system, commit, Python, Selenium, browser and driver versions. Use a fresh headless session for each login check and the same input values for every browser.
- Target desktop Chrome or Chromium, Firefox and Edge. Use the built-in page for regression. Its only accepted pair is `tester` and `practice123`. Use synthetic data for all other cases.
- For an optional public smoke check, use one of the listed exercises and the supplied example only. Stop on a usage restriction, CAPTCHA or unexpected redirect. Record unavailable services as blocked.
- Before starting, confirm that the dashboard opens, the chosen drivers start and the reports directory is writable. Record any missing environment as blocked.

## Execution

1. **Smoke** — Run TC-01 and TC-02 on the built-in form. Compare each browser's visible outcome with the expected result.
2. **Regression** — Run `python run_tests.py --browsers chrome firefox edge`. Review each row and expand grouped edge cases. Configuration checks repeat per browser. They do not establish browser compatibility on their own.
3. **Failure evidence** — Execute TC-03 and CB-05. Open the report and each PNG. Check the browser, outcome and visibility of the error. Confirm input values are hidden.
4. **Investigation** — Repeat a difference once on the local form in the affected browser and a passing browser. Record exact steps, environment, observed behavior and sanitized files in the [execution template](execution-template.md). Distinguish an application defect from a driver issue or a changed exercise.
5. **Retest** — Repeat the failing case on the fixed build, rerun related cases in the other browsers and link the new report to the original defect.

## Exit criteria

All required browsers must complete the P0 checks without an unexplained discrepancy. Every failure must have evidence or a recorded capture limitation. No unresolved P0 defect may remain. Record failed, blocked or skipped cases separately and explain any accepted lower-priority risk. A missing browser or an inconclusive result leaves coverage incomplete.

Attach the HTML report and its referenced screenshots to the run record after reviewing them. Keep historical results separate from the current run.

## Verification snapshot

The initial local run used Linux, Python 3.12.14 and Selenium 4.55.0. The same 19 test methods ran for each browser, including configuration and report checks. The dashboard scenarios below were also run separately against the built-in page.

| Browser | Suite | Valid sign-in | Expected rejection | Deliberate mismatch |
|---|---|---|---|---|
| Chromium 156.0.8078.79 | 19/19 | Passed | Passed | Failed, PNG verified |
| Firefox 153.8.0 | 19/19 | Passed | Passed | Failed, PNG verified |
| Edge 159.0.4402.72 | 19/19 | Passed | Passed | Failed, PNG verified |

The mismatch used an incorrect password while expecting success. Each browser correctly detected the opposite result. The dashboard also blocked an empty browser selection, and a passing rerun created a fresh report without stale screenshot links. Public exercise selection and example data were checked without signing in to either external site.
