"""YouTube Shorts.

Default backend "zapier_rss": the VPS adds the reel to an RSS feed file in this (public) repo. One Zap
(RSS by Zapier "New Item in Feed" -> YouTube "Upload Video", public) uploads it with Zapier's verified YouTube app.
Why: Google keeps every video uploaded through the YouTube API by an unverified Cloud project PRIVATE until the
project passes Google's audit, so a home-made OAuth app cannot post public Shorts yet.
The VPS then watches the channel's public feed, finds the new video by title, and submits it on Content Rewards.

Backend "api" (after the Cloud project passes the audit): direct resumable upload with a refresh token.
"""
import datetime as dt
import re
import xml.etree.ElementTree as ET
from email.utils import format_datetime
from xml.sax.saxutils import escape

import requests

FEED_HEAD = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
<channel>
<title>{title}</title>
<link>https://github.com/MDZohaibParwez/Reels</link>
<description>Reels for the YouTube upload Zap. Written by the VPS poster, newest first.</description>
"""


def _item(e, video_url, when):
    title = e.get("yt_title") or e.get("hook") or e.get("id")
    desc = e.get("yt_description") or e.get("caption") or ""
    return (
        "<item>\n"
        f"<title>{escape(title)}</title>\n"
        f"<description>{escape(desc)}</description>\n"
        f"<link>{escape(video_url)}</link>\n"
        f"<guid isPermaLink=\"false\">{escape(e['id'])}</guid>\n"
        f"<pubDate>{format_datetime(when)}</pubDate>\n"
        f"<enclosure url=\"{escape(video_url)}\" type=\"video/mp4\" length=\"0\"/>\n"
        "</item>\n"
    )


def feed_with(existing_xml, e, video_url, when, title="Reel uploads", keep=20):
    """Return new feed XML with `e` added on top (no duplicate guid), keeping the newest `keep` items."""
    items = []
    if existing_xml:
        items = re.findall(r"<item>.*?</item>\n?", existing_xml, flags=re.S)
    items = [i for i in items if f">{escape(e['id'])}</guid>" not in i]
    items = [_item(e, video_url, when)] + items
    return FEED_HEAD.format(title=escape(title)) + "".join(i if i.endswith("\n") else i + "\n" for i in items[:keep]) + "</channel>\n</rss>\n"


def _norm(s):
    return re.sub(r"\W+", "", (s or "").lower())


def channel_videos(channel_id, session=None):
    s = session or requests
    r = s.get(f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}", timeout=30)
    r.raise_for_status()
    ns = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}
    root = ET.fromstring(r.text)
    out = []
    for en in root.findall("a:entry", ns):
        out.append({
            "id": en.findtext("yt:videoId", default="", namespaces=ns),
            "title": en.findtext("a:title", default="", namespaces=ns),
            "published": en.findtext("a:published", default="", namespaces=ns),
        })
    return out


def find_upload(videos, e):
    want = _norm(e.get("yt_title") or e.get("hook"))
    if not want:
        return None
    for v in videos:
        t = _norm(v["title"])
        if t == want or (len(want) > 12 and (want[:40] in t or t[:40] in want)):
            return f"https://www.youtube.com/shorts/{v['id']}"
    return None


# ---- optional direct API backend ---------------------------------------------------------------
def access_token(client_id, client_secret, refresh_token, session=None):
    s = session or requests
    r = s.post("https://oauth2.googleapis.com/token", data={
        "client_id": client_id, "client_secret": client_secret,
        "refresh_token": refresh_token, "grant_type": "refresh_token"}, timeout=30)
    r.raise_for_status()
    return r.json()["access_token"]


def api_upload(token, video_url, title, description, session=None):
    s = session or requests
    data = s.get(video_url, timeout=300).content
    meta = {"snippet": {"title": title[:100], "description": description[:4900], "categoryId": "20"},
            "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False}}
    r = s.post("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
               json=meta, headers={"Authorization": f"Bearer {token}", "X-Upload-Content-Type": "video/mp4",
                                   "X-Upload-Content-Length": str(len(data))}, timeout=60)
    r.raise_for_status()
    up = s.put(r.headers["Location"], data=data, headers={"Content-Type": "video/mp4"}, timeout=600)
    up.raise_for_status()
    j = up.json()
    if j.get("status", {}).get("privacyStatus") != "public":
        raise RuntimeError("YouTube kept the upload private (Cloud project not audited) - switch back to zapier_rss")
    return f"https://www.youtube.com/shorts/{j['id']}"


def now():
    return dt.datetime.now(dt.timezone.utc)
