# VPS reel poster (Claude ke bina posting)

Approved reels ab tumhare Hostinger VPS se post hote hain. Claude ki usage khatam ho jaye tab bhi posting chalti rahegi.

## Kya karta hai
| Kaam | Kab (IST) | Kaise |
|---|---|---|
| mictalkclips reel: Instagram -> turant Content Rewards submit -> Facebook | 09:00, 13:00, 18:00, 21:00 (Instagram din mein max 2) | Meta Graph API, apne Page token se |
| Facebook-only quality reel (`"platforms": ["facebook"]`, campaign nahi) | inhi slots mein, din mein max 4, taaki Facebook kabhi na ruke | Meta Graph API |
| Gaming reel: YouTube Short + Facebook (scoped moments.14) | 18:30 (din mein max 1) | YouTube: Zapier Zap (RSS -> YouTube), Facebook: Graph API |
| YouTube pe video aaya? link save + Content Rewards submit | har 5 min | YouTube ka public feed |
| Health check + Instagram views queue.json mein | 07:15 | `vps/status/health.json` (Content Dept Head yahi padhta hai) |

Rules jo poster khud follow karta hai: sirf `approved: true`, `posted: false`; `hold` / `parked` / `not_before` maante hai; paused campaign (campaign_status.json) skip; score < queue.json ka "min_score" (abhi 72) tabhi chalega jab owner ne release kiya ho; ek reel 3 baar fail ho to ruk jaata hai aur email aata hai; Instagram pe same caption pehle se ho to dobara post nahi karta.

## Kyun YouTube Zapier se?
Google naye (unverified) Cloud project se API upload hone wali har video ko **private** rakhta hai jab tak project ka audit pass na ho. Zapier ka YouTube app verified hai, isliye upload public hota hai. VPS sirf feed file likhta hai, Zap upload karta hai (1 Zapier task per video). Audit pass ho jaye to `config.json` mein `"youtube": {"backend": "api"}` karke direct upload chalu ho sakta hai.

## Install (ek baar, VPS pe root terminal mein)
```
curl -fsSL https://raw.githubusercontent.com/MDZohaibParwez/Reels/main/vps/install.sh -o /root/reelposter-install.sh && bash /root/reelposter-install.sh
```
Script ye sab poochhega (sab tum khud type karoge, chat mein kabhi mat bhejna):
1. **GitHub deploy key**: script ek key dikhayega -> https://github.com/MDZohaibParwez/Reels/settings/keys/new pe paste, "Allow write access" tick.
2. **Gmail app password**: Google Account > Security > 2-Step Verification ON > App passwords > naya banao. Isse Content Rewards ka login code padha jata hai aur tumhe alert email aata hai.
3. **Meta token** (Instagram + dono Facebook pages):
   - developers.facebook.com > My Apps > Create App > type **Business**.
   - App settings > Basic: Privacy Policy URL bharo, phir App Mode **Live** karo (Development mode mein Facebook posts sirf tumhe dikhte hain).
   - Graph API Explorer > apna app chuno > User Token > ye permissions: `instagram_basic, instagram_content_publish, instagram_manage_insights, pages_show_list, pages_read_engagement, pages_manage_posts, business_management` > Generate > dono pages (mictalkclips, scoped moments.14) aur mictalkclips Instagram tick karo.
   - App ID, App secret aur ye token setup mein paste karo. Script khud kabhi expire na hone wale Page tokens bana lega.
4. **YouTube channel ID** (Scopedmoments.14): YouTube Studio > Settings > Channel > Advanced settings.

Install ke baad sab **DRY RUN** mein hai: kuch post nahi hoga, sirf log mein likhega kya post karta.

## Chalu karna
1. Claude wala "Clip machine – reel posting slots" routine band karo (warna double post ka risk).
2. `reelposter cr-login` (Content Rewards login ek baar test)
3. `reelposter test` (sab hara hona chahiye)
4. `reelposter live on`

## Zapier Zap (gaming YouTube ke liye, ek baar)
- Trigger: **RSS by Zapier -> New Item in Feed**, Feed URL: `https://raw.githubusercontent.com/MDZohaibParwez/Reels/main/vps/feeds/gaming_youtube.xml`
- Action: **YouTube -> Upload Video**, channel Scopedmoments.14, Video = Item Enclosure URL, Title = Item Title, Description = Item Description, Privacy = Public.

## Roz ke commands
- `reelposter logs` - aakhri 60 lines
- `reelposter live off` - posting turant band (emergency)
- `reelposter test` - abhi kya post hoga, logins theek hain ya nahi
- `reelposter update` - naya code lo (GitHub main se)
- Poore VPS ke liye pause: `vps/config.json` mein `"paused": true` (Content Dept Head bhi kar sakta hai)

## Files
`reelposter/` code (runner.py jobs, meta.py Instagram/Facebook, cr.py Content Rewards, youtube.py feed + watcher, gitq.py queue writes), `systemd/` timers, `tests/` (`python3 -m pytest -q tests`, sab fake: kuch post nahi hota), `CONTENT_DEPT_HEAD.md` Claude routine ka prompt.
