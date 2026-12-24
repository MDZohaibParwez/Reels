"""The jobs the VPS timers run: post <queue>, ytwatch, health. No Claude anywhere in here."""
import datetime as dt
import json
import os
import shutil

from . import gitq, notify, pick, youtube
from .meta import Meta, MetaError
from .util import (REPO, config, is_live, iso, load_secrets, load_state, log, now_utc, parse_time,
                   save_state, tz)

MAX_ATTEMPTS = 3


def _merge_list(new):
    return lambda old: sorted(set((old or []) + new))


class Runner:
    """Dependencies are injectable so tests can run the whole flow with fakes."""

    def __init__(self, meta=None, cr_factory=None, notifier=None, now=None, secrets=None, live=None):
        self.cfg = None
        self.sec = secrets if secrets is not None else load_secrets()
        self.meta = meta
        self.cr_factory = cr_factory
        self.notifier = notifier or (lambda subj, body: notify.send(self.sec, subj, body))
        self._now = now
        self._live = live
        self._cr = None

    # ---- helpers ---------------------------------------------------------------------------------
    def now(self):
        return self._now() if self._now else now_utc()

    def live(self):
        return is_live() if self._live is None else self._live

    def load(self):
        gitq.sync(os.environ.get("REELPOSTER_BRANCH", "main"))
        self.cfg = config()
        self.branch = self.cfg.get("git_branch", "main")
        self.zone = tz(self.cfg)
        if self.meta is None:
            self.meta = Meta(self.cfg.get("graph_version", "v23.0"))

    def campaign_status(self):
        p = os.path.join(REPO, "campaign_status.json")
        return json.load(open(p)) if os.path.exists(p) else {}

    def page_token(self, page_id):
        t = self.sec.get(f"PAGE_TOKEN_{page_id}")
        if not t:
            raise MetaError(f"no Page token for {page_id} - run: reelposter setup")
        return t

    def cr(self):
        if self._cr is None:
            if self.cr_factory:
                self._cr = self.cr_factory()
            else:
                from .cr import ContentRewards
                self._cr = ContentRewards(self.cfg, self.sec).__enter__()
        return self._cr

    def close(self):
        if self._cr is not None and hasattr(self._cr, "__exit__"):
            try:
                self._cr.__exit__(None, None, None)
            except Exception:
                pass

    def submit(self, rel, e, platform, link, campaign, problems):
        """Content Rewards submit right after posting (30-min window). Records the outcome in the queue."""
        try:
            self.cr().submit(campaign, link)
            gitq.update_entry(rel, e["id"], {
                "submitted": True, "submitted_platforms": _merge_list([platform]), "submitted_at": iso(self.now()),
                "submitted_by": "vps-poster"}, f"vps: {e['id']} submitted on Content Rewards ({platform})", self.branch)
            return True
        except Exception as ex:
            problems.append(f"Content Rewards submit ({platform}) fail: {str(ex)[:160]}")
            gitq.update_entry(rel, e["id"], {f"submit_error_{platform}": f"{iso(self.now())} {str(ex)[:200]}"},
                              f"vps: {e['id']} submit failed ({platform})", self.branch)
            return False

    # ---- post ------------------------------------------------------------------------------------
    def post(self, qname):
        self.load()
        st = load_state("runs.json")
        try:
            return self._post(qname, st)
        finally:
            save_state("runs.json", st)
            self.close()

    def _post(self, qname, st):
        cfg = self.cfg
        if cfg.get("paused"):
            st[qname] = {"at": iso(self.now()), "result": "paused in vps/config.json"}
            log(qname, "paused in config")
            return "paused"
        q = cfg["queues"][qname]
        rel = q["file"]
        data = gitq.load(rel)
        ents = gitq.entries(data)
        if isinstance(data, dict) and data.get("min_score"):
            cfg["_min_score"] = data["min_score"]
        ents_ok = [x for x in ents if int(x.get("vps_attempts", 0)) < MAX_ATTEMPTS]
        e, why = pick.choose(ents_ok, q, cfg, self.campaign_status(), self.now(), self.zone)
        st[qname] = {"at": iso(self.now()), "result": why, "id": e.get("id") if e else None}
        if not e:
            log(qname, why)
            return why
        plats = pick.platforms(e, q)
        if not self.live():
            st[qname]["result"] = f"DRY RUN: would post {e['id']} to {', '.join(plats)}"
            log(qname, st[qname]["result"])
            return "dry-run"

        pays = pick.pays_on(e, q)
        campaign = pick.campaign_url(e)
        auto_submit = data.get("auto_submit", True) if isinstance(data, dict) else True
        problems, done = [], []
        posted = False
        for i, plat in enumerate(plats):
            primary = i == 0
            try:
                fields, link = self._publish(qname, q, rel, e, plat)
            except Exception as ex:
                msg = f"{plat} post fail: {str(ex)[:200]}"
                problems.append(msg)
                log(qname, e["id"], msg)
                if primary:
                    gitq.update_entry(rel, e["id"], {
                        "vps_attempts": lambda old: int(old or 0) + 1, "vps_error": f"{iso(self.now())} {msg}"},
                        f"vps: {e['id']} {plat} failed", self.branch)
                    self.notifier(f"{e['id']} post nahi hua",
                                  f"Reel: {e['id']}\n{msg}\nAgle slot mein phir try hoga (max {MAX_ATTEMPTS} baar).")
                    st[qname]["result"] = msg
                    return "failed"
                continue
            if not posted:
                fields.update({"posted": True, "posted_at": iso(self.now()), "posted_by": "vps-poster",
                               "posted_on": self.now().astimezone(self.zone).strftime("%Y-%m-%d")})
                posted = True
            extra = fields.pop("_extra_files", None)
            gitq.update_entry(rel, e["id"], fields, f"vps: {e['id']} posted on {plat}", self.branch, extra_files=extra)
            done.append(f"{plat}: {link}")
            if link and plat in pays and campaign and auto_submit and not link.startswith("(requested"):
                sub_link = fields.get("fb_reel_url") or link
                if self.submit(rel, e, plat, sub_link, campaign, problems):
                    done.append(f"Content Rewards ({plat}) submitted")
        body = f"Reel: {e['id']}\n" + "\n".join(done)
        if problems:
            body += "\n\nDikkat:\n" + "\n".join(problems)
        self.notifier(("Reel live" if not problems else "Reel live, par dikkat") + f": {e.get('hook') or e['id']}"[:90], body)
        st[qname]["result"] = "posted" + (" with problems" if problems else "")
        return "posted"

    # ---- RULE 42 lanes ---------------------------------------------------------------------------
    def post_lane(self, qname, lane):
        self.load()
        st = load_state("runs.json")
        key = f"{qname}-{lane}"
        try:
            return self._post_lane(qname, lane, key, st)
        finally:
            save_state("runs.json", st)
            self.close()

    def _post_lane(self, qname, lane, key, st):
        cfg = self.cfg
        if cfg.get("paused"):
            st[key] = {"at": iso(self.now()), "result": "paused in vps/config.json"}
            return "paused"
        q = cfg["queues"][qname]
        lcfg = q["lanes"][lane]
        rel = q["file"]
        data = gitq.load(rel)
        ents = [x for x in gitq.entries(data) if int(x.get(f"vps_attempts_{lane}", 0)) < MAX_ATTEMPTS]
        cands, why = pick.lane_queue(ents, lane, q, self.now(), self.zone)
        st[key] = {"at": iso(self.now()), "result": why, "line_left": len(cands)}
        if not cands:
            log(key, why)
            return why
        if not self.live():
            st[key]["result"] = f"DRY RUN: would post {cands[0]['id']} on {lane} ({why})"
            log(key, st[key]["result"])
            return "dry-run"
        auto_submit = data.get("auto_submit", True) if isinstance(data, dict) else True
        tries = cands[:2] if lane == "facebook" else cands[:1]  # FB: never leave the slot empty (RULE 42)
        problems = []
        for e in tries:
            if lane == "facebook" and (e.get("fb_video_id") or e.get("fb_post_url") or e.get("fb_post_id")):
                gitq.update_entry(rel, e["id"], {"fb_done": True}, f"vps: {e['id']} was already on Facebook", self.branch)
                log(key, e["id"], "already on Facebook, marked fb_done")
                continue
            try:
                fields, link = self._publish(qname, q, rel, e, lane)
            except Exception as ex:
                msg = f"{lane} post fail: {str(ex)[:200]}"
                problems.append(f"{e['id']}: {msg}")
                err_field = "fb_error" if lane == "facebook" else "ig_error"
                gitq.update_entry(rel, e["id"], {
                    f"vps_attempts_{lane}": lambda old: int(old or 0) + 1, err_field: f"{iso(self.now())} {msg}"},
                    f"vps: {e['id']} {lane} failed", self.branch)
                log(key, e["id"], msg)
                continue
            now_ist = self.now().astimezone(self.zone).strftime("%Y-%m-%d %H:%M IST")
            if lane == "facebook":
                fields.update({"fb_done": True, "fb_video_id": fields.get("fb_post_id"), "fb_posted_at": now_ist})
            else:
                fields.update({"ig_done": True, "posted_at": iso(self.now()), "ig_posted_at": now_ist})
            other = "instagram" if lane == "facebook" else "facebook"
            plats = pick.platforms(e, q)
            if other not in plats or e.get("ig_done" if other == "instagram" else "fb_done") is True:
                fields["posted"] = True
                fields.setdefault("posted_at", e.get("posted_at") or iso(self.now()))
            fields["posted_by"] = "vps-poster"
            gitq.update_entry(rel, e["id"], fields, f"vps: {e['id']} posted on {lane}", self.branch)
            done = [f"{lane}: {link}"]
            campaign = pick.campaign_url(e)
            if lane == "instagram" and campaign and auto_submit:
                if self.submit(rel, e, "instagram", link, campaign, problems):
                    done.append("Content Rewards submitted")
            st[key].update({"result": "posted", "id": e["id"]})
            if problems:
                self.notifier(f"{lane}: reel gayi, par dikkat", "\n".join(done + [""] + problems))
            elif cfg.get("notify_success"):
                self.notifier(f"{lane} reel live: {e.get('hook') or e['id']}"[:90], "\n".join(done))
            return "posted"
        if problems:
            self.notifier(f"{lane} slot khaali gaya", "\n".join(problems))
            st[key]["result"] = "failed: " + "; ".join(problems)[:300]
            return "failed"
        return "nothing posted"

    def _publish(self, qname, q, rel, e, plat):
        url = e["url"]
        caption = e.get("caption", "")
        if plat == "instagram":
            tok = self.page_token(q["fb_page_id"])
            got = self.meta.ig_find_existing(q["ig_user_id"], tok, caption)
            if got:
                log(e["id"], "already on Instagram, not posting again", got.get("permalink"))
                res = {"ig_media_id": got["id"], "post_url": got.get("permalink")}
            else:
                try:
                    res = self.meta.ig_post_reel(q["ig_user_id"], tok, url, caption)
                except MetaError as ex:
                    log("instagram retry once:", ex)
                    res = self.meta.ig_post_reel(q["ig_user_id"], tok, url, caption)
            return res, res["post_url"]
        if plat == "facebook":
            tok = self.page_token(q["fb_page_id"])
            res = self.meta.fb_post_video(q["fb_page_id"], tok, url, e.get("caption_fb") or caption)
            return res, res["fb_post_url"]
        if plat == "youtube":
            backend = self.cfg.get("youtube", {}).get("backend", "zapier_rss")
            if backend == "api":
                tok = youtube.access_token(self.sec["YT_CLIENT_ID"], self.sec["YT_CLIENT_SECRET"], self.sec["YT_REFRESH_TOKEN"])
                link = youtube.api_upload(tok, url, e.get("yt_title") or e.get("hook") or e["id"],
                                          e.get("yt_description") or caption)
                return {"yt_url": link, "yt_status": "live"}, link
            frel = q["youtube_feed"]
            p = os.path.join(REPO, frel)
            old = open(p).read() if os.path.exists(p) else ""
            xml = youtube.feed_with(old, e, url, self.now(), title=f"{qname} YouTube uploads")
            return ({"yt_requested_at": iso(self.now()), "yt_status": "requested", "_extra_files": {frel: xml}},
                    "(requested via Zapier RSS)")
        raise ValueError(f"unknown platform {plat}")

    # ---- ytwatch ---------------------------------------------------------------------------------
    def ytwatch(self):
        self.load()
        try:
            return self._ytwatch()
        finally:
            self.close()

    def _ytwatch(self):
        chan = self.sec.get("YT_CHANNEL_ID")
        ycfg = self.cfg.get("youtube", {})
        found = 0
        for qname, q in self.cfg["queues"].items():
            if "youtube" not in q.get("platforms", []):
                continue
            rel = q["file"]
            data = gitq.load(rel)
            pending = []
            for e in gitq.entries(data):
                t = parse_time(e.get("yt_requested_at"), self.zone)
                if t and not e.get("yt_url"):
                    age = (self.now() - t).total_seconds() / 60
                    if age <= ycfg.get("watch_minutes", 240):
                        pending.append((e, age))
            if not pending:
                continue
            if not chan:
                log("ytwatch: YT_CHANNEL_ID missing")
                return "no channel id"
            vids = youtube.channel_videos(chan)
            for e, age in pending:
                link = youtube.find_upload(vids, e)
                if link:
                    found += 1
                    gitq.update_entry(rel, e["id"], {"yt_url": link, "yt_status": "live"},
                                      f"vps: {e['id']} live on YouTube", self.branch)
                    problems = []
                    campaign = pick.campaign_url(e)
                    if campaign and "youtube" in pick.pays_on(e, q):
                        self.submit(rel, e, "youtube", link, campaign, problems)
                    self.notifier(f"YouTube Short live: {e.get('yt_title') or e['id']}"[:90],
                                  f"{link}\n" + ("\n".join(problems) if problems else "Content Rewards: done/skip"))
                elif age > ycfg.get("alert_after_minutes", 60) and not e.get("yt_alerted"):
                    gitq.update_entry(rel, e["id"], {"yt_alerted": True}, f"vps: {e['id']} YouTube late", self.branch)
                    self.notifier(f"YouTube upload late: {e['id']}",
                                  "Zapier ne 1 ghante mein YouTube pe upload nahi kiya. Zapier mein 'Reel feed -> YouTube' Zap on hai ya nahi, check karo.")
        return f"found {found}"

    # ---- health ----------------------------------------------------------------------------------
    def health(self):
        self.load()
        cfg, zone, now = self.cfg, self.zone, self.now()
        rep = {"checked_at": iso(now), "live": self.live(), "paused": bool(cfg.get("paused")), "problems": [], "queues": {}}
        p = rep["problems"]
        # tokens
        for qname, q in cfg["queues"].items():
            pid = q.get("fb_page_id")
            if not pid:
                continue
            try:
                tok = self.page_token(pid)
                me = self.meta.whoami(tok)
                rep.setdefault("pages", {})[pid] = me.get("name")
                if q.get("ig_user_id"):
                    ig = self.meta.get(q["ig_user_id"], tok, fields="username,followers_count")
                    rep.setdefault("instagram", {})[ig.get("username")] = ig.get("followers_count")
            except Exception as ex:
                p.append(f"Meta token ({qname}) kaam nahi kar raha: {str(ex)[:120]}")
        if self.sec.get("GMAIL_APP_PASSWORD"):
            try:
                from .cr import imap_ok
                imap_ok(self.sec["GMAIL_ADDRESS"], self.sec["GMAIL_APP_PASSWORD"])
            except Exception as ex:
                p.append(f"Gmail app password kaam nahi kar raha: {str(ex)[:80]}")
        else:
            p.append("Gmail app password set nahi hai (Content Rewards code + alerts band)")
        free = shutil.disk_usage("/").free / 1e9
        rep["disk_free_gb"] = round(free, 1)
        if free < 3:
            p.append(f"VPS disk sirf {free:.1f} GB khali")
        # queues + insights
        cs = self.campaign_status()
        for qname, q in cfg["queues"].items():
            data = gitq.load(q["file"])
            ents = gitq.entries(data)
            if isinstance(data, dict) and data.get("min_score"):
                cfg["_min_score"] = data["min_score"]
            paused = pick.paused_matches(cs)
            if q.get("lanes"):
                lines = {lane: [x["id"] for x in pick.lane_queue(ents, lane, dict(q, lanes={lane: dict(lc, cap=99)}),
                                                                  now + dt.timedelta(days=1), zone)[0]]
                         for lane, lc in q["lanes"].items()}
                ready = sorted({i for v in lines.values() for i in v})
                if len(lines.get("facebook", [])) < q["lanes"].get("facebook", {}).get("cap", 6):
                    p.append(f"{qname}: Facebook line mein sirf {len(lines.get('facebook', []))} reels bachi (roz 6 chahiye)")
            else:
                lines = None
                ready = [e["id"] for e in ents if e.get("approved") is True and e.get("posted") is not True
                         and pick.block_reason(e, q, cfg, paused, now + dt.timedelta(days=1), zone) is None]
            stuck = [e["id"] for e in ents if e.get("posted") is not True and any(
                int(e.get(k, 0)) >= MAX_ATTEMPTS for k in ("vps_attempts", "vps_attempts_facebook", "vps_attempts_instagram"))]
            recent = [e for e in ents if e.get("posted") is True and (parse_time(e.get("posted_at"), zone) or now - dt.timedelta(days=99)) > now - dt.timedelta(days=2)]
            unsub = [e["id"] for e in recent if not e.get("submitted") and pick.campaign_url(e)]
            yesterday = (now.astimezone(zone) - dt.timedelta(days=1)).date()
            rep["queues"][qname] = {
                "ready_to_post": ready, "stuck": stuck, "posted_last_48h": [e["id"] for e in recent],
                "posted_not_submitted": unsub,
                "posted_yesterday": sum(1 for e in ents if (parse_time(e.get("posted_at"), zone) or now).astimezone(zone).date() == yesterday and e.get("posted") is True),
                "lines": lines,
                "last_run": {k: v for k, v in load_state("runs.json").items() if k.startswith(qname)}}
            if not ready:
                p.append(f"{qname}: aaj post karne layak koi approved reel nahi")
            if stuck:
                p.append(f"{qname}: {len(stuck)} reel 3 baar fail hui: {', '.join(stuck)}")
            changes = {}
            if q.get("ig_user_id"):
                try:
                    tok = self.page_token(q["fb_page_id"])
                    for e in ents:
                        t = parse_time(e.get("posted_at"), zone)
                        if e.get("ig_media_id") and t and t > now - dt.timedelta(days=7):
                            ins = self.meta.ig_insights(e["ig_media_id"], tok)
                            changes[e["id"]] = {"views": ins.get("views"), "reach": ins.get("reach"),
                                                "views_checked_at": iso(now), "views_source": "graph-api (vps)"}
                except Exception as ex:
                    p.append(f"Instagram insights nahi mile: {str(ex)[:100]}")
            if q.get("fb_page_id"):  # Facebook views = the 1M target (RULE 42)
                try:
                    tok = self.page_token(q["fb_page_id"])
                    for e in ents:
                        vid = e.get("fb_video_id") or e.get("fb_post_id")
                        t = parse_time(e.get("fb_posted_at") or e.get("posted_at"), zone)
                        if vid and t and t > now - dt.timedelta(days=7):
                            v = self.meta.fb_video_views(vid, tok)
                            changes.setdefault(e["id"], {}).update({"fb_views": v, "fb_views_checked_at": iso(now)})
                except Exception as ex:
                    p.append(f"Facebook views nahi mile: {str(ex)[:100]}")
            if changes:
                gitq.update_many(q["file"], changes, f"vps: insights for {len(changes)} {qname} reels", self.branch)
        gitq.write_file("vps/status/health.json", json.dumps(rep, indent=1, ensure_ascii=False) + "\n",
                        "vps: daily health", self.branch)
        save_state("health.json", rep)
        if p and self.live():
            self.notifier("Health check: dhyan do", "\n".join("- " + x for x in p))
        log("health:", len(p), "problems")
        return rep
