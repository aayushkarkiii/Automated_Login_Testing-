"""Curated practice pages. Public examples are fixed on the server."""
SITES = {
    "practice": dict(name="Built-in practice form", url="/practice",
                     username="tester", password="practice123",
                     userField="input[name=username]", passwordField="input[type=password]",
                     button="button[type=submit]", success="#logout", error="[role=alert]"),
    "training": dict(name="Practice Test Automation",
                     url="https://practicetestautomation.com/practice-test-login/",
                     username="student", password="Password123", rejected="incorrectPassword",
                     userField="#username", passwordField="#password", button="#submit",
                     success='a[href$="/practice-test-login/"].wp-block-button__link',
                     error="#error.show"),
    "internet": dict(name="The Internet · Form Authentication",
                     url="https://the-internet.herokuapp.com/login",
                     username="tomsmith", password="SuperSecretPassword!", rejected="incorrect",
                     userField="#username", passwordField="#password", button="button[type=submit]",
                     success='a[href="/logout"]', error="#flash.error"),
}


def configuration(request, practice_url):
    key = request["profile"]
    cfg = SITES[key].copy()
    if key == "practice":
        matches = all(request[field] == cfg[field] for field in ("username", "password"))
        cfg["expected"] = "Accepted" if matches else "Rejected"
        cfg.update(url=practice_url, username=request["username"], password=request["password"])
    else:
        cfg["expected"] = request["expected"]
        if cfg["expected"] == "Rejected":
            cfg["password"] = cfg["rejected"]
    return cfg
