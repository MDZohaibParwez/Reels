#!/usr/bin/env python3
"""SHARE GATE (owner, 25 Dec 2026 12:25: "asi ho ki kisi ko share kar paye matlab ek clear reason share karne ka aur video dekhne vale ke liye bhi
ek reason hona chahiye ... aur aacha aur valueable lagna chahiye"). RULE 51.

Runs before any picture work, together with value_gate.py. A plan must carry:
  "share": {"who": "wife -> husband",                      the ONE person the viewer thinks of (94 % of people think of the receiver before they share: NYT study)
            "says": "this is for you, do the dishes",      what the viewer types when sending it (3-14 words, his own words)
            "why": "us",                                   us = that is so us / useful = it helps you / wow = you will not believe this / proof = see, I told you / laugh
            "at": 1776.2},                                 second in the SOURCE of the line that carries it (must be in the reel)
  "watch": {"question": "What does Michelle want from men?",  opened by the hook
            "pays": 1777.4},                               second in the SOURCE where it is answered: not in the first third of the reel
  "notes": [{"t": 21.0, "d": 3.0, "text": "Moms: *2.8 hours* a day\\nDads: 1.7", "src": "US Labor Dept, 2025"}]     our OWN true fact that the clip does not say
No begging: "share / tag / send this / like if / comment YES / follow" in hook, end or notes = STOP. Facebook demotes engagement bait, also when it is spoken.

    python3 tools/share_gate.py PLAN.json            prints PASS or the reason
    python3 tools/share_gate.py --caption "text"     checks a caption for begging
    python3 tools/share_gate.py --queue              checks every reel that still waits
"""
import json, re, sys

WHO = re.compile(r"\b(wife|husband|mom|mum|mother|dad|father|parents?|daughter|son|kids?|teenager|brother|sister|sibling|grand(ma|pa|mother|father|parents)|friend|best friend|roommate|partner|girlfriend|boyfriend|"
                 r"ex|boss|manager|colleague|coworker|co-worker|employee|teammate|coach|teacher|student|classmate|neighbou?r|cousin|uncle|aunt|niece|nephew|in-laws?|couple|crush|nurse|driver|founder|team|family|group chat)\b", re.I)
NOBODY = re.compile(r"\b(every(one|body)|all people|people in general|any(one|body)|viewers?|audience|fans?|followers?|public|world)\b", re.I)
BAIT = re.compile(r"\b(share (this|it|with|if)|tag (a|your|someone|them|the|him|her)|send (this|it) to|like (this )?if|double tap|comment ['\"]?(yes|no|below|if)|type ['\"]?\w+['\"]? (if|below)|follow (us|me|for)|repost)\b", re.I)
WHY = ("us", "useful", "wow", "proof", "laugh")
words = lambda s: re.findall(r"[a-z0-9$%']+", str(s or "").replace("*", "").lower())


def bait(text):
    m = BAIT.search(re.sub(r"[\[\]*]", "", str(text or "")).replace("\\N", " ")); return m.group(0) if m else None


def reel_time(P, sec):
    """Second of the source -> how far into the reel it comes (0..1), None when it is not in the reel."""
    R = [r[:2] for r in P.get("ranges") or []]; total = sum(b - a for a, b in R); t = 0.0
    for a, b in R:
        if a - .4 <= sec <= b + .4: return (t + min(max(sec - a, 0), b - a)) / max(total, .1)
        t += b - a
    return None


def own_film(P):
    """our own explainer (RULE 52): the whole film is ours, "at" and "pays" are seconds of the film, the checked facts are the notes"""
    return {**P, "ranges": [[0, float(P.get("dur") or 60)]], "hook": " ".join(P["hook"]) if isinstance(P.get("hook"), list) else P.get("hook"), "notes": [{"text": f.get("say"), "src": f.get("source"), "d": 3} for f in P.get("facts") or []]}


# M141 (26 Dec 2026, CODE; repeat of RULE 48 "value nahi" 24 Dec): the first own film (Starbucks, gift cards, state laws) was a
# company + money + list film = information nobody feels or sends: 14 FB views in 4 h, while the podcast clips of the same day got
# 136-3,913. The owner corrected it at 00:06 (RULE 52.1). A written rule was the only guard, so it is code now: an own film must be
# RELATE or MOTIVATION, speak to "you", not be led by a company, and carry at most 3 numbers. Runs at the start of voice.py (before
# the 90 minutes of work) and again in explain.py.
BRANDS = re.compile(r"\b(starbucks|mcdonald'?s|apple|amazon|google|walmart|costco|target|tesla|nike|adidas|netflix|disney|coca[- ]cola|pepsi|"
                    r"microsoft|meta|facebook|instagram|tiktok|uber|airbnb|spotify|samsung|ikea|chipotle|subway|kfc|burger king|wendy'?s|"
                    r"taco bell|domino'?s|visa|mastercard|paypal|boxabl|carvana|vulcan|bank of america|chase|wells fargo|at&t|verizon)\b", re.I)
MONEYVERB = re.compile(r"\b(made|makes|earns?|earned|booked|sold|sells|charges?|charged|profits?|revenue|pockets?|pocketed|keeps?|kept)\b", re.I)
MONEY = re.compile(r"(\$\s?\d|\b\d[\d,.]*\s?(million|billion|trillion)\b|\b(million|billion|trillion) dollars\b)", re.I)
YOU = re.compile(r"\b(you|your|you're|you'll|yours|yourself)\b", re.I)
NUMW = r"(?:\d[\d,.]*%?|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|billion|trillion|percent)"
NUMPHRASE = re.compile(NUMW + r"(?:(?:[\s-]|\band\b)+" + NUMW + r")*", re.I)
MAX_NUMBERS = 3        # RULE 52.1 said 2; the best own film so far (last_week) has 3 ("four thousand", "twenty-five", "forty")


def numbers(text):
    return [m.group(0) for m in NUMPHRASE.finditer(str(text or "")) if re.search(r"[a-z0-9]", m.group(0), re.I)]


def own_topic(P):
    """RULE 52.1 (owner 26 Dec 00:06) as code. None = ok, else the reason in Hinglish."""
    hook = " ".join(P["hook"]) if isinstance(P.get("hook"), list) else str(P.get("hook") or "")
    title = " ".join(x for x in (P.get("title"), hook) if x).replace("*", "")
    spoken = " ".join(" ".join(s[0] for s in l.get("show", [])) for l in P.get("lines") or [])
    if P.get("kind") not in ("relate", "motivation"):
        return 'OWN FILM GATE (M141): plan.json mein "kind": "relate" ya "motivation" likho. Company ke numbers, survey, kanoon, saving tips = information, koi feel nahi karta aur koi bhejta nahi (owner 26 Dec 00:06).'
    b = BRANDS.search(title)
    if b or (MONEY.search(title) and MONEYVERB.search(title)):
        return f'OWN FILM GATE (M141): title/hook ek company ya paise ki kamai par hai ("{b.group(0) if b else MONEY.search(title).group(0)}"). Starbucks film = 14 views. Title viewer ke baare mein ho ("You tripped and everyone saw it").'
    if not YOU.search(title):
        return 'OWN FILM GATE (M141): title/hook mein "you / your" nahi hai. Own film EK insaan se baat karti hai (RULE 52.1).'
    n = numbers(spoken)
    if len(n) > MAX_NUMBERS:
        return f"OWN FILM GATE (M141): script mein {len(n)} numbers hain ({', '.join(n[:8])}). Zyada se zyada {MAX_NUMBERS}: number feel nahi hota."
    return None


def check(P):
    if P.get("lines"):
        r = own_topic(P)
        if r: return r
        P = own_film(P)
    s, w, n = P.get("share"), P.get("watch"), P.get("notes")
    if not isinstance(s, dict): return 'SHARE GATE: "share" nahi hai. Pehle likho: kaun kisko bhejega aur kya likhkar {"who","says","why","at"}. Koi ek insaan dimaag mein nahi aata to ye reel mat banao.'
    who = str(s.get("who") or "")
    if NOBODY.search(who) or not WHO.search(who): return f'SHARE GATE: "who" = "{who}" kisi EK insaan ka naam nahi hai (wife -> husband, friend who overthinks, mom ...). "Sab log" ko koi nahi bhejta.'
    k = len(words(s.get("says")))
    if not 3 <= k <= 14: return 'SHARE GATE: "says" = wo 3-14 shabd jo bhejne wala khud likhega (e.g. "this is literally you").'
    if bait(s.get("says")): return 'SHARE GATE: "says" mein bheek hai (share / tag). Bhejne wale ke apne shabd likho.'
    if s.get("why") not in WHY: return f'SHARE GATE: "why" in mein se ek: {", ".join(WHY)}.'
    if not isinstance(s.get("at"), (int, float)) or reel_time(P, s["at"]) is None: return 'SHARE GATE: share wali line ("at") reel ke ranges mein nahi hai.'
    if not isinstance(w, dict) or len(words(w.get("question"))) < 4: return 'SHARE GATE: "watch" nahi hai: hook kaunsa sawaal kholta hai (4+ words), aur "pays" = kis second pe jawab milta hai.'
    f = reel_time(P, w["pays"]) if isinstance(w.get("pays"), (int, float)) else None
    if f is None: return 'SHARE GATE: jawab ("pays") reel mein nahi hai: dekhne wala khaali haath jaayega.'
    if f < .33: return f"SHARE GATE: jawab reel ke {round(f * 100)} % par hi mil jaata hai, uske baad rukne ki wajah nahi. 33 % ke baad rakho."
    if not isinstance(n, list) or not n: return 'SHARE GATE: "notes" nahi hai. Kam se kam ek sachcha fact JO CLIP MEIN NAHI BOLA GAYA, source ke saath (Meta sirf captions wali clip ko original nahi maanta; hamare data mein fact wali 3/3 chali, bina fact wali 0/7).'
    for q in n:
        if len(words(q.get("text"))) < 4 or len(words(q.get("src"))) < 1: return 'SHARE GATE: har note mein "text" (4+ words) aur "src" (kahan se) chahiye. Source nahi = mat likho.'
        if q.get("in") == "caption": continue               # RULE 53: the fact stands in the caption, the reel does not stop talking for it
        if float(q.get("d", 3)) < 2.2: return "SHARE GATE: note 2.2 s se kam dikhega to padha nahi jaayega."
    for name in ("hook", "end"):
        if bait(P.get(name)): return f'SHARE GATE: {name} mein "{bait(P[name])}" likha hai. Facebook aisi bheek wali post ko neeche karta hai. Baat khud itni sahi ho ki log bhejein.'
    for q in n:
        if bait(q["text"]): return "SHARE GATE: note mein share / tag ki bheek hai."
    return None


def enforce(P):
    if P.get("share") == "off":                        # only for a brief that forbids added text, or a pure test render; say it in the queue entry too
        return
    r = check(P)
    if r: sys.exit("STOP " + r)


if __name__ == "__main__":
    if sys.argv[1] == "--queue":                          # every reel that still waits: no begging in caption or hook
        bad = [(r["id"], b) for r in json.load(open(sys.argv[2] if len(sys.argv) > 2 else "queue.json"))["reels"] if r.get("approved") and not (r.get("fb_done") and (r.get("ig_done") or "instagram" not in r.get("platforms", []))) and not r.get("posted") for b in [next((x for x in map(bait, (r.get("caption"), r.get("caption_fb"), r.get("hook"), r.get("end"))) if x), None)] if b]
        print("\n".join(f"FAIL {i}: {b}" for i, b in bad) or "PASS: no begging in the waiting line"); sys.exit(1 if bad else 0)
    if sys.argv[1] == "--caption": b = bait(sys.argv[2]); print("PASS" if not b else f'FAIL: "{b}"'); sys.exit(1 if b else 0)
    P = json.load(open(sys.argv[1])); import os; c = os.path.join(os.path.dirname(sys.argv[1]), "cues.json")
    if P.get("lines") and os.path.exists(c): P["dur"] = json.load(open(c))["dur"]
    r = check(P); print("PASS" if r is None else r); sys.exit(0 if r is None else 1)
