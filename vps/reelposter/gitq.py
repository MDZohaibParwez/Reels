"""Queue files in the git repo: sync, read, and update one entry safely.

Other writers (the reel-making and gaming Claude runs) push to the same branch, so every write is:
fetch -> reset to origin -> apply OUR fields to the fresh file -> commit -> push, retried on a race.
The file's own indent is kept so a diff only shows the changed fields (LESSONS M86).
"""
import json
import os
import re
import subprocess
import time

from .util import REPO, log

AUTHOR = ["-c", "user.name=reelposter (VPS)", "-c", "user.email=reelposter@users.noreply.github.com"]


def git(*args, check=True):
    r = subprocess.run(["git", "-C", REPO, *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {r.stderr.strip()[-400:]}")
    return r


def sync(branch="main"):
    git("fetch", "--quiet", "origin", branch)
    git("reset", "--quiet", "--hard", f"origin/{branch}")


def _indent(path):
    try:
        with open(path) as f:
            f.readline()
            m = re.match(r"^( +)\S", f.readline() or "")
        return len(m.group(1)) if m else 2
    except OSError:
        return 2


def load(rel):
    with open(os.path.join(REPO, rel)) as f:
        return json.load(f)


def save(rel, data):
    path = os.path.join(REPO, rel)
    ind = _indent(path)
    with open(path, "w") as f:
        json.dump(data, f, indent=ind, ensure_ascii=False)


def entries(data):
    return data["reels"] if isinstance(data, dict) else data


def find(data, entry_id):
    for e in entries(data):
        if e.get("id") == entry_id:
            return e
    return None


def update_entry(rel, entry_id, fields, message, branch="main", tries=4, extra_files=None):
    """Set `fields` on entry `entry_id` in queue file `rel` and push. extra_files: {rel: text} written too."""
    return update_many(rel, {entry_id: fields}, message, branch, tries, extra_files)


def update_many(rel, changes, message, branch="main", tries=4, extra_files=None):
    """changes = {entry_id: {field: value}}; a value of a callable gets the old value and returns the new one."""
    last = None
    for attempt in range(tries):
        try:
            sync(branch)
            data = load(rel)
            for entry_id, fields in changes.items():
                e = find(data, entry_id)
                if e is None:
                    raise RuntimeError(f"entry {entry_id} not in {rel}")
                for k, v in fields.items():
                    e[k] = v(e.get(k)) if callable(v) else v
            save(rel, data)
            for frel, text in (extra_files or {}).items():
                p = os.path.join(REPO, frel)
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, "w") as f:
                    f.write(text)
                git("add", "--sparse", frel)
            git("add", "--sparse", rel)
            if not git("diff", "--cached", "--quiet", check=False).returncode:
                return True  # nothing changed
            git(*AUTHOR, "commit", "--quiet", "-m", message)
            git("push", "--quiet", "origin", f"HEAD:{branch}")
            return True
        except RuntimeError as ex:
            last = ex
            log("git retry", attempt + 1, ex)
            time.sleep(3 + attempt * 4)
    raise RuntimeError(f"could not save {rel} after {tries} tries: {last}")


def write_file(rel, text, message, branch="main", tries=4):
    last = None
    for attempt in range(tries):
        try:
            sync(branch)
            p = os.path.join(REPO, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w") as f:
                f.write(text)
            git("add", "--sparse", rel)
            if not git("diff", "--cached", "--quiet", check=False).returncode:
                return True
            git(*AUTHOR, "commit", "--quiet", "-m", message)
            git("push", "--quiet", "origin", f"HEAD:{branch}")
            return True
        except RuntimeError as ex:
            last = ex
            log("git retry", attempt + 1, ex)
            time.sleep(3 + attempt * 4)
    raise RuntimeError(f"could not save {rel}: {last}")
