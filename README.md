# Automated login testing

## LoginCheck dashboard

[LoginCheck](LoginCheck/README.md) runs one Selenium sign-in test at a time in a clean Chrome session. Try the local practice form, SauceDemo, or an authorized test site. Each run produces an HTML report.

With Python 3.10+ and Chrome installed, run these commands from the repository root in a Python environment.

```sh
cd LoginCheck
python -m pip install -r requirements.txt
python app.py
```

Choose **Local practice** and click **Run login test**. See the [setup guide](LoginCheck/README.md) for virtual environments, custom selectors, and how to run the eight automated checks.

## Original SauceDemo suite

The original Python tests remain in [Tests/login.py](Tests/login.py). They use legacy Selenium APIs and machine-specific Windows paths. After configuring that older environment, run the module from the repository root.

```sh
python -m Tests.login
```

Use a terminal for the original HTML report runner.
