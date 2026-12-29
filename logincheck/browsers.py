"""Headless WebDriver sessions and local failure evidence."""
from contextlib import contextmanager, suppress
from contextvars import ContextVar
from os import environ
from pathlib import Path
from shutil import which
from uuid import uuid4

from selenium import webdriver
from selenium.common.exceptions import WebDriverException

BROWSERS = {"chrome": "Chrome", "firefox": "Firefox"}
ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
suite_browser = ContextVar("suite_browser", default="chrome")
# The unittest runner keeps only the most recent local page in memory until verdict.
suite_evidence = ContextVar("suite_evidence", default=None)


def launch(name):
    if name == "firefox":
        factory = webdriver.Firefox
        options = webdriver.FirefoxOptions()
        options.add_argument("-headless")
        options.set_preference("signon.rememberSignons", False)
        options.set_preference("browser.formfill.enable", False)
    elif name == "chrome":
        factory = webdriver.Chrome
        options = webdriver.ChromeOptions()
        options.add_argument("--headless")
        options.add_experimental_option("prefs", {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
            "profile.password_manager_leak_detection": False,
        })
    else:
        raise ValueError(f"Unknown browser: {name}")
    binary = environ.get(f"{name.upper()}_BINARY")
    # Snap geckodriver needs the executable inside the Snap, not the system launcher.
    if not binary and name == "firefox" and which("geckodriver") == "/snap/bin/geckodriver":
        snap = Path("/snap/firefox/current/usr/lib/firefox/firefox")
        if snap.is_file():
            binary = str(snap)
    if binary:
        options.binary_location = binary
    return factory(options=options)


def snapshot(driver):
    """Mask form values before taking a viewport screenshot. Fail closed."""
    try:
        driver.execute_script("""
            document.querySelectorAll('input,textarea,select,[contenteditable],form small')
              .forEach(el => el.style.setProperty('visibility','hidden','important'));
        """)
        return driver.get_screenshot_as_png()
    except WebDriverException:
        return None


def save_png(data, folder=REPORTS):
    if not data:
        return ""
    name = f"screenshots/{uuid4().hex}.png"
    try:
        (folder / "screenshots").mkdir(parents=True, exist_ok=True)
        (folder / name).write_bytes(data)
        return name
    except OSError:
        return ""


@contextmanager
def session(name=None):
    evidence = suite_evidence.get()
    if evidence is not None:
        evidence.clear()
    driver = launch(name or suite_browser.get())
    try:
        driver.set_page_load_timeout(25)
        driver.set_window_size(1280, 900)
        if evidence is not None:
            evidence["version"] = driver.capabilities.get("browserVersion", "")
        yield driver
    finally:
        with suppress(WebDriverException):
            if evidence is not None and driver.current_url.startswith("http://127.0.0.1:"):
                evidence["png"] = snapshot(driver)
        with suppress(WebDriverException):
            driver.quit()
