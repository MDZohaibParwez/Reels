"""2026-12-10 (LESSONS M77): one source file was logged under two names (vulcan_st.mp4 on 8 Dec, sharktank.mp4 on 9 Dec)
and a 3rd run saved it as shark.mp4 -> free.py said "nothing used yet" for a half-used source. Overlap checks now match a
source by canonical name (footage_aliases.json) OR by file size in bytes ("fp", logged by assemble.py since 10 Dec)."""
import json, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
_AL = os.path.join(ROOT, "footage_aliases.json")
ALIASES = json.load(open(_AL)) if os.path.exists(_AL) else {}


def canon(name):
    n = os.path.basename(name); return ALIASES.get(n, n)


def fp(path):
    try: return str(os.path.getsize(path))
    except OSError: return None


def same(entry, path):
    """entry = footage_used.json row; path = local source file."""
    f = fp(path)
    return canon(entry["src"]) == canon(path) or (f is not None and entry.get("fp") == f)
