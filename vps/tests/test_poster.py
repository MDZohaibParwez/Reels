"""End-to-end tests with a local git 'origin', fake Meta and fake Content Rewards. Nothing is published.

    cd vps && python3 -m pytest -q tests
"""
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
from zoneinfo import ZoneInfo

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
VPS = os.path.dirname(HERE)
sys.path.insert(0, VPS)

IST = ZoneInfo("Asia/Kolkata")
NOW = dt.datetime(2026, 12, 22, 9, 0, tzinfo=IST).astimezone(dt.timezone.utc)
CAMP = "https://contentrewards.com/c/campaigns/16e8fdb7-d383-4f28-af8d-5ac9f3aa75bb"


def sh(*a, cwd=None):
    subprocess.run(a, cwd=cwd, check=True, capture_output=True)


def reel(i, **kw):
    e = {"id": f"r{i}", "url": f"https://raw.githubusercontent.com/x/y/main/clips/r{i}.mp4",
         "caption": f"Hook {i} line\nmore", "campaign": f"Camp - {CAMP}", "approved": True,
         "posted": False, "submitted": False, "score": 80, "pays_on": ["instagram"]}
    e.update(kw)
    return e


@pytest.fixture
def repo(tmp_path, monkeypatch):
    origin = tmp_path / "origin.git"
    work = tmp_path / "work"
    sh("git", "init", "--quiet", "--bare", "-b", "main", str(origin))
    sh("git", "clone", "--quiet", str(origin), str(work))
    os.makedirs(work / "vps")
    shutil.copy(os.path.join(VPS, "config.json"), work / "vps" / "config.json")
    q = {"note": "x", "reels": [reel(1, approved=False), reel(2), reel(3)], "auto_submit": True, "min_score": 72}
    (work / "queue.json").write_text(json.dumps(q, indent=1))
    g = [{"id": "g1", "url": "https://raw.githubusercontent.com/x/y/main/clips/g1.mp4", "caption": "Gaming cap",
          "yt_title": "Tyr update #3 ignores armor #Shorts", "approved": True, "posted": False, "score": 80,
          "campaign_link": CAMP, "platforms": ["youtube", "facebook"]}]
    (work / "queue_gaming.json").write_text(json.dumps(g, indent=1))
    (work / "campaign_status.json").write_text(json.dumps({"campaigns": {}}))
    for c in (["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "--quiet", "-m", "init"],
              ["push", "--quiet", "origin", "HEAD:main"]):
        sh("git", *c, cwd=str(work))
    monkeypatch.setenv("REELPOSTER_REPO", str(work))
    monkeypatch.setenv("REELPOSTER_STATE", str(tmp_path / "state"))
    for m in [k for k in sys.modules if k.startswith("reelposter")]:
        del sys.modules[m]
    return work


class FakeMeta:
    def __init__(self, fail_ig=False):
        self.calls = []
        self.fail_ig = fail_ig

    def ig_find_existing(self, ig, tok, cap):
        return None

    def ig_post_reel(self, ig, tok, url, cap):
        self.calls.append(("ig", url))
        if self.fail_ig:
            from reelposter.meta import MetaError
            raise MetaError("boom")
        return {"ig_media_id": "m1", "post_url": "https://www.instagram.com/reel/ABC/"}

    def fb_post_video(self, page, tok, url, desc):
        self.calls.append(("fb", page, url))
        return {"fb_post_id": "v9", "fb_post_url": "https://www.facebook.com/v9", "fb_reel_url": "https://www.facebook.com/reel/v9"}


class FakeCR:
    def __init__(self):
        self.subs = []

    def submit(self, camp, link):
        self.subs.append((camp, link))
        return True


SEC = {"PAGE_TOKEN_1373322172540123": "t1", "PAGE_TOKEN_1426903957175105": "t2"}


def runner(meta, cr, live=True, notes=None):
    from reelposter.runner import Runner
    notes = notes if notes is not None else []
    return Runner(meta=meta, cr_factory=lambda: cr, notifier=lambda s, b: notes.append((s, b)),
                  now=lambda: NOW, secrets=SEC, live=live)


def push_queue(work, q):
    (work / "queue.json").write_text(json.dumps(q, indent=1))
    sh("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qam", "q", cwd=str(work))
    sh("git", "push", "-q", "origin", "HEAD:main", cwd=str(work))


def origin_queue(work, name="queue.json"):
    sh("git", "fetch", "--quiet", "origin", cwd=str(work))
    out = subprocess.run(["git", "show", f"origin/main:{name}"], cwd=str(work), capture_output=True, text=True)
    return json.loads(out.stdout)


def test_dry_run_posts_nothing(repo):
    m, cr = FakeMeta(), FakeCR()
    assert runner(m, cr, live=False).post_lane("mictalk", "facebook") == "dry-run"
    assert m.calls == [] and cr.subs == []


def test_rule42_lanes_ig_then_fb(repo):
    """IG line by ig_order (+ Content Rewards), FB line by order; posted=true only when both are done."""
    q = json.loads((repo / "queue.json").read_text())
    q["reels"][1].update(order=20, ig_order=2, platforms=["instagram", "facebook"])
    q["reels"][2].update(order=10, ig_order=1, platforms=["instagram", "facebook"])
    push_queue(repo, q)
    m, cr = FakeMeta(), FakeCR()
    assert runner(m, cr).post_lane("mictalk", "instagram") == "posted"
    e3 = origin_queue(repo)["reels"][2]
    assert e3["ig_done"] and e3["posted"] is False and e3["submitted"] and cr.subs == [(CAMP, "https://www.instagram.com/reel/ABC/")]
    assert runner(m, cr).post_lane("mictalk", "facebook") == "posted"
    e3 = origin_queue(repo)["reels"][2]
    assert e3["fb_done"] and e3["fb_video_id"] == "v9" and e3["posted"] is True and e3["fb_posted_at"].endswith("IST")
    assert [c[0] for c in m.calls] == ["ig", "fb"]


def test_no_score_gate_and_order(repo):
    """RULE 42: score 60 still goes; smallest order first; unapproved never."""
    q = json.loads((repo / "queue.json").read_text())
    q["min_score"] = None
    q["reels"][0].update(order=1)  # not approved
    q["reels"][1].update(order=5, score=60, platforms=["facebook"], pays_on=[])
    q["reels"][2].update(order=3, score=None, platforms=["facebook"], pays_on=[])
    push_queue(repo, q)
    m, cr = FakeMeta(), FakeCR()
    runner(m, cr).post_lane("mictalk", "facebook")
    runner(m, cr).post_lane("mictalk", "facebook")
    ids = [c[2] for c in m.calls]
    assert ids[0].endswith("r3.mp4") and ids[1].endswith("r2.mp4")
    out = origin_queue(repo)["reels"]
    assert out[1]["posted"] and out[2]["posted"] and not out[0]["posted"] and cr.subs == []


def test_fb_failure_tries_next_reel(repo):
    q = json.loads((repo / "queue.json").read_text())
    q["reels"][1].update(order=1, platforms=["facebook"])
    q["reels"][2].update(order=2, platforms=["facebook"])
    push_queue(repo, q)

    class Flaky(FakeMeta):
        def fb_post_video(self, page, tok, url, desc):
            if url.endswith("r2.mp4"):
                from reelposter.meta import MetaError
                raise MetaError("boom")
            return super().fb_post_video(page, tok, url, desc)
    m, cr, notes = Flaky(), FakeCR(), []
    assert runner(m, cr, notes=notes).post_lane("mictalk", "facebook") == "posted"
    out = origin_queue(repo)["reels"]
    assert out[1]["vps_attempts_facebook"] == 1 and "boom" in out[1]["fb_error"] and out[2]["fb_done"]
    assert notes and "dikkat" in notes[0][0]


def test_skip_ceo_chat_and_already_on_fb(repo):
    q = json.loads((repo / "queue.json").read_text())
    q["reels"][1].update(order=1, platforms=["facebook"], hold_note="FACEBOOK ONLY: posted by the CEO chat")
    q["reels"][2].update(order=2, platforms=["facebook"], fb_video_id="old1")
    push_queue(repo, q)
    m, cr = FakeMeta(), FakeCR()
    assert runner(m, cr).post_lane("mictalk", "facebook") == "nothing posted"
    out = origin_queue(repo)["reels"]
    assert m.calls == [] and out[2]["fb_done"] is True and not out[1].get("fb_done")


def test_fb_cap_six(repo):
    from reelposter import pick
    cfg = json.load(open(os.path.join(VPS, "config.json")))
    q = cfg["queues"]["mictalk"]
    today = NOW.astimezone(IST).strftime("%Y-%m-%d") + " 08:52 IST"
    ents = [reel(i, fb_posted_at=today, fb_done=True, posted=True) for i in range(6)] + [reel(9, order=1)]
    c, why = pick.lane_queue(ents, "facebook", q, NOW, IST)
    assert c == [] and "cap" in why


def test_gaming_youtube_feed_and_fb(repo):
    m, cr = FakeMeta(), FakeCR()
    assert runner(m, cr).post("gaming") == "posted"
    g = origin_queue(repo, "queue_gaming.json")[0]
    assert g["posted"] and g["yt_status"] == "requested" and g["fb_post_id"] == "v9"
    assert m.calls == [("fb", "1426903957175105", g["url"])]
    feed = subprocess.run(["git", "show", "origin/main:vps/feeds/gaming_youtube.xml"], cwd=str(repo),
                          capture_output=True, text=True).stdout
    assert "<guid isPermaLink=\"false\">g1</guid>" in feed and "Tyr update #3" in feed
    assert cr.subs == []  # gaming pays youtube only; FB not submitted, YT waits for ytwatch


def test_ytwatch_finds_upload_and_submits(repo, monkeypatch):
    m, cr = FakeMeta(), FakeCR()
    runner(m, cr).post("gaming")
    from reelposter import youtube
    monkeypatch.setattr(youtube, "channel_videos", lambda chan: [{"id": "vid123", "title": "Tyr update #3 ignores armor #Shorts"}])
    r = runner(m, cr)
    r.sec = dict(SEC, YT_CHANNEL_ID="UCx")
    r._now = lambda: NOW + dt.timedelta(minutes=20)
    assert r.ytwatch() == "found 1"
    g = origin_queue(repo, "queue_gaming.json")[0]
    assert g["yt_url"] == "https://www.youtube.com/shorts/vid123" and g["submitted_platforms"] == ["youtube"]
    assert cr.subs == [(CAMP, "https://www.youtube.com/shorts/vid123")]


def test_feed_dedupes_and_escapes():
    from reelposter import youtube
    e = {"id": "a&b", "yt_title": "Fire <3", "caption": "x"}
    x1 = youtube.feed_with("", e, "https://u/v.mp4", NOW)
    x2 = youtube.feed_with(x1, e, "https://u/v.mp4", NOW)
    assert x2.count("<item>") == 1 and "Fire &lt;3" in x2
    import xml.etree.ElementTree as ET
    ET.fromstring(x2)


def test_code_parser():
    from reelposter.cr import code_from_text
    assert code_from_text("Your Content Rewards code is 482913. It expires") == "482913"
    assert code_from_text("hello 2026 world 123456 end") == "123456"
    assert code_from_text("nothing") is None



def test_own_film_waits_for_its_slot_and_reserve_skipped(repo):
    from reelposter import pick
    cfg = json.load(open(os.path.join(VPS, "config.json")))
    q = cfg["queues"]["mictalk"]
    day = NOW.astimezone(IST).strftime("%Y-%m-%d")
    film = reel(1, order=1, slot=day + " 23:52 IST")
    ents = [film, reel(2, order=2), reel(3, order=0, reserve=True), reel(4, order=3, slot="08:52")]
    c, _ = pick.lane_queue(ents, "facebook", q, NOW, IST)  # 09:00 IST: the film waits, the reserve never goes
    assert [e["id"] for e in c] == [ents[1]["id"], ents[3]["id"]]
    late = dt.datetime.fromisoformat(day + "T23:40:00").replace(tzinfo=IST)
    c, _ = pick.lane_queue(ents, "facebook", q, late, IST)  # its slot has come: it goes first
    assert c[0]["id"] == film["id"]
