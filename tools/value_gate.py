#!/usr/bin/env python3
"""VALUE GATE (owner 24 Dec 2026, RULE 48): "har video se koi na koi value provide honi chahiye" and
"value nahi hai to reel banni hi nahi chahiye, credit barbaad nahi hoga".

Checked BEFORE any picture work: talk.py stops at the very start (before the face crops), clean.py stops before rendering.
A plan must carry:
  "value": {
    "takeaway": "Write down your goals every morning and check them at night",   # what the VIEWER can use or retell
    "said_at": 726.4,                       # second in the SOURCE where the speaker says it (must be inside "ranges")
    "on_screen": "goals every morning"      # these words must stand in the hook or the end text, so the value is SEEN
  }
A takeaway is a rule, a number, a step or a lesson the viewer can apply. A fact about a famous person's life is not one.

    python3 tools/value_gate.py PLAN.json      # check one plan, prints PASS or the reason
"""
import json
import re
import sys

ACTION = re.compile(
    r"\b(do|don'?t|start|stop|save|spend|ask|use|write|make|earn|learn|try|build|sell|pick|keep|never|always|every|"
    r"each|first|instead|before|after|until|if|when|how|step|rule|habit|plan|price|cost|invest|practice|show up|"
    r"quit|focus|read|call|apply|charge|negotiate|track|cut|double|small|daily|weekly|minutes?|hours?|days?|years?)\b",
    re.I)
VAGUE_ONLY = re.compile(r"^\s*(be )?(inspired|motivated|inspiring|motivation|success|hard work|never give up|believe in yourself)\W*$", re.I)


def _plain(s):
    s = re.sub(r"\\h|\\N", " ", s or "")
    return re.sub(r"[^a-z0-9%$ ]+", " ", s.replace("*", "").lower()).split()


def check(P):
    """Return None if the plan passes, else the reason (Hinglish, short)."""
    v = P.get("value")
    if not isinstance(v, dict):
        return ('VALUE GATE: plan mein "value" nahi hai. Pehle likho viewer ko kya milega '
                '{"takeaway", "said_at", "on_screen"} - takeaway nahi mila to ye clip mat banao (RULE 48).')
    t = str(v.get("takeaway") or "").strip()
    if len(t.split()) < 6:
        return "VALUE GATE: takeaway kam se kam 6 words ka saaf sabak ho (rule / number / step / lesson)."
    if VAGUE_ONLY.match(t) or not (ACTION.search(t) or re.search(r"\d", t)):
        return ("VALUE GATE: takeaway sirf jaankari ya motivation hai, viewer kuch apply nahi kar sakta. "
                "Rule, number ya step chahiye - nahi hai to dusra moment chuno.")
    sa = v.get("said_at")
    rng = P.get("ranges")
    if not isinstance(sa, (int, float)):
        return 'VALUE GATE: "said_at" (source ka second jahan sabak bola gaya) nahi hai.'
    if isinstance(rng, list) and rng and not any(r[0] - 0.5 <= sa <= r[1] + 0.5 for r in rng):
        return f"VALUE GATE: sabak {sa}s pe bola gaya, par wo second reel ke ranges mein nahi hai - sabak reel mein hona chahiye."
    on = _plain(v.get("on_screen"))
    if len(on) < 2:
        return 'VALUE GATE: "on_screen" mein sabak ke 2+ words likho jo screen pe dikhenge.'
    shown = " ".join(_plain(P.get("hook")) + ["|"] + _plain(P.get("end")))
    if " ".join(on) not in shown:
        return 'VALUE GATE: "on_screen" ke words hook ya end text mein nahi hain - sabak screen pe dikhna chahiye, sirf bolna kaafi nahi.'
    return None


def enforce(P):
    r = check(P)
    if r:
        sys.exit("STOP " + r)


if __name__ == "__main__":
    P = json.load(open(sys.argv[1]))
    r = check(P)
    print("PASS" if r is None else r)
    sys.exit(0 if r is None else 1)
