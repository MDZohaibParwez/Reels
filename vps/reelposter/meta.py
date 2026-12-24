"""Instagram Reels + Facebook Page video posting through Meta's Graph API (own Page tokens, no Zapier)."""
import time

import requests

GRAPH = "https://graph.facebook.com"
GRAPH_VIDEO = "https://graph-video.facebook.com"


class MetaError(RuntimeError):
    pass


class Meta:
    def __init__(self, version="v23.0", session=None, sleep=time.sleep):
        self.v = version
        self.s = session or requests.Session()
        self.sleep = sleep

    def _call(self, method, url, token, **params):
        params["access_token"] = token
        r = self.s.request(method, url, data=params if method == "POST" else None,
                           params=params if method != "POST" else None, timeout=120)
        try:
            j = r.json()
        except ValueError:
            raise MetaError(f"HTTP {r.status_code} non-JSON from Meta")
        if r.status_code >= 400 or "error" in j:
            err = j.get("error", {})
            raise MetaError(f"Meta error {err.get('code')}/{err.get('error_subcode')}: {err.get('message', r.status_code)}")
        return j

    def get(self, path, token, **p):
        return self._call("GET", f"{GRAPH}/{self.v}/{path}", token, **p)

    def post(self, path, token, base=GRAPH, **p):
        return self._call("POST", f"{base}/{self.v}/{path}", token, **p)

    # ---- token setup -------------------------------------------------------------------------
    def long_lived_user_token(self, app_id, app_secret, short_token):
        j = self._call("GET", f"{GRAPH}/{self.v}/oauth/access_token", short_token,
                       grant_type="fb_exchange_token", client_id=app_id, client_secret=app_secret,
                       fb_exchange_token=short_token)
        return j["access_token"]

    def pages(self, user_token):
        j = self.get("me/accounts", user_token, fields="id,name,access_token,instagram_business_account", limit=100)
        return j.get("data", [])

    # ---- Instagram -----------------------------------------------------------------------------
    def ig_recent(self, ig_user, token, limit=10):
        j = self.get(f"{ig_user}/media", token, fields="id,caption,permalink,timestamp", limit=limit)
        return j.get("data", [])

    def ig_find_existing(self, ig_user, token, caption):
        """Guard against double posts: same caption already on the account (a run that died after publish)."""
        head = (caption or "").strip()[:80]
        for m in self.ig_recent(ig_user, token):
            if head and (m.get("caption") or "").strip()[:80] == head:
                return m
        return None

    def ig_post_reel(self, ig_user, token, video_url, caption, max_wait_s=600):
        c = self.post(f"{ig_user}/media", token, media_type="REELS", video_url=video_url,
                      caption=caption, share_to_feed="true")
        cid = c["id"]
        waited = 0
        while True:
            st = self.get(cid, token, fields="status_code,status")
            code = st.get("status_code")
            if code == "FINISHED":
                break
            if code in ("ERROR", "EXPIRED"):
                raise MetaError(f"Instagram processing {code}: {st.get('status')}")
            if waited >= max_wait_s:
                raise MetaError("Instagram processing took more than 10 min")
            self.sleep(15)
            waited += 15
        pub = self.post(f"{ig_user}/media_publish", token, creation_id=cid)
        mid = pub["id"]
        perm = self.get(mid, token, fields="permalink").get("permalink")
        return {"ig_media_id": mid, "post_url": perm}

    def ig_insights(self, media_id, token, metrics=("views", "reach")):
        j = self.get(f"{media_id}/insights", token, metric=",".join(metrics))
        out = {}
        for d in j.get("data", []):
            vals = d.get("values") or [{}]
            out[d.get("name")] = vals[0].get("value")
        return out

    # ---- Facebook Page -------------------------------------------------------------------------
    def fb_post_video(self, page_id, token, video_url, description):
        j = self.post(f"{page_id}/videos", token, base=GRAPH_VIDEO, file_url=video_url, description=description)
        vid = j["id"]
        return {"fb_post_id": vid, "fb_post_url": f"https://www.facebook.com/{vid}",
                "fb_reel_url": f"https://www.facebook.com/reel/{vid}"}

    def fb_video_views(self, video_id, token):
        j = self.get(f"{video_id}/video_insights", token, metric="total_video_views")
        for d in j.get("data", []):
            vals = d.get("values") or [{}]
            return vals[0].get("value")
        return None

    def whoami(self, token):
        return self.get("me", token, fields="id,name")
