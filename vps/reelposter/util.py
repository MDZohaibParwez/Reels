"""Shared helpers: paths, config, secrets, time, local state, logging."""
import datetime as dt
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

REPO = os.environ.get("REELPOSTER_REPO", "/repo")
STATE = os.environ.get("REELPOSTER_STATE", "/state")
SECRETS = os.environ.get("REELPOSTER_SECRETS", "/secrets/secrets.env")


def config():
    with open(os.path.join(REPO, "vps", "config.json")) as f:
        return json.load(f)


def tz(cfg=None):
    return ZoneInfo((cfg or {}).get("tz", "Asia/Kolkata"))


def now_utc():
    return dt.datetime.now(dt.timezone.utc)


def iso(t=None):
    return (t or now_utc()).astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_time(s, zone):
    """Parse the time formats the queues use: ISO UTC, or 'YYYY-MM-DD HH:MM IST'."""
    if not s or not isinstance(s, str):
        return None
    s = s.strip()
    try:
        if s.endswith("Z"):
            return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
        t = dt.datetime.fromisoformat(s)
        return t if t.tzinfo else t.replace(tzinfo=zone)
    except ValueError:
        pass
    m = re.match(r"(\d{4}-\d{2}-\d{2})(?:[ T](\d{1,2}:\d{2}))?", s)
    if not m:
        return None
    t = dt.datetime.strptime(m.group(1) + " " + (m.group(2) or "00:00"), "%Y-%m-%d %H:%M")
    return t.replace(tzinfo=zone)


def load_secrets(path=None):
    path = path or SECRETS
    out = {}
    if os.path.exists(path):
        for line in open(path):
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip().strip("'\"")
    return out


def save_secrets(values, path=None):
    path = path or SECRETS
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write("# reelposter secrets - never commit, never share\n")
        for k in sorted(values):
            f.write(f"{k}={values[k]}\n")
    os.replace(tmp, path)


def state_path(name):
    os.makedirs(STATE, exist_ok=True)
    return os.path.join(STATE, name)


def load_state(name, default=None):
    p = state_path(name)
    if os.path.exists(p):
        try:
            return json.load(open(p))
        except ValueError:
            pass
    return {} if default is None else default


def save_state(name, data):
    p = state_path(name)
    with open(p + ".tmp", "w") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
    os.replace(p + ".tmp", p)


def is_live():
    return os.path.exists(state_path("LIVE"))


def log(*a):
    line = iso() + " " + " ".join(str(x) for x in a)
    print(line, flush=True)
    try:
        with open(state_path("reelposter.log"), "a") as f:
            f.write(line + "\n")
    except OSError:
        pass


def die(msg, code=1):
    log("ERROR", msg)
    sys.exit(code)
