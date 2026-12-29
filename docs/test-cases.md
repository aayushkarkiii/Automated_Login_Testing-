# LoginCheck test cases

[Test plan](test-plan.md) · [Execution template](execution-template.md) · [Automated tests](../tests/test_check.py)

## Built-in practice form

Start `python app.py`, select the built-in website and choose the browsers to compare. Select the expected outcome before editing the inputs. Replace ␠ with one space. Empty means clear the field. Click **Run login test**. Compare each row with the expected dashboard behavior. Use a fresh dashboard for the empty-field checks.

| ID | Scenario | Username | Password | Expectation selected | Expected dashboard behavior |
|---|---|---|---|---|---|
| TC-01 | Valid pair | `tester` | `practice123` | Sign-in succeeds | Passed, signed-in element appears |
| TC-02 | Wrong password | `tester` | `incorrect` | Rejected | Passed, error appears |
| TC-03 | Unexpected rejection | `tester` | `wrong` | Sign-in succeeds | Failed, error appears |
| TC-04 | Unexpected acceptance | `tester` | `practice123` | Rejected | Failed, signed-in element appears |
| TC-05 | Unknown user | `unknown` | `practice123` | Rejected | Passed, error appears |
| TC-06 | Both incorrect | `unknown` | `wrong` | Rejected | Passed, error appears |
| TC-07 | Username case | `Tester` | `practice123` | Rejected | Passed, error appears |
| TC-08 | Password case | `tester` | `Practice123` | Rejected | Passed, error appears |
| TC-09 | Leading space | `␠tester` | `practice123` | Rejected | Passed, error appears |
| TC-10 | Trailing space | `tester` | `practice123␠` | Rejected | Passed, error appears |
| TC-11 | Spaces only | `␠␠␠` | `practice123` | Rejected | Passed, error appears |
| TC-12 | Spaces only | `tester` | `␠␠␠` | Rejected | Passed, error appears |
| TC-13 | Accented letters | `téstér` | `practice123` | Rejected | Passed, error appears |
| TC-14 | Long input | `tester` | 256 copies of `x` | Rejected | Passed, error appears |
| TC-15 | Empty username | Empty | `practice123` | Sign-in succeeds | Focus returns to username, zero runs |
| TC-16 | Empty password | `tester` | Empty | Sign-in succeeds | Focus returns to password, zero runs |

## Runner checks

These cases use local fixtures in the automated suite. Run `python run_tests.py --browsers chrome firefox edge` and expand the corresponding test names. Selectors are internal to the runner.

| ID | Fixture | Expected result |
|---|---|---|
| TC-17 | Valid sign-in with a query string | Passed. Neither credentials nor the query appear in the HTML. |
| TC-18 | Invalid username selector | Inconclusive at Find form controls |
| TC-19 | A success marker visible before submission | Inconclusive before entering credentials |
| TC-20 | No matching outcome marker | Inconclusive after timeout |
| TC-21 | Success and error selectors both match | Inconclusive at Verify outcome |

TC-22 and TC-23 reproduced defects in the retired selector interface. See the [historical reports](bug-reports.md). The new dashboard no longer accepts selector inputs.

## Browser comparison and evidence

| ID | Action | Expected result |
|---|---|---|
| CB-01 | Select all installed browsers and run TC-01, then TC-02. | One independent result per selected browser per run. Both runs pass in every available browser. |
| CB-02 | Deselect all browsers and attempt to run. | Browser selection required. No run is recorded. |
| CB-03 | Run the missing-browser simulation in the suite. | The working browser still reports its result. The combined verdict is Inconclusive. |
| CB-04 | Change local data, switch to each public site, change the expected outcome and return to the built-in form without submitting. | Each site uses its own examples. Public inputs are read-only. Local fields become editable again. |
| CB-05 | Run TC-03 in all available browsers. Open each screenshot from the report. | Failed in every browser, one distinct PNG per browser with a visible error and hidden inputs. |
| CB-06 | Run TC-01 again after CB-05. | A new report contains no failure screenshot links. The earlier report still opens from disk. |
| CB-07 | Inspect the dashboard at 390 px and desktop width. | No horizontal scrolling. Browser controls and results remain accessible. |
