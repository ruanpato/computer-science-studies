"""Loads every page of web-development from the web service and checks what it references.

Every HTML page must load, and every local file it references (stylesheets, images, icons, links to other
pages, and the url(...) of its stylesheets) must load too. Links to other sites are listed and not followed,
since the services network has no internet access. Submitting the contact form must run its PHP script on
the server, not bring it back as source.

    python tests/check_pages.py              # from the folder of the work, in the services network
    python tests/check_pages.py URL          # against another server, e.g. http://127.0.0.1:8080
"""

import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

WORK = Path(__file__).resolve().parent.parent
BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://web").rstrip("/") + "/web-development/"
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

    pages = sorted(p.relative_to(WORK).as_posix() for p in WORK.rglob("*.html"))
    for page in pages:
        page_url = urllib.parse.urljoin(BASE, page)
        result = check(page_url, page)
        if result is None:
            continue
        parser = References()
        parser.feed(result[1].decode("utf-8", errors="replace"))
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
    form_page = urllib.parse.urljoin(BASE, "forms-and-php/Form.html")
    form = Form()
    form.feed(get(form_page)[2].decode("utf-8", errors="replace"))
    if form.action is None:
        failures.append("forms-and-php/Form.html: the form names no action")
    else:
        fields = {name: f"sample {name}" for name in form.fields}
        status, _, body = post(urllib.parse.urljoin(form_page, form.action), fields)
        if status != 200 or b"<?php" in body or b"#   #" not in body:
            failures.append(f"forms-and-php/Form.html: the form answered {status} without the output of the script")
        else:
            print(f"forms-and-php/Form.html: submitted {', '.join(fields)} to {form.action}, which ran on the server")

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
