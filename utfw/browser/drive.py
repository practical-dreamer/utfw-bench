"""Use a web page like a person who has never seen it: find fields by their visible labels.

Listens on 127.0.0.1:9333 while grading. One request is one visit to the page.
"""
import base64
import http.server
import json
import re
import time

from playwright.sync_api import Error, sync_playwright

SEEN = """() => [document.body.innerText, ...[...document.querySelectorAll('input, textarea')].map(e => e.type == 'password' ? '' : e.value)].join('\\n')"""
IMAGES = """() => [...document.images].filter(i => i.complete && i.naturalWidth > 1).map(i => [i.naturalWidth, i.naturalHeight])"""


def attempt(action):
    try:
        return action() is not False
    except Error:
        return False


def visible(locator):
    return [locator.nth(i) for i in range(min(locator.count(), 12)) if locator.nth(i).is_visible()]


def fill(page, words, value):
    """Type into, pick from or drag the control whose label contains one of the words."""
    label = re.compile(words, re.I)
    choice = re.compile(rf"^\s*{re.escape(value)}\s*$", re.I)
    for box in visible(page.locator("select")):
        options = box.locator("option").all_inner_texts()
        match = next((o for o in options if choice.match(o)), None)
        if match and attempt(lambda: box.select_option(label=match)):
            return True
    for item in visible(page.get_by_role("radio", name=choice)) + visible(page.locator("label", has_text=choice)):
        if attempt(lambda: item.click(timeout=2000)):
            return True
    fields = visible(page.get_by_label(label)) + visible(page.get_by_placeholder(label))
    numeric = re.fullmatch(r"\d+", value)
    if numeric:
        fields = [f for f in fields if f.get_attribute("type") != "range"] + visible(page.locator("input[type=number]")) + fields
    elif not fields:
        fields = visible(page.locator("input[type=text], input:not([type]), textarea"))[:1]
    for f in fields:
        kind = (f.get_attribute("type") or "").lower()
        if kind == "range":
            script = "(e, v) => { Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(e, v); e.dispatchEvent(new Event('input', {bubbles: true})); e.dispatchEvent(new Event('change', {bubbles: true})) }"
            return attempt(lambda: f.evaluate(script, value))
        if f.get_attribute("role") in ("combobox", "listbox") or f.get_attribute("aria-haspopup"):
            if attempt(lambda: f.click(timeout=2000)):
                page.wait_for_timeout(400)
                for option in visible(page.get_by_role("option", name=choice)) + visible(page.get_by_text(choice)):
                    if attempt(lambda: option.click(timeout=2000)):
                        return True
            continue
        if kind in ("checkbox", "radio", "file"):
            continue
        if attempt(lambda: f.fill(value, timeout=2000)):
            attempt(lambda: f.press("Tab"))
            return True
    return False


def visit(page, job):
    page.set_default_timeout(8000)
    page.goto(job["url"], wait_until="load", timeout=30000)
    page.wait_for_timeout(2500)  # frameworks draw the form after loading
    out = {"filled": {}, "before": page.evaluate(SEEN)[:3000]}
    if job.get("file"):
        chooser = page.locator("input[type=file]").first
        data = base64.b64decode(job["file"]["data"])
        out["filled"]["file"] = attempt(lambda: chooser.set_input_files({"name": job["file"]["name"], "mimeType": "image/png", "buffer": data}))
        page.wait_for_timeout(1500)
    for name, (words, value) in job["fields"].items():
        out["filled"][name] = fill(page, words, value)
        page.wait_for_timeout(300)
    go = re.compile(job["go"], re.I)
    buttons = visible(page.get_by_role("button", name=go)) + visible(page.locator("input[type=submit], button[type=submit]"))
    out["pressed"] = None
    for b in buttons:
        name = b.inner_text() or b.get_attribute("value")  # read it first: the click may lead to another page
        if attempt(lambda: b.click(timeout=3000)):
            out["pressed"] = name
            break
    end, text = time.time() + job.get("seconds", 30), ""
    while time.time() < end:
        page.wait_for_timeout(300)
        text = "\n".join(f.evaluate(SEEN) for f in page.frames if attempt(lambda: f.evaluate("1")))
        if re.search(job["until"], text):
            out["found"] = True
            page.wait_for_timeout(700)
            break
    out.setdefault("found", False)
    out["text"] = text[:6000]
    out["images"] = page.evaluate(IMAGES)
    out["downloads"] = page.locator("a[download], a[href*='.png'], a[href*='download']").count() + len(visible(page.get_by_role("button", name=re.compile("download|save", re.I))))
    out["screenshot"] = base64.b64encode(page.screenshot(type="jpeg", quality=40)).decode()
    return out


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_POST(self):
        job = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        with sync_playwright() as p:
            browser = p.chromium.launch(args=["--no-sandbox"])
            try:
                out = visit(browser.new_page(viewport={"width": 1100, "height": 1400}), job)
            except Error as e:
                out = {"error": str(e)[:500], "found": False, "filled": {}, "text": "", "images": [], "downloads": 0}
            browser.close()
        body = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


http.server.HTTPServer(("127.0.0.1", 9333), Handler).serve_forever()
