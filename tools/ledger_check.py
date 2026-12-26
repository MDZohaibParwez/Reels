#!/usr/bin/env python3
"""Fact ledger, checked by machine (RULE 56, STANDARD.md part 11).
python3 tools/ledger_check.py research/SLUG/dossier.md                      rows complete, sources good enough for their status
python3 tools/ledger_check.py research/SLUG/dossier.md --script lines.txt   no number, year or share in the reel without a verified / partly row; no line repeats a false claim; at most three numbers
In a clip plan the same rows stand as "ledger": [{"id","claim","type","status","tier","sources": [...],"safe","note"}]; tools/put_clip.py calls check() and script() by itself.
Never loosen a row to pass: repair the script or bring a real source."""
import json, re, sys
TYPES = {"number", "date", "quote", "name", "event", "causal", "opinion"}; STATUS = {"verified", "partly", "disputed", "unverified", "false"}
WORD = {"half": "50%", "a third": "33%", "a quarter": "25%", "twice": "2x", "double": "2x", "two-time": "2x"}
url = lambda s: re.findall(r"https?://[^\s,;)>\]]+", s if isinstance(s, str) else " ".join(s or [])); dom = lambda u: ".".join(re.sub(r"^www\.", "", u.split("/")[2]).split(".")[-2:])


def rows(path):
    R, on = [], True                                     # only the ledger table counts: the table with the overturning questions names the same IDs again
    for l in open(path):
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if l.startswith("#"): on = "ledger" in l.lower() or not re.match(r"#+\s*\d", l)
        if on and l.lstrip().startswith("|") and re.fullmatch(r"C\d+[a-z]?", c[0]): R.append(dict(zip(("id", "claim", "type", "status", "tier", "sources", "safe", "note"), c + [""] * 8), cells=len(c)))
    return R


def check(R):
    """-> (FAIL list, WARN list)"""
    F, Wn, seen = [], [], set()
    if not R: return ["no ledger: every number, date, name and quote of the reel needs a row"], []
    for r in R:
        i = r.get("id", "?"); U = url(r.get("sources")); st = str(r.get("status", "")).lower(); t = str(r.get("type", "")).lower(); tier = str(r.get("tier", "")).upper(); note = str(r.get("note", "")); F += ["%s stands twice" % i] if i in seen else []; seen.add(i)
        if r.get("cells", 8) != 8: F.append("%s: %d cells instead of 8 (no | inside a cell)" % (i, r["cells"]))
        if t not in TYPES: F.append("%s: type '%s' (allowed: %s)" % (i, t, ", ".join(sorted(TYPES))))
        if st not in STATUS: F.append("%s: status '%s' (allowed: %s)" % (i, st, ", ".join(sorted(STATUS)))); continue
        if st in ("verified", "partly") and not U: F.append("%s: %s without a link" % (i, st))
        if "[snippet]" in note and st in ("verified", "partly"): F.append("%s: only a search snippet was seen, that is 'unverified' until the page itself was opened" % i)
        if st == "verified" and not ("T1" in tier or len({dom(u) for u in U}) >= 2 and "T2" in tier): F.append("%s: verified needs one T1 source or two independent T2 sources (now: %s, %d site(s))" % (i, tier or "no tier", len({dom(u) for u in U})))
        if tier.replace(" ", "") in ("T4",) and st != "unverified": F.append("%s: T4 (social post, collector page) never stands alone" % i)
        if t in ("number", "date") and st in ("verified", "partly", "disputed") and not str(r.get("safe", "")).strip(): F.append("%s: safe wording is missing" % i)
        if st == "unverified" and "next step" not in note.lower(): Wn.append("%s: unverified, name the one step that would settle it ('next step: ...')" % i)
        if t == "causal" and st == "verified" and len(U) < 2: Wn.append("%s: a 'because' with one source only" % i)
        if st == "verified" and len(U) == 1: Wn.append("%s: one source only (fine when it is T1)" % i)
    return F, Wn


def numbers(text):
    t = re.sub(r"https?://\S+|\(?(episode|FO|ep\.?)\s?\d+\)?|CC BY 4\.0|#\S+|\b24/7\b", " ", text, flags=re.I); t = re.sub(r"(?<=\d),(?=\d{3})", "", t); N = []
    for m in re.finditer(r"\d+(?:\.\d+)?\s*(?:%|percent|x\b|times\b|million|billion|thousand|years?\b|hours?\b|in \d+)?", t, re.I): N.append(re.sub(r"\s+|percent", lambda q: "%" if "p" in q.group() else "", m.group().lower()))
    for w, v in WORD.items(): N += [v] * len(re.findall(r"\b%s\b" % w, t, re.I))
    return N


def script(R, lines, limit=3, opinion_ok=True):
    """lines: every sentence that is heard or read in the reel and its caption"""
    F = []; good = " ".join(str(r.get("claim", "")) + " " + str(r.get("safe", "")) + " " + str(r.get("note", "")) for r in R if str(r.get("status")).lower() in ("verified", "partly")); core = lambda x: re.sub(r"[^\d.]", "", x); have = {core(x) for x in numbers(good)}; used = set()
    for l in lines:
        for x in numbers(l):
            used.add(core(x))
            if core(x) not in have: F.append("number '%s' has no verified or partly row: \"%s\"" % (x, l.strip()[:90]))
    W = lambda t: set(re.findall(r"[a-z]{4,}", t.lower()))
    for r in R:
        if str(r.get("status")).lower() == "false":
            c = W(r["claim"])
            for l in lines:
                if c and len(c & W(l)) / len(c) >= .6 and not re.search(r"\b(myth|wrong|false|not true|isn't)\b", l, re.I): F.append("line repeats the false claim %s: \"%s\"" % (r["id"], l.strip()[:90]))
    return F, sorted(used)


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    R = rows(sys.argv[1]); F, Wn = check(R)
    if "--script" in sys.argv: f2, used = script(R, open(sys.argv[sys.argv.index("--script") + 1]).read().splitlines()); F += f2; F += ["%d different numbers in the reel, at most 3" % len(used)] if len(used) > 3 else []
    n = {s: sum(str(r["status"]).lower() == s for r in R) for s in sorted(STATUS)}; print("%d rows: %s" % (len(R), ", ".join("%d %s" % (v, k) for k, v in n.items() if v)))
    for x in Wn: print("WARN", x)
    for x in F: print("FAIL", x)
    print("RESULT:", "FAIL" if F else "PASS"); sys.exit(1 if F else 0)
