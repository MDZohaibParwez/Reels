#!/usr/bin/env python3
"""queue_io.py - load/save queue.json WITHOUT reformatting it (LESSONS M86, 2026-12-11).

Writers disagreed on the indent (metrics.py note said 1, the file was 2) -> one approval flip became a 3,500-line diff.
save() keeps whatever indent the file on disk already uses, so a diff only shows the fields that changed.

    from queue_io import load, save
    q = load(); ...; save(q)
"""
import json, os, re

QUEUE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "queue.json")


def _indent(path):
    try:
        with open(path) as f:
            f.readline(); m = re.match(r"^( +)\"", f.readline() or "")
        return len(m.group(1)) if m else 2
    except OSError:
        return 2


def load(path=QUEUE):
    return json.load(open(path))


def save(q, path=QUEUE):
    ind = _indent(path)
    with open(path, "w") as f:
        json.dump(q, f, indent=ind, ensure_ascii=False)
    return ind


if __name__ == "__main__":
    print("queue.json indent:", _indent(QUEUE))
