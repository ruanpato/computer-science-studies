"""Loads every page of web-development from the web service and checks what it references.

Every HTML page must load, and every local file it references (stylesheets, images, icons, links to other
pages, and the url(...) of its stylesheets) must load too. Links to other sites are listed and not followed,
since the services network has no internet access. Submitting the contact form must run its PHP script on
the server, not bring it back as source.

It also compares what each page shows with a recorded snapshot in tests/expected/<page>.txt: its title,
each piece of its text and each alt, title, placeholder and value attribute, with the spaces collapsed,
and the local files it references; and what the form script answers with
tests/expected/forms-and-php/program.php.txt.

    python tests/check_pages.py                    # every work of the area, in the services network
    python tests/check_pages.py --work html-basics # the pages of one work
    python tests/check_pages.py URL                # against another server, e.g. http://127.0.0.1:8080
    python tests/check_pages.py --record           # write the snapshots from the pages as they are
"""

import difflib
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

WORK = Path(__file__).resolve().parent.parent
EXPECTED = WORK / "tests" / "expected"
RECORD = "--record" in sys.argv[1:]
SCOPE = sys.argv[sys.argv.index("--work") + 1] if "--work" in sys.argv[1:] else ""
ARGS = [arg for arg in sys.argv[1:] if arg not in ("--record", "--work", SCOPE)]
BASE = (ARGS[0] if ARGS else "http://web").rstrip("/") + "/web-development/"
CSS_URL = re.compile(r"url\(\s*['\"]?([^'\")]+)['\"]?\s*\)")


class References(HTMLParser):
    def __init__(self):
        super().__init__()
        self.found = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if value and name in ("src", "href"):
                self.found.append(value)


class Form(HTMLParser):
    def __init__(self):
        super().__init__()
        self.action = None
        self.fields = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "form":
            self.action = attrs.get("action")
        elif tag in ("input", "textarea") and attrs.get("name"):
            self.fields.append(attrs["name"])


class Snapshot(HTMLParser):
    """The title, the pieces of text and the local references of a page, one per line."""

    def __init__(self):
        super().__init__()
        self.lines = []
        self.skipping = 0
        self.in_title = False

    def handle_starttag(self, tag, attrs):
        if tag in ("style", "script"):
            self.skipping += 1
        self.in_title = tag == "title"
        for name, value in attrs:
            if value and name in ("src", "href") and is_local(value):
                self.lines.append(f"reference: {value}")
            elif value and name in ("alt", "title", "placeholder", "value"):
                self.lines.append(f"{name}: {' '.join(value.split())}")

    def handle_endtag(self, tag):
        if tag in ("style", "script") and self.skipping:
            self.skipping -= 1
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        text = " ".join(data.split())
        if text and not self.skipping:
            self.lines.append(f"{'title' if self.in_title else 'text'}: {text}")


def compare(name, actual, failures):
    """Compares the text with tests/expected/<name>.txt, or writes it there with --record."""
    path = EXPECTED / f"{name}.txt"
    if RECORD:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(actual, encoding="utf-8", newline="\n")
    elif not path.exists():
        failures.append(f"{name}: no snapshot in {path.relative_to(WORK).as_posix()}")
    elif path.read_text(encoding="utf-8") != actual:
        expected = path.read_text(encoding="utf-8").splitlines()
        changed = [line for line in difflib.unified_diff(expected, actual.splitlines(), lineterm="")][2:12]
        failures.append(f"{name}: differs from its snapshot\n        " + "\n        ".join(changed))


def post(url, fields):
    return get(urllib.request.Request(url, data=urllib.parse.urlencode(fields).encode()))


def get(url):
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            return response.status, response.headers.get_content_type(), response.read()
    except urllib.error.HTTPError as error:
        return error.code, "", b""


def is_local(ref):
    parts = urllib.parse.urlsplit(ref)
    return not parts.scheme and not parts.netloc and not ref.startswith("#")


def main():
    failures = []
    external = set()
    checked = set()

    def check(url, origin):
        if url in checked:
            return None
        checked.add(url)
        status, kind, body = get(url)
        if status != 200:
            failures.append(f"{origin}: {urllib.parse.unquote(url[len(BASE):])} answered {status}")
            return None
        return kind, body

    pages = sorted(p.relative_to(WORK).as_posix() for p in (WORK / SCOPE).rglob("*.html"))
    for page in pages:
        page_url = urllib.parse.urljoin(BASE, page)
        result = check(page_url, page)
        if result is None:  # failed, or already loaded as a link of an earlier page
            status, kind, body = get(page_url)
            if status != 200:
                continue
            result = kind, body
        html = result[1].decode("utf-8", errors="replace")
        snapshot = Snapshot()
        snapshot.feed(html)
        compare(page, "\n".join(snapshot.lines) + "\n", failures)
        parser = References()
        parser.feed(html)
        for ref in parser.found:
            if not is_local(ref):
                external.add(ref)
                continue
            target = urllib.parse.urljoin(page_url, ref).split("#")[0]
            loaded = check(target, page)
            if loaded and loaded[0] == "text/css":
                for css_ref in CSS_URL.findall(loaded[1].decode("utf-8", errors="replace")):
                    if is_local(css_ref) and not css_ref.startswith("data:"):
                        check(urllib.parse.urljoin(target, css_ref), target[len(BASE):])

    # Submit the contact form once, as a browser would, and expect the page that program.php prints.
    if SCOPE not in ("", "forms-and-php"):
        report(pages, checked, external, failures)
        return
    form_page = urllib.parse.urljoin(BASE, "forms-and-php/form.html")
    form = Form()
    form.feed(get(form_page)[2].decode("utf-8", errors="replace"))
    if form.action is None:
        failures.append("forms-and-php/form.html: the form names no action")
    else:
        fields = {name: f"sample {name}" for name in form.fields}
        status, _, body = post(urllib.parse.urljoin(form_page, form.action), fields)
        if status != 200 or b"<?php" in body or b"#   #" not in body:
            failures.append(f"forms-and-php/form.html: the form answered {status} without the output of the script")
        else:
            print(f"forms-and-php/form.html: submitted {', '.join(fields)} to {form.action}, which ran on the server")
            compare(f"forms-and-php/{form.action}", body.decode("utf-8", errors="replace"), failures)

    report(pages, checked, external, failures)


def report(pages, checked, external, failures):
    print(f"{len(pages)} pages and {len(checked) - len(pages)} referenced files checked")
    for ref in sorted(external):
        print(f"not followed (another site): {ref}")
    for failure in failures:
        print(f"FAILED {failure}")
    if failures:
        sys.exit(1)
    print("every page and every file it references loaded")


if __name__ == "__main__":
    main()
