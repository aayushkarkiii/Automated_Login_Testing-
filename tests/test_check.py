import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest.mock import patch

from app import Dashboard
from check import PRESETS, SetupError, chrome, origin, run, save_report


def example(**fields):
    return dict(dict(profile="custom", url="http://localhost/", username="tester",
                     password="practice123", expected="Accepted", userField="",
                     passwordField="", button="", success="", error="[role=alert]",
                     authorized=True), **fields)


class ConfigurationTests(unittest.TestCase):
    def test_url(self):
        self.assertEqual(origin("https://QA.example.com:443/login?x=4"), "https://qa.example.com")
        self.assertEqual(origin("http://[::1]:8000/test"), "http://[::1]:8000")
        for url in ("http://example.org", "https://user:secret@example.com",
                    "file:///tmp/test", "https://bad port", "https://localhost:invalid"):
            with self.subTest(url=url), self.assertRaises(SetupError):
                origin(url)

    @patch("check.chrome")
    def test_no_browser_for_missing_consent_or_error_selector(self, chrome):
        for request in (example(authorized=False), example(error="", expected="Rejected")):
            self.assertEqual(run(request, "").status, "Inconclusive")
        chrome.assert_not_called()

    @patch("check.chrome")
    def test_invalid_credentials_stop_before_browser_launch(self, chrome):
        for field in ("username", "password"):
            for value in ("", "a\tb", "a\nb", "a\ue007b"):
                with self.subTest(field=field, value=repr(value)):
                    result = run(example(**{field: value}), "")
                    self.assertEqual(result.status, "Inconclusive")
                    self.assertIn("nonempty test credentials", result.message)
        chrome.assert_not_called()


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

    def test_online_demo_prefills_public_examples_without_submitting(self):
        with chrome() as browser:
            browser.get(self.server.url)

            def value(field):
                return browser.find_element("id", field).get_property("value")

            browser.find_element("css selector", 'input[value="demo"]').click()
            self.assertEqual(value("url"), PRESETS["demo"]["url"])
            self.assertEqual(value("username"), "student")
            self.assertEqual(value("password"), "Password123")
            browser.find_element("css selector", 'input[value="Rejected"]').click()
            self.assertEqual(value("password"), "incorrectPassword")
            browser.find_element("css selector", 'input[value="custom"]').click()
            for field in ("url", "username", "password"):
                self.assertEqual(value(field), "")

    def test_custom_sign_in_auto_and_report(self):
        result = run(example(url=self.practice + "?private=omitted"), self.practice)
        self.assertEqual(result.status, "Passed", result)
        with tempfile.TemporaryDirectory() as directory:
            report = save_report(result, Path(directory)).read_text(encoding="utf8")
            self.assertIn("Passed", report)
            for value in ("tester", "practice123", "private=omitted"):
                self.assertNotIn(value, report)

    def test_practice_ignores_custom_fields_and_detects_rejection(self):
        result = run(example(profile="practice", expected="Rejected", userField="#missing",
                             password="wrong"), self.practice)
        self.assertEqual(result.status, "Passed", result)

    def test_empty_dashboard_fields_block_submission(self):
        with chrome() as browser:
            for field in ("username", "password"):
                with self.subTest(field=field):
                    browser.get(self.server.url)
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

    def test_unexpected_rejection(self):
        result = run(example(url=self.practice, password="wrong"), self.practice)
        self.assertEqual(result.status, "Failed", result)

    def test_missing_outcome(self):
        result = run(example(url=self.practice, success="#never"), self.practice, timeout=1)
        self.assertEqual(result.status, "Inconclusive", result)
        self.assertEqual(result.step, 3)

    def test_preexisting_outcome(self):
        result = run(example(url=self.practice, success="body"), self.practice)
        self.assertEqual(result.status, "Inconclusive", result)
        self.assertEqual(result.step, 1)

    def test_refuse_foreign_origin(self):
        request = urllib.request.Request(self.server.url + "run", json.dumps(example()).encode(),
                                         {"Origin": "https://example.com",
                                          "Content-Type": "application/json"})
        with self.assertRaises(urllib.error.HTTPError) as error:
            urllib.request.urlopen(request, timeout=4)
        self.assertEqual(error.exception.code, 403)
