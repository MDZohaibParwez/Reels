"""Content Rewards: email-code login + "Submit clip", from the VPS's own headless Chromium.

The browser profile is kept in /state/cr-profile, so after the first login most runs are already signed in.
The sign-in code is read from the owner's Gmail over IMAP (Gmail app password), only mails from Content Rewards'
own sender that arrived after this run asked for a code.
Flow and quirks from LESSONS.md: FB links keep grey checks until submit (2026-12-11), some campaigns show a
"Hold to confirm" dialog (2026-12-13).
"""
import datetime as dt
import email
import imaplib
import os
import re
import time
from email.utils import parsedate_to_datetime

from .util import log, state_path

CODE_RE = re.compile(r"code is\D{0,5}(\d{6})", re.I)
ANY6 = re.compile(r"(?<!\d)(\d{6})(?!\d)")


def code_from_text(text):
    m = CODE_RE.search(text or "")
    if m:
        return m.group(1)
    m = ANY6.search(text or "")
    return m.group(1) if m else None


def _body(msg):
    parts = []
    for p in msg.walk() if msg.is_multipart() else [msg]:
        if p.get_content_type() in ("text/plain", "text/html"):
            try:
                parts.append(p.get_payload(decode=True).decode(p.get_content_charset() or "utf-8", "replace"))
            except Exception:
                pass
    return re.sub(r"<[^>]+>", " ", " ".join(parts))


def read_code(address, app_password, sender, since, timeout_s=120, imap_cls=imaplib.IMAP4_SSL):
    """Newest code mail from `sender` that arrived after `since` (UTC datetime)."""
    end = time.time() + timeout_s
    while time.time() < end:
        im = imap_cls("imap.gmail.com")
        try:
            im.login(address, app_password)
            im.select("INBOX", readonly=True)
            day = (since - dt.timedelta(days=1)).strftime("%d-%b-%Y")
            typ, data = im.search(None, f'(FROM "{sender}" SINCE {day})')
            ids = (data[0] or b"").split()
            for mid in reversed(ids[-5:]):
                typ, raw = im.fetch(mid, "(RFC822)")
                msg = email.message_from_bytes(raw[0][1])
                try:
                    when = parsedate_to_datetime(msg.get("Date"))
                except (TypeError, ValueError):
                    continue
                if when.tzinfo is None:
                    when = when.replace(tzinfo=dt.timezone.utc)
                if when < since - dt.timedelta(seconds=30):
                    break
                c = code_from_text(_body(msg))
                if c:
                    return c
        finally:
            try:
                im.logout()
            except Exception:
                pass
        time.sleep(8)
    return None


def imap_ok(address, app_password):
    im = imaplib.IMAP4_SSL("imap.gmail.com")
    im.login(address, app_password)
    im.logout()
    return True


class ContentRewards:
    def __init__(self, cfg, secrets, headless=True):
        self.cfg = cfg["content_rewards"]
        self.sec = secrets
        self.headless = headless
        self.pw = self.ctx = self.page = None

    def __enter__(self):
        from playwright.sync_api import sync_playwright
        self.pw = sync_playwright().start()
        self.ctx = self.pw.chromium.launch_persistent_context(
            state_path("cr-profile"), headless=self.headless, viewport={"width": 1280, "height": 900})
        self.page = self.ctx.pages[0] if self.ctx.pages else self.ctx.new_page()
        return self

    def __exit__(self, *a):
        try:
            self.ctx.close()
        finally:
            self.pw.stop()

    def shot(self, name):
        p = state_path(f"shots/{time.strftime('%Y%m%d-%H%M%S')}-{name}.png")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        try:
            self.page.screenshot(path=p, full_page=True)
        except Exception:
            pass
        return p

    def logged_in(self):
        pg = self.page
        pg.goto("https://contentrewards.com/c/submissions", wait_until="domcontentloaded")
        pg.wait_for_timeout(4000)
        return "/login" not in pg.url

    def login(self):
        if self.logged_in():
            return True
        pg = self.page
        pg.goto(self.cfg["login_url"], wait_until="domcontentloaded")
        pg.wait_for_timeout(2500)
        box = pg.locator("input[type=email], input[name=email], input[autocomplete=email]").first
        box.fill(self.sec["CR_EMAIL"])
        since = dt.datetime.now(dt.timezone.utc)
        box.press("Enter")
        log("CR: code asked, reading Gmail")
        code = read_code(self.sec["GMAIL_ADDRESS"], self.sec["GMAIL_APP_PASSWORD"], self.cfg["code_sender"], since)
        if not code:
            self.shot("no-code")
            raise RuntimeError("Content Rewards code mail did not arrive in 2 min")
        digits = pg.locator("input[inputmode=numeric], input[autocomplete=one-time-code], input[maxlength='1']")
        digits.first.click()
        pg.keyboard.type(code, delay=120)
        pg.wait_for_timeout(6000)
        if not self.logged_in():
            self.shot("login-failed")
            raise RuntimeError("Content Rewards login failed after the code")
        log("CR: logged in")
        return True

    def submit(self, campaign_url, post_url):
        """Submit one post link to one campaign. Returns True or raises with a screenshot saved."""
        import re as _re
        self.login()
        pg = self.page
        pg.goto(campaign_url, wait_until="domcontentloaded")
        pg.wait_for_timeout(4000)
        pg.get_by_role("button", name=_re.compile(r"submit clip", _re.I)).first.click()
        pg.wait_for_timeout(2500)
        dlg = pg.locator("[role=dialog]").last
        link = dlg.get_by_placeholder(_re.compile(r"paste|link|url", _re.I)).first
        try:
            link.fill(post_url, timeout=8000)
        except Exception:
            dlg.locator("input[type=url], input[type=text]").first.fill(post_url)
        pg.wait_for_timeout(9000)  # checks may stay grey for FB links - that is fine (LESSONS 2026-12-11)
        box = dlg.get_by_role("checkbox").last
        try:
            if not box.is_checked():
                box.check(timeout=5000)
        except Exception:
            dlg.get_by_text(_re.compile(r"read the requirements", _re.I)).first.click()
        dlg.get_by_role("button", name=_re.compile(r"submit clip", _re.I)).last.click()
        deadline = time.time() + self.cfg.get("submit_timeout_s", 60)
        while time.time() < deadline:
            pg.wait_for_timeout(2000)
            hold = pg.get_by_role("button", name=_re.compile(r"hold to confirm", _re.I))
            if hold.count():
                b = hold.first.bounding_box()
                pg.mouse.move(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
                pg.mouse.down(); pg.wait_for_timeout(2600); pg.mouse.up()
                continue
            if pg.get_by_text(_re.compile(r"clip submitted", _re.I)).count():
                log("CR: submitted", post_url)
                return True
            err = pg.get_by_text(_re.compile(r"already been submitted|already submitted", _re.I))
            if err.count():
                log("CR: was already submitted", post_url)
                return True
        p = self.shot("submit-failed")
        raise RuntimeError(f"no 'Clip submitted' confirmation (screenshot {p})")
