# LoginCheck test cases

[Project overview](../README.md) · [Bug reports](bug-reports.md) · [Automated tests](../tests/test_check.py)

These cases cover the local practice form, the dashboard and the runner's interpretation of sign-in results. All test data is synthetic.

## How to repeat the checks

1. Follow the [setup guide](usage.md) and run `python app.py`. Open the dashboard link it prints. Copy the **Local practice** login URL for the custom checks below.
2. Start each case with a fresh dashboard. Select the expected outcome **before** editing the credentials because the dashboard fills in a password when the outcome changes.
3. Enter the listed values and click **Run login test**. Compare the status, message and report with the expected result. Use the literal inputs shown, replacing ␠ with one space. Empty means clear the field completely.
4. For automated verification, run `python -m unittest discover -v` from the project root. The suite uses the local server and requires Chrome.

A case passes when the dashboard behaves as expected. For example, TC-03 checks that LoginCheck reports **Failed** when an expected sign-in is rejected. A timeout alone cannot prove rejection.

## Local practice

| ID | Scenario | Username | Password | Expectation selected | Expected dashboard behavior | Observed |
|---|---|---|---|---|---|---|
| TC-01 | Valid pair | `tester` | `practice123` | Sign-in succeeds | Passed, signed-in element appears | Matched |
| TC-02 | Wrong password | `tester` | `incorrect` | Rejected | Passed, error appears | Matched |
| TC-03 | Unexpected rejection | `tester` | `wrong` | Sign-in succeeds | Failed, error appears | Matched |
| TC-04 | Unexpected acceptance | `tester` | `practice123` | Rejected | Failed, signed-in element appears | Matched |
| TC-05 | Unknown user | `unknown` | `practice123` | Rejected | Passed, error appears | Matched |
| TC-06 | Both incorrect | `unknown` | `wrong` | Rejected | Passed, error appears | Matched |
| TC-07 | Username case | `Tester` | `practice123` | Rejected | Passed, error appears | Matched |
| TC-08 | Password case | `tester` | `Practice123` | Rejected | Passed, error appears | Matched |
| TC-09 | Leading space | `␠tester` | `practice123` | Rejected | Passed, error appears | Matched |
| TC-10 | Trailing space | `tester` | `practice123␠` | Rejected | Passed, error appears | Matched |
| TC-11 | Spaces only | `␠␠␠` | `practice123` | Rejected | Passed, error appears | Matched |
| TC-12 | Spaces only | `tester` | `␠␠␠` | Rejected | Passed, error appears | Matched |
| TC-13 | Accented letters | `téstér` | `practice123` | Rejected | Passed, error appears | Matched |
| TC-14 | Long input | `tester` | 256 copies of `x` | Rejected | Passed, error appears | Matched |
| TC-15 | Empty username | Empty | `practice123` | Sign-in succeeds | Focus returns to username, zero runs | Matched |
| TC-16 | Empty password | `tester` | Empty | Sign-in succeeds | Focus returns to password, zero runs | Matched |

## Custom site using the same local form

Select **Custom site**, use the copied practice URL and choose **Sign-in succeeds**. Enter `tester` and `practice123`. Confirm permission for this local simulation. Leave selectors empty except where specified.

| ID | Action | Expected result | Observed |
|---|---|---|---|
| TC-17 | Append `?private=omitted` to the URL. Run and open the report. | Passed. The report omits both credentials and the query string. | Matched |
| TC-18 | Set **Form controls → Username field** to `[`. | Inconclusive at Find form controls, invalid CSS message | Matched |
| TC-19 | Set **Signed-in element** to `body`. | Inconclusive before submission because the element is already visible | Matched |
| TC-20 | Set **Signed-in element** to `#never`. | Inconclusive at Verify outcome after the wait expires | Matched |
| TC-21 | Set both result selectors to `#logout`. | Inconclusive at Verify outcome because both outcomes match | Matched |
| TC-22 | Select rejection, enter `wrong` as the password and three spaces as the error selector. | Require a usable selector before starting Chrome | Started Chrome, then Inconclusive. [BUG-01](bug-reports.md#bug-01) |
| TC-23 | Enter the long selector from BUG-02. Switch to Local practice and run with defaults. | Passed, one history entry | Inconclusive, zero entries. [BUG-02](bug-reports.md#bug-02) |

## Verification record

The observations above refer to application revision `d7afc52` on Linux with Chromium 156 and Selenium 4.55.0. All 23 cases were exercised through the dashboard. 21 matched their expected behavior and two exposed the issues below. The automated suite passed all 16 test methods, several of which check multiple inputs.

- TC-01 through TC-14 and TC-17 through TC-21 were checked through the Selenium runner against the practice page. TC-01 uses the custom profile with automatic detection in the suite. TC-05 through TC-14 share `test_practice_rejects_nonmatching_inputs`.
- TC-15 and TC-16 use the dashboard directly in `test_empty_dashboard_fields_block_submission`. The runner also has separate unit checks for empty strings, tabs, newlines and WebDriver key codes in either credential.
- TC-22 and TC-23 were reproduced separately in the dashboard. They remain open and are outside the passing automated suite.
