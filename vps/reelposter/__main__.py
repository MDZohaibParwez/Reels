"""reelposter <command>

  setup            one-time: Gmail app password, Meta Page tokens, YouTube channel id
  test             no posting: shows what each queue would post now + checks every login
  post-mictalk-facebook   Facebook line: next approved reel by "order" (every slot)
  post-mictalk-instagram  Instagram line: next approved reel by "ig_order", then Content Rewards submit
  post-gaming      post the next approved gaming reel (YouTube via Zapier RSS + Facebook)
  ytwatch          find new YouTube uploads, save the link, submit on Content Rewards
  health           daily check + Instagram views into queue.json + vps/status/health.json
  cr-login         log in to Content Rewards once (saves the browser session)
  live on|off|status   posting switch on this VPS (off = dry run, nothing is published)
"""
import sys

from .util import is_live, load_secrets, log, state_path


def main(argv):
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(__doc__)
        return 0
    cmd = argv[0]
    if cmd == "setup":
        from .setup import run
        run()
        return 0
    if cmd == "live":
        sub = argv[1] if len(argv) > 1 else "status"
        p = state_path("LIVE")
        if sub == "on":
            open(p, "w").write("on\n")
        elif sub == "off":
            import os
            if os.path.exists(p):
                os.remove(p)
        print("LIVE (posting ON)" if is_live() else "DRY RUN (posting OFF)")
        return 0
    if cmd == "cr-login":
        from .cr import ContentRewards
        from .util import config
        with ContentRewards(config(), load_secrets()) as cr:
            cr.login()
        print("Content Rewards login OK")
        return 0

    from .runner import Runner
    r = Runner()
    try:
        if cmd.startswith("post-"):
            name = cmd[5:]
            if "-" in name:  # post-mictalk-facebook / post-mictalk-instagram (RULE 42 lanes)
                qname, lane = name.split("-", 1)
                print(r.post_lane(qname, lane))
            else:
                print(r.post(name))
        elif cmd == "ytwatch":
            print(r.ytwatch())
        elif cmd == "health":
            rep = r.health()
            print("\n".join(rep["problems"]) or "sab theek")
        elif cmd == "test":
            return test(r)
        else:
            print(__doc__)
            return 2
    except Exception as ex:
        log("FAILED", cmd, ex)
        try:
            r.notifier(f"{cmd} fail hua", f"{cmd}: {str(ex)[:500]}")
        except Exception:
            pass
        return 1
    return 0


def test(r):
    """Dry run of both queues + logins, nothing published, nothing committed."""
    from . import gitq, pick
    r.load()
    print("Mode:", "LIVE" if is_live() else "DRY RUN", "| config paused:", r.cfg.get("paused"))
    cs = r.campaign_status()
    for qname, q in r.cfg["queues"].items():
        data = gitq.load(q["file"])
        if isinstance(data, dict) and data.get("min_score"):
            r.cfg["_min_score"] = data["min_score"]
        if q.get("lanes"):
            for lane in q["lanes"]:
                c, why = pick.lane_queue(gitq.entries(data), lane, q, r.now(), r.zone)
                print(f"[{qname}/{lane}] next: {c[0]['id'] if c else '-'} ({why})")
        else:
            e, why = pick.choose(gitq.entries(data), q, r.cfg, cs, r.now(), r.zone)
            print(f"[{qname}] next: {e['id'] if e else '-'} ({why}) -> {', '.join(pick.platforms(e, q)) if e else ''}")
        pid = q.get("fb_page_id")
        try:
            me = r.meta.whoami(r.page_token(pid))
            print(f"[{qname}] Facebook page token OK: {me.get('name')}")
            if q.get("ig_user_id"):
                ig = r.meta.get(q["ig_user_id"], r.page_token(pid), fields="username")
                print(f"[{qname}] Instagram OK: @{ig.get('username')}")
        except Exception as ex:
            print(f"[{qname}] Meta token PROBLEM: {str(ex)[:150]}")
    if r.sec.get("GMAIL_APP_PASSWORD"):
        try:
            from .cr import imap_ok
            imap_ok(r.sec["GMAIL_ADDRESS"], r.sec["GMAIL_APP_PASSWORD"])
            print("Gmail OK")
        except Exception as ex:
            print("Gmail PROBLEM:", str(ex)[:100])
    else:
        print("Gmail app password missing")
    print("YouTube channel id:", "set" if r.sec.get("YT_CHANNEL_ID") else "MISSING")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
