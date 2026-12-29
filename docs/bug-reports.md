# LoginCheck bug history

[All test cases](test-cases.md) · [Setup guide](usage.md)

These reports preserve earlier findings. The current dashboard uses a fixed site list and has no custom selector inputs. The steps below apply only to the earlier build.

Both issues were reproduced twice on revision `d7afc52` using Linux, Python 3.12.14, Selenium 4.55.0, Chromium 156.0.8078.79 and ChromeDriver 156.0.8078.80. Only the local dashboard and practice form were used. Start with `python app.py` and open a fresh dashboard for each attempt.

## BUG-01

**A required error selector containing only spaces starts a browser run**

Retired with the selector interface · Low severity · [TC-22](test-cases.md#runner-checks)

1. Copy the **Local practice** login URL and switch to **Custom site**.
2. Paste that URL and select **Sign-in is rejected**.
3. Enter `tester` and `wrong`. Type three spaces in **Login error element**.
4. Confirm permission for the local simulation and click **Run login test**.

**Expected** — The form should treat a whitespace-only selector as missing, focus the field and keep the run count at zero.

**Observed** — Chrome opens the practice page. The dashboard records one **Inconclusive** run with “A CSS selector is invalid. Check the form and result selectors.” The runner stops at **Find form controls** before submitting credentials.

**Impact** — A field that looks empty passes required-field validation. The tester has to identify the offending selector from a generic message.

**Workaround** — Use `[role=alert]` for the practice form.

**Retest** — Check an empty field, three spaces and then the valid selector. Only the valid selector should start a run. With the wrong password it should produce **Passed**.

## BUG-02

**A hidden custom selector can block a Local practice run**

Retired with the selector interface · Medium severity · [TC-23](test-cases.md#runner-checks)

1. Select **Custom site**. Leave the URL and credentials empty.
2. In **Signed-in element**, paste a hash sign followed by 16,384 copies of the letter `a`. Generate the value locally with `python -c "print('#' + 'a' * 16384)"`.
3. Switch to **Local practice**. Keep the default credentials and **Sign-in succeeds**.
4. Click **Run login test**.

**Expected** — Local practice should ignore hidden custom settings. The run should pass and add one entry with a report.

**Observed** — The dashboard displays **Inconclusive** and “Check the form or restart the local app.” Recent runs stays at zero. No report appears.

**Impact** — A valid practice run is blocked by an invisible field. The unusually long input makes this uncommon.

**Cause** — [The dashboard](https://github.com/aayushkarkiii/Automated_Login_Testing-/blob/d7afc52/web/ui.js) serializes the hidden selector along with the practice fields. [The server](https://github.com/aayushkarkiii/Automated_Login_Testing-/blob/d7afc52/app.py) rejects requests larger than 16,384 bytes before it selects the practice configuration.

**Workaround** — Reload the dashboard or clear the selector under Custom site before returning to Local practice.

**Retest** — Repeat the switch with the long selector. Verify that Local practice passes and the request excludes the long value. Keep the server's request size limit in place.
