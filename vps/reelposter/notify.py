"""Short Hinglish alerts to the owner's own Gmail (same app password as the code reader). No Claude usage."""
import smtplib
from email.message import EmailMessage

from .util import log


def send(secrets, subject, body):
    addr = secrets.get("GMAIL_ADDRESS")
    pw = secrets.get("GMAIL_APP_PASSWORD")
    to = secrets.get("NOTIFY_TO") or addr
    if not (addr and pw and to):
        log("notify skipped (no Gmail secrets):", subject)
        return False
    m = EmailMessage()
    m["From"] = addr
    m["To"] = to
    m["Subject"] = "[Reel VPS] " + subject
    m.set_content(body)
    try:
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as s:
            s.starttls()
            s.login(addr, pw)
            s.send_message(m)
        return True
    except Exception as ex:  # never let an alert failure stop posting
        log("notify failed:", ex)
        return False
