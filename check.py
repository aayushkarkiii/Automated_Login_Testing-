"""Run one configured UI assertion in a fresh Chrome profile."""
from dataclasses import dataclass
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from time import monotonic
from urllib.parse import urlsplit

from selenium import webdriver
from selenium.common.exceptions import (
    InvalidSelectorException, StaleElementReferenceException, TimeoutException,
    WebDriverException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

ROOT = Path(__file__).resolve().parent
DEMO_URL = "https://practicetestautomation.com/practice-test-login/"
STEPS = ("Open login page", "Find form controls", "Submit form", "Verify outcome")
DEFAULTS = {
    "userField": 'input[type=email],input[type=text],input:not([type])',
    "passwordField": 'input[type=password]',
    "button": 'button[type=submit],input[type=submit],form button:not([type])',
}
SIGNED_IN = ('#logout,#logout-button,[data-test="logout"],[data-testid="logout"],'
             'a[href="/logout"],a[href="/signout"],form[action="/logout"] button')
PRESETS = {
    "practice": dict(**DEFAULTS, success="#logout", error="[role=alert]"),
    "demo": dict(url=DEMO_URL, userField="#username", passwordField="#password",
                 button="#submit", success='a.wp-block-button__link[href$="/practice-test-login/"]',
                 error="#error.show"),
}


class SetupError(Exception):
    """Only fixed, safe messages from this module may appear in reports."""


@dataclass
class Result:
    status: str
    site: str
    expected: str
    message: str
    step: int
    seconds: float
    when: str


def origin(url):
    try:
        parts = urlsplit(url)
        host = parts.hostname
        if (parts.scheme not in ("https", "http") or not host or
                parts.username is not None or "\\" in url or
                any(c.isspace() or ord(c) < 32 for c in url)):
            raise ValueError
        if parts.scheme == "http" and host not in ("localhost", "127.0.0.1", "::1"):
            raise ValueError
        port = parts.port
        if port == (443 if parts.scheme == "https" else 80):
            port = None
        name = f"[{host}]" if ":" in host else host.encode("idna").decode()
        return f"{parts.scheme}://{name}" + (f":{port}" if port else "")
    except (UnicodeError, ValueError):
        raise SetupError("Use a valid HTTPS login URL or HTTP on localhost. Omit embedded credentials.") from None


def chrome():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    options.add_argument("--window-size=1280,900")
    options.add_experimental_option("prefs", {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "profile.password_manager_leak_detection": False,
    })
    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(25)
    return driver


def visible(driver, selector):
    if not selector:
        return []
    return [el for el in driver.find_elements(By.CSS_SELECTOR, selector)
            if el.is_displayed()]


def controls(driver, cfg):
    fields = []
    for key in DEFAULTS:
        matches = visible(driver, cfg.get(key) or DEFAULTS[key])
        if len(matches) > 1:
            raise SetupError("Multiple controls matched. Specify unique CSS selectors under Form controls.")
        if not matches:
            return False
        fields.append(matches[0])
    return fields if all(f.is_enabled() for f in fields[:2]) else False


def check_target(driver, site, fields):
    if origin(driver.current_url) != site:
        raise SetupError("The page changed origin. Use the final same-site login URL.")
    user, password, button = fields
    if len(set(fields)) != 3 or password.get_property("type") != "password":
        raise SetupError("Choose three separate controls including a password input.")
    actions = driver.execute_script("""
        const [user, pass, button] = arguments;
        if (user.form !== pass.form || button.form !== pass.form) return null;
        return [pass.form?.action, button.hasAttribute('formaction') && button.formAction];
    """, user, password, button)
    if actions is None or any(origin(a) != site for a in actions if a):
        raise SetupError("Use a single form with a same-origin action.")


def outcome(driver, cfg):
    success = bool(visible(driver, cfg["success"]))
    error = bool(visible(driver, cfg["error"]))
    if success and error:
        raise SetupError("Both outcomes matched. Choose more specific result selectors.")
    return "Accepted" if success else "Rejected" if error else False


def run(request, practice_url, progress=lambda step: None, timeout=12):
    started = monotonic()
    when = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    expected = request["expected"]
    cfg = {**request, **PRESETS.get(request["profile"], {})}
    if request["profile"] == "practice":
        cfg["url"] = practice_url
    if not cfg["success"]:
        cfg["success"] = SIGNED_IN
    site = "Unconfigured"
    driver = None
    step = 0
    status = "Inconclusive"
    try:
        progress(step)
        if request["profile"] == "custom" and not request.get("authorized"):
            raise SetupError("Confirm permission to test this site.")
        site = origin(cfg["url"])
        if expected == "Rejected" and not cfg["error"]:
            raise SetupError("Provide an error selector for a rejection test.")
        if any(not cfg[key] or any(ord(c) < 32 or 0xe000 <= ord(c) <= 0xf8ff
                                   for c in cfg[key]) for key in ("username", "password")):
            raise SetupError("Use nonempty test credentials without control or keyboard characters.")
        driver = chrome()
        wait = WebDriverWait(driver, timeout, poll_frequency=.2,
                             ignored_exceptions=(StaleElementReferenceException,))
        driver.get(cfg["url"])
        if origin(driver.current_url) != site:
            raise SetupError("The page changed origin. Enter the final login URL.")
        step = 1
        progress(step)
        fields = wait.until(lambda d: controls(d, cfg))
        check_target(driver, site, fields)
        if outcome(driver, cfg):
            raise SetupError("A result is already visible. Choose selectors unique to the post-submit state.")
        step = 2
        progress(step)
        for field, key in zip(fields, ("username", "password")):
            field.clear()
            field.send_keys(cfg[key])
        if outcome(driver, cfg):
            raise SetupError("A result appeared before submission. Check the selectors.")
        wait.until(lambda d: fields[2].is_enabled())
        check_target(driver, site, fields)
        fields[2].click()
        step = 3
        progress(step)

        def after_submit(d):
            if origin(d.current_url) != site:
                raise SetupError("Login left the configured origin. Cross-site flows are unsupported.")
            return outcome(d, cfg)

        observed = wait.until(after_submit)
        status = "Passed" if observed == expected else "Failed"
        message = ("The signed-in element appeared." if observed == "Accepted"
                   else "The login error element appeared.")
    except SetupError as exc:
        message = str(exc)
    except InvalidSelectorException:
        message = "A CSS selector is invalid. Check the form and result selectors."
    except TimeoutException:
        message = ("Page load timed out.", "Could not find three enabled login controls. Check the form selectors.",
                   "Submission timed out. Check the site before retrying.",
                   "No configured outcome appeared. Check result selectors and any extra sign-in steps.")[step]
    except WebDriverException:
        message = ("Chrome could not open the login page. Check the URL, Chrome installation and connection."
                   if step == 0 else "Browser interaction failed. Check the form, overlays and selectors.")
    finally:
        if driver:
            try:
                driver.quit()
            except WebDriverException:
                pass
    if request["profile"] == "practice":
        site = "Local practice"
    return Result(status, site, expected, message, step, round(monotonic() - started, 2), when)


def save_report(result, folder=ROOT / "reports"):
    folder.mkdir(exist_ok=True)
    path = folder / datetime.now().strftime("login-%Y%m%d-%H%M%S-%f.html")
    rows = ""
    for i, name in enumerate(STEPS):
        state = ("Done" if i < result.step else "Skipped" if i > result.step else result.status)
        rows += f"<tr><td>{name}</td><td>{state}</td></tr>"
    path.write_text(f"""<!doctype html><meta charset=utf-8>
<meta name=viewport content="width=device-width"><title>LoginCheck • {result.status}</title>
<style>body{{max-width:640px;margin:8vh auto;padding:24px;font:17px/1.6 system-ui;color:#192944}}
b{{color:#3856db}}table{{width:100%;border-collapse:collapse}}td{{padding:12px 0;border-bottom:1px solid #dae0ee}}
td+td{{text-align:right}}small{{color:#526582}}h1{{margin-bottom:0}}</style>
<b>LoginCheck</b> &nbsp; / &nbsp; {result.when}
<h1>{result.status}</h1><small>{escape(result.site)} · Expected {escape(result.expected.lower())} login · {result.seconds}s</small>
<p>{escape(result.message)}</p><table>{rows}</table>""", encoding="utf-8")
    return path
