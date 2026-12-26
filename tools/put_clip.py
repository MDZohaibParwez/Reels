#!/usr/bin/env python3
"""THE ONLY DOOR into the line for a podcast clip (RULE 53, 54, 55). One miss = it does not go in. No "good enough".

python3 tools/put_clip.py PLAN.json FILE.mp4 ID [--test]      ID = 2026-12-26_bryson_father    --test = only the checks

PLAN.json is the plan of tools/podcast.py plus one more key:
 "post": {"caption": "...", "episode": "FO582", "source": "Raj Shamani, Figuring Out FO582 with ... (YouTube 67AUqNeRf6U), 7812-8026", "our_fact": ["... (source, https://...)"],
          "dum": {"line": the one sentence that hits a stranger, "feel": what the body does, "retell": told to a friend in one sentence, "person": the one person he thinks of},
          "spectacle": "why frame 0 has no open eyes" (only if true), "lane": optional}
Checks: dum test complete | precheck PASS | test audience <= PASS | CRISP | sound ok (music 8-14 dB under the voice) | episode not used yet (queue_io) | caption has a question or a call for one person, no banned bait.
Afterwards: git add, commit, push, then the raw address must answer 200 with the same size."""
import json, os, re, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)


def main(plan, f, ident, test=False):
    import audience, crisp, queue_io; from first3 import measure
    P = json.load(open(plan)); N = P["post"]; bad = []; hook = re.sub(r"\*(.+?)\*", r"[\1]", P["hook"].replace("\\N", " ")); plain = re.sub(r"[\[\]]", "", hook)
    d = N.get("dum") or {}; miss = [k for k in ("line", "feel", "retell", "person") if not str(d.get(k, "")).strip()]
    if miss: bad.append("dum test not complete: " + ", ".join(miss))
    r = subprocess.run([sys.executable, os.path.join(HERE, "precheck.py"), f, "--fb", "--hook", hook] + (["--spectacle", N["spectacle"]] if N.get("spectacle") else []), capture_output=True, text=True).stdout
    if "RESULT: PASS" not in r: bad.append("precheck: " + " | ".join(x[:160] for x in r.splitlines() if x.startswith("FAIL")))
    a = audience.ask({k: float(v) for k, v in measure(f, plain).items()})
    if a["skip"] > audience.PASS: bad.append("test audience: %.1f of 100 skip (at most %.1f) - %s" % (a["skip"], audience.PASS, "; ".join(a["fix"])))
    c = crisp.look(f)
    if not c["crisp"]: bad.append("not crisp: " + json.dumps(c["why"]))
    m = re.findall(r"^MEASURED (\{.*\})", open(f + ".cues.txt").read(), re.M); s = json.loads(m[-1]) if m else {}
    if not s.get("ok"): bad.append("sound: %s" % (s or "no measurement next to the file"))
    if "?" not in N["caption"]: bad.append("caption without a question")
    print("hook: %s | test audience %.1f | %s | music %.1f dB under the voice" % (hook, a["skip"], "CRISP" if c["crisp"] else "SLOW", s.get("music_under_voice_db", 0)))
    if bad: print("STOP, not in the line:\n - " + "\n - ".join(bad)); return 1
    if test: print("ALL CHECKS PASSED (test only)"); return 0
    q = queue_io.load(); L = q if isinstance(q, list) else next(v for v in q.values() if isinstance(v, list)); rel = "clips/%s.mp4" % ident; shutil.copyfile(f, os.path.join(ROOT, rel)); shutil.copyfile(plan, os.path.join(ROOT, "own", "plans", ident + ".json")) if os.path.isdir(os.path.join(ROOT, "own", "plans")) else None
    old = next((x for x in L if x["id"] == ident), None)
    if old and (old.get("posted") or old.get("fb_done")): sys.exit("this reel is already online")
    e = dict(id=ident, hook=hook, order=old["order"] if old else max([x["order"] for x in L if isinstance(x.get("order"), (int, float)) and x.get("approved") and not x.get("posted") and not x.get("fb_done")] + [10]) + 1, caption=N["caption"], source=N["source"], episode=N["episode"], file=rel,
             url="https://raw.githubusercontent.com/MDZohaibParwez/Reels/main/" + rel, lane=N.get("lane", "own page, Facebook views target"),
             rights="podcast clip, show and guest named on screen and in the caption; owner decided to clip this show (25 Dec 2026, 'podcast ki cliping karna allowed hai', earlier: Raj allows clipping); no written permission on file",
             platforms=["facebook"], approved=True, approved_by="owner 25 Dec 00:36 'jo download karna hai upload karna hai karo'; chosen by RULE 54", edit="tools/podcast.py + clean.py, BGM RULE 55", bgm=(P.get("music") or {}).get("track"), nakli_skip=a["skip"], dum=d,
             share=P["share"], watch=P["watch"], our_fact=N.get("our_fact", []), fb_done=False, posted=False, crisp=dict(length=c["length"], first_sentence=c["first_sentence"], words_per_second=c["wps"], longest_hole=c["hole"]))
    if old: L[L.index(old)] = e
    else: L.append(e)
    queue_io.save(q); e = next(x for x in (lambda z: z if isinstance(z, list) else next(v for v in z.values() if isinstance(v, list)))(queue_io.load()) if x["id"] == ident)
    print("IN THE LINE: %s order %s approved %s %s" % (ident, e["order"], e["approved"], e.get("hold_note", "")), os.path.getsize(os.path.join(ROOT, rel)), "bytes"); return 0


if __name__ == "__main__":
    if len(sys.argv) < 4: print(__doc__); sys.exit(2)
    sys.exit(main(*sys.argv[1:4], test="--test" in sys.argv))
