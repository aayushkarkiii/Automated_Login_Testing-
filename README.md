# LoginCheck

Test successful and rejected sign-ins with Python, Selenium and Chrome. Each run opens a fresh browser session and saves an HTML report without credentials.

| Local practice | Online demo results |
| --- | --- |
| [![LoginCheck setup with the local practice form ready to run](docs/screenshots/setup.png)](docs/screenshots/setup.png) | [![Two passing checks for a successful sign-in and an expected rejection](docs/screenshots/results.png)](docs/screenshots/results.png) |

## Quick start

Install **Python 3.10+** and **Google Chrome**. If you already have the project, start in the folder containing `app.py` and skip the first two commands.

```sh
git clone https://github.com/aayushkarkiii/Automated_Login_Testing-.git LoginCheck
cd LoginCheck
python -m pip install -r requirements.txt
python app.py
```

Choose **Local practice** → **Run login test** → **View report**. For a live example, select **Online demo** to try [Practice Test Automation](https://practicetestautomation.com/practice-test-login/). Use **Custom site** only with permission and a test account.

## QA portfolio

- [23 test cases](docs/test-cases.md) cover valid and rejected sign-ins, empty fields, whitespace, Unicode, long inputs and conflicting results.
- [Two open bug reports](docs/bug-reports.md) include reproduction steps, observed behavior, workarounds and retest instructions.
- [Automated tests](tests/test_check.py) run against the local practice site. The two open issues were verified separately.

## Generate a test report

With the dependencies installed, run this command from the project folder.

```sh
python run_tests.py --open
```

The runner starts its own local dashboard, runs the automated tests and saves a new HTML file in `reports/`. Omit `--open` to save without opening your browser. Check the terminal for failure details. The manual bug reproductions are separate.

## Project structure

```text
LoginCheck/
├── run_tests.py      Automated suite and HTML report
├── app.py            Local dashboard server
├── check.py          Selenium checks and HTML reports
├── requirements.txt  Python dependencies
├── web/              Dashboard and practice form
├── tests/            Automated tests
├── docs/             QA cases, bug reports, usage guide and screenshots
└── reports/          Generated locally after a run
```

Run `python -m unittest discover -v` from the project root. See the [usage guide](docs/usage.md) for platform-specific setup and custom selectors.
