# LoginCheck

Compare sign-in results in Chrome and Firefox using Python and Selenium. Each browser runs in a fresh headless session.

## Quick start

Install Python 3.10+ and Chrome or Firefox. From the project folder, [activate a virtual environment](docs/usage.md#setup) and run

```sh
python -m pip install -r requirements.txt
python app.py
```

Choose **Built-in practice form**, select your installed browsers and click **Run login test**. Try the default credentials, then change the password to `wrong` and run again.

**Both tests should pass.** The form should accept the first login and reject the second. LoginCheck compares what happened with what it expected.

![Dashboard showing a correctly rejected login in both browsers](docs/screenshots/results.png)

## Reports

Click **View comparison report** to open `reports/Automation_Report.html`. Each dashboard or suite run replaces this file. Copy the `reports/` folder before the next run to keep a result.

## Run the local test suite

```sh
python run_tests.py --browsers chrome firefox --open
```

List only installed browsers. Omit `--open` to save the report without opening it.

[Usage and troubleshooting](docs/usage.md) · [Test plan](docs/test-plan.md) · [Source](logincheck/) · [Tests](tests/)
