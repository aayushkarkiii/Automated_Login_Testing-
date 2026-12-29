# LoginCheck test plan

[Quick start](../README.md) · [Usage](usage.md)

Verify visible login outcomes in desktop Chrome and Firefox. The suite uses the built-in form and checks public site settings without submitting to those sites.

## Regression checks

Run `python run_tests.py --browsers chrome firefox`. Expand grouped checks in the HTML report. Each group counts once per browser.

| Priority | Scenario | Expected behavior |
|---|---|---|
| P0 | Valid and invalid credentials | Matching outcomes pass. Opposite outcomes fail. |
| P0 | Missing, conflicting or preexisting outcome | LoginCheck returns Inconclusive. |
| P0 | One browser unavailable | Both results appear. A passing browser cannot hide the unavailable one. |
| P0 | Public site overrides | Fields stay read-only and the server uses the published examples. |
| P1 | Case, spaces, Unicode, long or empty inputs | The form rejects nonmatching inputs and blocks empty fields. |
| P1 | Unexpected rejection | The report links the failure screenshot and omits entered credentials. |

The suite deliberately triggers a mismatch in `test_unexpected_rejection_saves_png`. That test passes when LoginCheck detects the failure and links the temporary PNG.

## Manual checks

1. Repeat the [quick start](../README.md#quick-start) in both browsers. Verify Accepted on the first run and Rejected on the second.
2. Narrow the dashboard to phone width. Check that controls and results fit without horizontal scrolling.
3. Inspect any failure screenshots for exposed input values before sharing.

## Release criteria

Require all P0 checks to pass in both browsers. Record skipped, blocked or inconclusive checks as incomplete coverage. For each failure, capture reproduction steps, browser versions and available evidence. Retest fixes in both browsers.
