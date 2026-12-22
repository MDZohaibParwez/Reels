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


def origin_queue(work, name="queue.json"):
    sh("git", "fetch", "--quiet", "origin", cwd=str(work))
    out = subprocess.run(["git", "show", f"origin/main:{name}"], cwd=str(work), capture_output=True, text=True)
    return json.loads(out.stdout)


def test_dry_run_posts_nothing(repo):
    m, cr = FakeMeta(), FakeCR()
    assert runner(m, cr, live=False).post("mictalk") == "dry-run"
    assert m.calls == [] and cr.subs == []
    assert origin_queue(repo)["reels"][1]["posted"] is False


def test_mictalk_ig_then_submit_then_fb(repo):
    m, cr, notes = FakeMeta(), FakeCR(), []
    assert runner(m, cr, notes=notes).post("mictalk") == "posted"
    assert [c[0] for c in m.calls] == ["ig", "fb"]
    assert m.calls[0][1].endswith("r2.mp4")  # oldest approved, r1 not approved
    assert cr.subs == [(CAMP, "https://www.instagram.com/reel/ABC/")]  # FB not paid -> not submitted
    e = origin_queue(repo)["reels"][1]
    assert e["posted"] and e["submitted"] and e["submitted_platforms"] == ["instagram"]
    assert e["post_url"].endswith("/ABC/") and e["fb_post_id"] == "v9" and e["posted_by"] == "vps-poster"
    assert notes and "Reel live" in notes[0][0]


def test_daily_cap_two(repo):
    m, cr = FakeMeta(), FakeCR()
    runner(m, cr).post("mictalk")
    runner(m, cr).post("mictalk")
    # third reel would exceed nothing (only r2, r3 approved) - add more and check cap
    q = origin_queue(repo)
    assert sum(1 for e in q["reels"] if e["posted"]) == 2
    from reelposter import pick
    ok = pick.posted_today(q["reels"], NOW, IST)
    assert ok == 2


def test_blocks(repo):
    from reelposter import pick
    cfg = json.load(open(os.path.join(VPS, "config.json")))
    q = cfg["queues"]["mictalk"]
    cs = {"campaigns": {"x": {"status": "paused", "match": ["camp -"]}}}
    assert pick.block_reason(reel(5), q, cfg, pick.paused_matches(cs), NOW, IST).startswith("campaign paused")
    assert "score" in pick.block_reason(reel(5, score=70), q, cfg, [], NOW, IST)
    assert pick.block_reason(reel(5, score=70, approved_by="Zohaib 2026-12-17 (owner release)"), q, cfg, [], NOW, IST) is None
    assert pick.block_reason(reel(5, not_before="2026-12-22 13:00 IST"), q, cfg, [], NOW, IST).startswith("not before")
    assert pick.block_reason(reel(5, hold=True), q, cfg, [], NOW, IST) == "hold/parked"


def test_primary_failure_counts_attempt_and_alerts(repo):
    m, cr, notes = FakeMeta(fail_ig=True), FakeCR(), []
    assert runner(m, cr, notes=notes).post("mictalk") == "failed"
    e = origin_queue(repo)["reels"][1]
    assert e["posted"] is False and e["vps_attempts"] == 1
    assert [c[0] for c in m.calls] == ["ig", "ig"]  # one retry
    assert "post nahi hua" in notes[0][0]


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


def test_fb_only_quality_reel_after_ig_cap(repo):
    """RULE 38.2: a Facebook-only quality reel (no campaign, pays nowhere) still goes out after IG hit 2/day."""
    import subprocess as sp
    q = json.loads((repo / "queue.json").read_text())
    q["reels"].append(reel(9, platforms=["facebook"], pays_on=[], campaign="none - Facebook quality post", score=72))
    (repo / "queue.json").write_text(json.dumps(q, indent=1))
    sp.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qam", "fb"], cwd=str(repo), check=True)
    sp.run(["git", "push", "-q", "origin", "HEAD:main"], cwd=str(repo), check=True)
    m, cr = FakeMeta(), FakeCR()
    for _ in range(3):
        runner(m, cr).post("mictalk")
    out = origin_queue(repo)["reels"]
    assert [e["id"] for e in out if e["posted"]] == ["r2", "r3", "r9"]
    assert [c[0] for c in m.calls] == ["ig", "fb", "ig", "fb", "fb"]  # r9 = Facebook only
    assert len(cr.subs) == 2  # only the two IG campaign posts were submitted
    # a 4th run: IG full, nothing else approved -> nothing posted
    assert runner(m, cr).post("mictalk").startswith("nothing ready")


def test_min_score_from_queue(repo):
    from reelposter import pick
    cfg = json.load(open(os.path.join(VPS, "config.json")))
    q = cfg["queues"]["mictalk"]
    cfg["_min_score"] = 72
    assert pick.block_reason(reel(5, score=72), q, cfg, [], NOW, IST) is None
    assert "score 71" in pick.block_reason(reel(5, score=71), q, cfg, [], NOW, IST)
