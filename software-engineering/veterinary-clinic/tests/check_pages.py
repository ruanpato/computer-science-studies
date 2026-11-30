"""Runs each case of the scheduling system against the web service and compares it with a recorded file.

A case starts from a new database (tests/load.sh), with the SQL files its LOAD steps name, and a new
session, and takes a few steps: a request to a page, with the form fields it posts, or a query of the
database. For each request it writes the status, the page a redirect leads to, and what the page shows: its
title, each piece of its text, the fields of its forms, and the local files it references, with the status
each one gets. tests/expected/<case>.txt holds what each case wrote when it was recorded.

    python3 tests/check_pages.py                      # every case, against http://web
    python3 tests/check_pages.py login-employee       # some cases
    python3 tests/check_pages.py --base URL           # against another server, e.g. http://127.0.0.1:8080
    python3 tests/check_pages.py --record             # write the expected files from what the pages do now
"""

import difflib
import http.cookiejar
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

WORK = Path(__file__).resolve().parent.parent
EXPECTED = WORK / "tests" / "expected"
FOLDER = "software-engineering/veterinary-clinic/"

EMPLOYEE = {"input-email": "teste", "input-password": "local-only", "btn-log-in": ""}
CLIENT = {"input-email": "cliente", "input-password": "local-only", "btn-log-in": ""}
USERS = (
    "SELECT user_cpf, user_birth_date, user_email, user_name, user_type, user_phone, LEFT(user_password, 4)"
    " FROM user ORDER BY user_cpf"
)


# The valid CPFs of the cases are the first nine digits of pi and of e, followed by their check digits.
def registration(name, cpf, email, password, confirmation):
    return {
        "input-name": name,
        "input-cpf": cpf,
        "input-phone": "12345",
        "input-birth-date": "2001-02-03",
        "input-email": email,
        "input-password": password,
        "input-password-confirmation": confirmation,
        "btn-register": "",
    }


# Each case: (name, what it shows, steps). A step is ("GET", page), ("POST", page, fields), ("SQL", query) or
# ("LOAD", file), a SQL file of the work that tests/load.sh loads into the new database.
CASES = [
    ("home", "The home page links to the login and registration pages.", [("GET", "index.php")]),
    ("login-page", "The login page asks for an e-mail and a password.", [("GET", "login.php")]),
    (
        "login-wrong-password",
        "A known e-mail with another password gets an error on the login page.",
        [("POST", "login.php", {**EMPLOYEE, "input-password": "not-this-one"})],
    ),
    (
        "login-unknown-email",
        "An e-mail that no user has gets an error on the login page.",
        [("POST", "login.php", {**EMPLOYEE, "input-email": "nobody"})],
    ),
    ("login-client", "A client who logs in stays on the login page.", [("POST", "login.php", CLIENT)]),
    (
        "login-employee",
        "An employee who logs in goes to the appointments, which count and list theirs.",
        [("POST", "login.php", EMPLOYEE), ("GET", "appointments.php")],
    ),
    (
        "appointments-without-login",
        "The appointments page opened without logging in.",
        [("GET", "appointments.php")],
    ),
    (
        "report-of-appointment",
        "An employee picks appointment 4 and opens its report.",
        [("POST", "login.php", EMPLOYEE), ("POST", "appointments.php", {"btn-report": "4"}), ("GET", "report.php")],
    ),
    ("report-without-login", "The report page opened without logging in.", [("GET", "report.php")]),
    ("consultation", "The consultation page, with its placeholder texts.", [("GET", "consultation.php")]),
    ("registration-page", "The registration page asks for the data of a new client.", [("GET", "register.php")]),
    (
        "register-new-client",
        "A client registers with a valid CPF and a new e-mail, and is logged in.",
        [("POST", "register.php", registration("Gertrudes Ronrom", "31415926590", "gertrudes", "novelos", "novelos")), ("SQL", USERS), ("GET", "logout.php")],
    ),
    (
        "register-taken-cpf-and-email",
        "A second registration with the CPF and the e-mail of the first is refused.",
        [
            ("POST", "register.php", registration("Gertrudes Ronrom", "31415926590", "gertrudes", "novelos", "novelos")),
            ("POST", "register.php", registration("Severino Latido", "31415926590", "gertrudes", "ossinho", "ossinho")),
            ("SQL", USERS),
        ],
    ),
    (
        "register-invalid-cpf-and-passwords",
        "A registration with a CPF of repeated digits and two different passwords is refused.",
        [("POST", "register.php", registration("Bartolomeu Bigodes", "11111111111", "bigodes", "sardinha", "sardinha2")), ("SQL", USERS)],
    ),
    (
        "register-cpf-with-spaces",
        "A client registers with a valid CPF written in groups, with spaces, which is stored as its digits.",
        [("POST", "register.php", registration("Doutora Pulga", "271 828 182 05", "pulga", "coceira", "coceira")), ("SQL", USERS)],
    ),
    ("logout-without-login", "The logout page opened without logging in.", [("GET", "logout.php")]),
    (
        "logout-employee",
        "An employee who is logged in opens the logout page.",
        [("POST", "login.php", EMPLOYEE), ("GET", "logout.php")],
    ),
    (
        "logout-with-parameter",
        "An employee opens logout.php?logout, and then the appointments page.",
        [("POST", "login.php", EMPLOYEE), ("GET", "logout.php?logout"), ("GET", "appointments.php")],
    ),
    (
        "sample-data",
        "With sample-data.sql, the second veterinarian lists only her appointments and opens a report.",
        [
            ("LOAD", "sample-data.sql"),
            ("POST", "login.php", {**EMPLOYEE, "input-email": "corujinha"}),
            ("GET", "appointments.php"),
            ("POST", "appointments.php", {"btn-report": "13"}),
            ("GET", "report.php"),
        ],
    ),
]


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class Snapshot(HTMLParser):
    """The title, the pieces of text, the form fields and the local references of a page, one per line."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lines = []
        self.references = []
        self.skipping = 0
        self.in_title = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ("style", "script"):
            self.skipping += 1
        self.in_title = tag == "title"
        if tag == "form":
            self.lines.append(f"form: {attrs.get('method', 'get')} {attrs.get('action', '')}")
        if tag in ("input", "textarea", "select", "button") and "name" in attrs:
            shown = [f"{key}={' '.join((attrs.get(key) or '').split())}" for key in ("type", "value", "placeholder") if key in attrs]
            self.lines.append(f"field: {tag} {attrs['name']} {' '.join(shown)}".rstrip())
        for key in ("href", "src"):
            value = attrs.get(key)
            if value and is_local(value):
                self.references.append(value)
                self.lines.append(f"reference: {value}")

    def handle_endtag(self, tag):
        if tag in ("style", "script") and self.skipping:
            self.skipping -= 1
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        text = " ".join(data.split())
        if text and not self.skipping:
            self.lines.append(f"title: {text}" if self.in_title else f"text: {text}")


def is_local(value):
    return not urllib.parse.urlsplit(value).scheme and not value.startswith(("#", "//", "mailto:"))


def load_database(*files):
    subprocess.run(["sh", str(WORK / "tests" / "load.sh"), *files], check=True)


def query(sql):
    result = subprocess.run(
        ["mariadb", "--host=web-db", "--user=study", "--batch", "--skip-column-names", "study", "-e", sql],
        env={"MYSQL_PWD": "study-local-only", "PATH": "/usr/bin:/bin"},
        capture_output=True,
        text=True,
        check=True,
    )
    return [f"row: {line}" for line in result.stdout.splitlines()]


def request(opener, base, method, page, fields=None):
    data = urllib.parse.urlencode(fields).encode() if fields is not None else None
    try:
        response = opener.open(urllib.request.Request(base + page, data=data, method=method))
    except urllib.error.HTTPError as error:
        response = error
    body = response.read().decode("utf-8", "replace")
    location = response.headers.get("Location")
    return response.status, location, body


def reference_status(base, page, reference, seen):
    url = urllib.parse.urljoin(base + page, reference)
    if url not in seen:
        try:
            with urllib.request.urlopen(url) as response:
                seen[url] = response.status
        except urllib.error.HTTPError as error:
            seen[url] = error.code
    return seen[url]


def run_case(base, steps):
    load_database(*[step[1] for step in steps if step[0] == "LOAD"])
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()), NoRedirect)
    seen = {}
    lines = []
    for step in steps:
        if step[0] == "LOAD":
            lines.append(f"== LOAD {step[1]}")
            continue
        if step[0] == "SQL":
            lines.append(f"== SQL {step[1]}")
            lines.extend(query(step[1]))
            continue
        method, page = step[0], step[1]
        fields = step[2] if len(step) > 2 else None
        shown = " ".join(f"{key}={value}" for key, value in (fields or {}).items())
        lines.append(f"== {method} {page} {shown}".rstrip())
        status, location, body = request(opener, base, method, page, fields)
        lines.append(f"status: {status}" + (f" -> {location.removeprefix(base)}" if location else ""))
        snapshot = Snapshot()
        snapshot.feed(body)
        lines.extend(snapshot.lines)
        for reference in dict.fromkeys(snapshot.references):
            lines.append(f"loads: {reference} {reference_status(base, page, reference, seen)}")
    return "\n".join(lines) + "\n"


def main(argv):
    record = "--record" in argv
    base = "http://web"
    if "--base" in argv:
        base = argv[argv.index("--base") + 1].rstrip("/")
    names = [arg for arg in argv if not arg.startswith("--") and arg != base]
    base = f"{base}/{FOLDER}"
    known = [case[0] for case in CASES]
    unknown = [name for name in names if name not in known]
    if unknown:
        print(f"unknown cases: {', '.join(unknown)}; the cases are: {', '.join(known)}", file=sys.stderr)
        return 2
    failed = 0
    for name, what, steps in CASES:
        if names and name not in names:
            continue
        got = f"# {what}\n" + run_case(base, steps)
        expected = EXPECTED / f"{name}.txt"
        if record:
            EXPECTED.mkdir(parents=True, exist_ok=True)
            expected.write_bytes(got.encode())
            print(f"recorded {name}")
        elif expected.exists() and expected.read_text(encoding="utf-8") == got:
            print(f"ok      {name}: {what}")
        else:
            failed += 1
            print(f"FAIL    {name}: {what}")
            want = expected.read_text(encoding="utf-8").splitlines() if expected.exists() else []
            sys.stdout.writelines(line + "\n" for line in difflib.unified_diff(want, got.splitlines(), "expected", "got", lineterm=""))
    if not record:
        print(f"{failed} of {len([c for c in CASES if not names or c[0] in names])} cases differ" if failed else "every case matches")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
