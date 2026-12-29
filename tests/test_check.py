import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from selenium.webdriver.support.ui import Select, WebDriverWait

from app import Dashboard
from logincheck.browsers import session
from logincheck.sites import SITES, configuration
from logincheck.runner import Result, SetupError, origin, run_config, run as run_site
from logincheck.reports import save_report, login_entry


def example(**fields):
    return dict(dict(profile="fixture", url="http://localhost/", username="tester",
                     password="practice123", expected="Accepted", userField="",
                     passwordField="", button="", success="", error="[role=alert]"), **fields)


def run(request, practice_url, timeout=12, **kwargs):
    if request["profile"] == "fixture":
        return run_config(request, timeout=timeout, **kwargs)
    return run_site(request, practice_url, timeout=timeout, **kwargs)


def dashboard(browser, url):
    browser.get(url)
    WebDriverWait(browser, 5).until(lambda d: d.find_element("id", "run").is_enabled())


class ConfigurationTests(unittest.TestCase):
    def test_url(self):
        self.assertEqual(origin("https://QA.example.com:443/login?x=4"), "https://qa.example.com")
        self.assertEqual(origin("http://[::1]:8000/test"), "http://[::1]:8000")
        for url in ("http://example.org", "https://user:secret@example.com",
                    "file:///tmp/test", "https://bad port", "https://localhost:invalid"):
            with self.subTest(url=url), self.assertRaises(SetupError):
                origin(url)

    @patch("logincheck.runner.session")
    def test_no_browser_for_blank_error_selector(self, browser_session):
        for selector in ("", "   "):
            request = example(error=selector, expected="Rejected")
            self.assertEqual(run(request, "").status, "Inconclusive")
        browser_session.assert_not_called()

    @patch("logincheck.runner.session")
    def test_invalid_credentials_stop_before_browser_launch(self, browser_session):
        for field in ("username", "password"):
            for value in ("", "a\tb", "a\nb", "a\ue007b"):
                with self.subTest(field=field, value=repr(value)):
                    result = run(example(**{field: value}), "")
                    self.assertEqual(result.status, "Inconclusive")
                    self.assertIn("nonempty test credentials", result.message)
        browser_session.assert_not_called()


class BrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = Dashboard()
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.practice = cls.server.origin + "/practice"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def test_dashboard_serves_web_assets(self):
        for route, mime, marker in (
            ("", "text/html", b"LoginCheck"),
            ("style.css", "text/css", b".screen"),
            ("ui.js", "text/javascript", b"form.onsubmit"),
        ):
            with self.subTest(route=route):
                with urllib.request.urlopen(self.server.url + route, timeout=4) as response:
                    self.assertEqual(response.headers.get_content_type(), mime)
                    self.assertIn(marker, response.read())

    def test_public_examples_without_submitting(self):
        with session() as browser:
            dashboard(browser, self.server.url)
            picker = Select(browser.find_element("id", "profile"))
            self.assertEqual(len(picker.options), len(SITES))
            for key in ("training", "internet"):
                picker.select_by_value(key)
                for field in ("username", "password"):
                    control = browser.find_element("id", field)
                    self.assertTrue(control.get_property("readOnly"))
                    self.assertEqual(control.get_property("value"), SITES[key][field])
                self.assertEqual(browser.find_element("id", "site").get_attribute("href"),
                                 SITES[key]["url"])
            browser.find_element("css selector", 'input[value="Rejected"]').click()
            self.assertEqual(browser.find_element("id", "password").get_property("value"),
                             SITES["internet"]["rejected"])
            picker.select_by_value("practice")
            self.assertFalse(browser.find_element("id", "password").get_property("readOnly"))

    def test_public_site_ignores_request_overrides(self):
        for key in ("training", "internet"):
            cfg = configuration(example(profile=key, username="changed", password="changed"), "")
            self.assertEqual(cfg, dict(SITES[key], expected="Accepted"))

    def test_login_and_report(self):
        result = run(example(url=self.practice + "?private=omitted"), self.practice)
        self.assertEqual(result.status, "Passed", result)
        with tempfile.TemporaryDirectory() as directory:
            path = save_report([login_entry(result)], datetime.now(timezone.utc),
                               result.seconds, Path(directory))
            report = path.read_text(encoding="utf8")
            self.assertIn("Passed", report)
            for value in ("tester", "practice123", "private=omitted"):
                self.assertNotIn(value, report)

    def test_practice_ignores_custom_fields_and_detects_rejection(self):
        result = run(example(profile="practice", expected="Rejected", userField="#missing",
                             password="wrong"), self.practice)
        self.assertEqual(result.status, "Passed", result)

    def test_empty_dashboard_fields_block_submission(self):
        with session() as browser:
            for field in ("username", "password"):
                with self.subTest(field=field):
                    dashboard(browser, self.server.url)
                    control = browser.find_element("id", field)
                    control.clear()
                    browser.find_element("id", "run").click()
                    self.assertTrue(browser.execute_script(
                        "return arguments[0].validity.valueMissing", control))
                    self.assertEqual(browser.switch_to.active_element, control)
                    self.assertEqual(browser.find_element("id", "state").text, "Ready to test")
                    self.assertEqual(browser.find_element("id", "count").text, "0")

    def test_practice_rejects_nonmatching_inputs(self):
        cases = (
            ("unknown user", "unknown", "practice123"),
            ("both wrong", "unknown", "wrong"),
            ("username case", "Tester", "practice123"),
            ("password case", "tester", "Practice123"),
            ("leading space", " tester", "practice123"),
            ("trailing space", "tester", "practice123 "),
            ("blank username", "   ", "practice123"),
            ("blank password", "tester", "   "),
            ("unicode", "téstér", "practice123"),
            ("long password", "tester", "x" * 256),
        )
        for name, username, password in cases:
            with self.subTest(case=name):
                request = example(profile="practice", username=username,
                                  password=password, expected="Rejected")
                result = run(request, self.practice)
                self.assertEqual(result.status, "Passed", result)
                self.assertIn("login error element appeared", result.message)

    def test_unexpected_acceptance(self):
        result = run(example(profile="practice", expected="Rejected"), self.practice)
        self.assertEqual(result.status, "Failed", result)
        self.assertIn("signed-in element appeared", result.message)

    def test_invalid_css_selector(self):
        result = run(example(url=self.practice, userField="["), self.practice)
        self.assertEqual(result.status, "Inconclusive", result)
        self.assertEqual(result.step, 1)
        self.assertIn("CSS selector is invalid", result.message)

    def test_conflicting_outcome_selectors(self):
        result = run(example(url=self.practice, success="#logout", error="#logout"),
                     self.practice)
        self.assertEqual(result.status, "Inconclusive", result)
        self.assertEqual(result.step, 3)
        self.assertIn("Both outcomes matched", result.message)

    def test_unexpected_rejection_saves_png(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            result = run(example(url=self.practice, password="wrong"), self.practice,
                         evidence_folder=folder)
            self.assertEqual(result.status, "Failed", result)
            self.assertTrue(result.version)
            self.assertTrue((folder / result.screenshot).read_bytes().startswith(b"\x89PNG"))
            path = save_report([login_entry(result)], datetime.now(timezone.utc),
                               result.seconds, folder)
            self.assertIn(result.screenshot, path.read_text(encoding="utf8"))

    def test_missing_outcome(self):
        result = run(example(url=self.practice, success="#never"), self.practice, timeout=1)
        self.assertEqual(result.status, "Inconclusive", result)
        self.assertEqual(result.step, 3)

    def test_preexisting_outcome(self):
        result = run(example(url=self.practice, success="body"), self.practice)
        self.assertEqual(result.status, "Inconclusive", result)
        self.assertEqual(result.step, 1)

    def submit(self, **fields):
        data = dict(profile="practice", expected="Accepted", username="tester",
                    password="practice123", browsers=["chrome", "firefox"])
        data.update(fields)
        request = urllib.request.Request(self.server.url + "run", json.dumps(data).encode(),
                                         {"Origin": self.server.origin,
                                          "Content-Type": "application/json"})
        with urllib.request.urlopen(request, timeout=5) as response:
            return [json.loads(line) for line in response]

    @patch("app.run")
    def test_invalid_matrix_never_opens_browser(self, run_check):
        for fields in (dict(profile="custom"), dict(profile="demo"), dict(browsers=[]),
                       dict(browsers=["chrome", "chrome"]), dict(browsers=["unknown"])):
            with self.subTest(case=str(fields)), self.assertRaises(urllib.error.HTTPError) as error:
                self.submit(**fields)
            self.assertEqual(error.exception.code, 400)
        run_check.assert_not_called()

    @patch("app.run")
    def test_missing_browser_does_not_hide_other_results(self, run_check):
        run_check.side_effect = [
            Result("Inconclusive", "Practice", "Accepted", "Could not start", 0, 0, "", "Chrome"),
            Result("Passed", "Practice", "Accepted", "Signed in", 3, 1, "", "Firefox"),
        ]
        with tempfile.TemporaryDirectory() as folder, patch("app.REPORTS", Path(folder)):
            data = self.submit()
            self.assertEqual([call.kwargs["browser"] for call in run_check.call_args_list],
                             ["chrome", "firefox"])
            self.assertEqual(data[-1]["status"], "Inconclusive")
            with urllib.request.urlopen(self.server.url + data[-1]["report"], timeout=5) as res:
                report = res.read().decode()
            for text in ("Chrome", "Firefox", "Could not start", "Signed in"):
                self.assertIn(text, report)

    def test_refuse_foreign_origin(self):
        request = urllib.request.Request(self.server.url + "run", json.dumps(example()).encode(),
                                         {"Origin": "https://example.com",
                                          "Content-Type": "application/json"})
        with self.assertRaises(urllib.error.HTTPError) as error:
            urllib.request.urlopen(request, timeout=4)
        self.assertEqual(error.exception.code, 403)
