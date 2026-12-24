"""Interactive one-time setup on the VPS. Secrets are typed here by the owner and saved only to
/secrets/secrets.env (chmod 600). Nothing secret is printed, logged or committed."""
import getpass

from .meta import Meta
from .util import config, load_secrets, save_secrets

PERMS = ("instagram_basic, instagram_content_publish, instagram_manage_insights, pages_show_list, "
         "pages_read_engagement, pages_manage_posts, business_management, read_insights")


def ask(label, default=""):
    v = input(f"{label}{' [' + default + ']' if default else ''}: ").strip()
    return v or default


def secret(label, have):
    v = getpass.getpass(f"{label}{' (Enter = purana hi rakho)' if have else ''}: ").strip()
    return v


def run():
    cfg = config()
    sec = load_secrets()
    print("\n=== Reel poster setup (har step Enter se skip ho sakta hai) ===\n")

    # 1. Gmail (Content Rewards code + alerts)
    print("1) GMAIL - Content Rewards ka login code padhne aur tumhe alert bhejne ke liye.")
    print("   Google Account > Security > 2-Step Verification ON > 'App passwords' > naya banao (naam: reel vps).")
    sec["GMAIL_ADDRESS"] = ask("   Gmail address", sec.get("GMAIL_ADDRESS", ""))
    v = secret("   App password (16 letters)", sec.get("GMAIL_APP_PASSWORD"))
    if v:
        sec["GMAIL_APP_PASSWORD"] = v.replace(" ", "")
    sec["CR_EMAIL"] = ask("   Content Rewards login email", sec.get("CR_EMAIL") or sec.get("GMAIL_ADDRESS", ""))
    if sec.get("GMAIL_APP_PASSWORD"):
        try:
            from .cr import imap_ok
            imap_ok(sec["GMAIL_ADDRESS"], sec["GMAIL_APP_PASSWORD"])
            print("   OK - Gmail login chal gaya.")
        except Exception as ex:
            print("   GALAT - Gmail login fail:", str(ex)[:100])

    # 2. Meta
    print("\n2) META (Instagram + Facebook Pages). developers.facebook.com pe apna app (type Business) hona chahiye,")
    print("   Live mode mein. Graph API Explorer mein app chuno, ye permissions do aur 'Generate Access Token':")
    print("   " + PERMS)
    if ask("   Meta setup abhi karna hai? (haan/nahi)", "haan").lower().startswith("h"):
        app_id = ask("   App ID", sec.get("META_APP_ID", ""))
        app_secret = secret("   App secret", sec.get("META_APP_SECRET")) or sec.get("META_APP_SECRET", "")
        short = secret("   Graph API Explorer wala User token", False)
        if app_id and app_secret and short:
            m = Meta(cfg.get("graph_version", "v23.0"))
            try:
                long_tok = m.long_lived_user_token(app_id, app_secret, short)
                pages = m.pages(long_tok)
                want = {q["fb_page_id"] for q in cfg["queues"].values() if q.get("fb_page_id")}
                for pg in pages:
                    mark = "  <- chahiye" if pg["id"] in want else ""
                    print(f"   mila: {pg['name']} ({pg['id']}){mark}")
                    if pg["id"] in want:
                        sec[f"PAGE_TOKEN_{pg['id']}"] = pg["access_token"]
                missing = want - {pg["id"] for pg in pages}
                if missing:
                    print("   YE PAGE NAHI MILE:", ", ".join(missing), "- token banate waqt in pages ko tick karo.")
                sec["META_APP_ID"], sec["META_APP_SECRET"] = app_id, app_secret
                print("   OK - Page tokens save (ye expire nahi hote jab tak password/app nahi badalta).")
            except Exception as ex:
                print("   GALAT -", str(ex)[:200])

    # 3. YouTube
    print("\n3) YOUTUBE (gaming Shorts). Upload Zapier ka ek Zap karega (RSS feed -> YouTube), VPS sirf video dhoondhta hai.")
    sec["YT_CHANNEL_ID"] = ask("   Scopedmoments.14 ka channel ID (UC se shuru, YouTube Studio > Settings > Channel > Advanced)",
                               sec.get("YT_CHANNEL_ID", ""))

    save_secrets({k: v for k, v in sec.items() if v})
    print("\nSave ho gaya: /opt/reelposter/secrets/secrets.env (sirf root padh sakta hai).")
    print("Ab check: reelposter test\n")
