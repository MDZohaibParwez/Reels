# VPS reel poster (Claude ke bina posting)

Approved reels ab tumhare Hostinger VPS se post hote hain. Claude ki usage khatam ho jaye tab bhi posting chalti rahegi.

## Kya karta hai
| Kaam | Kab (IST) | Kaise |
|---|---|---|
| Facebook line (mictalkclips): 1 reel, sabse chhota `order` pehle | 20:52, 22:52, 00:52, 02:52, 05:52, 07:52 (din mein 6, USA ka din) | Meta Graph API, apne Page token se |
| Instagram line: 1 reel, sabse chhota `ig_order` pehle, phir turant Content Rewards submit | 22:50, 07:50 (din mein 2) | Meta Graph API |
| Gaming reel: YouTube Short + Facebook (scoped moments.14) | 18:30 (din mein max 1) | YouTube: Zapier Zap (RSS -> YouTube), Facebook: Graph API |
| YouTube pe video aaya? link save + Content Rewards submit | har 5 min | YouTube ka public feed |
| Health check + Instagram aur Facebook views queue.json mein, Facebook line 6 se kam ho to alert | 07:15 | `vps/status/health.json` (Content Dept Head yahi padhta hai) |

Rules (LESSONS RULE 42, 24 Dec): koi score nahi; jo reel `approved: true` hai wo har platform pe ek hi baar jaati hai. `hold` / `parked` / `not_before` maante hai; hold_note "FACEBOOK ONLY" / "INSTAGRAM ONLY" wali reels CEO chat khud daalta hai, poster unhe nahi chhoota; Facebook post fail ho to usi slot mein line ki agli reel try karta hai; ek reel 3 baar fail ho to ruk jaati hai aur email aata hai; Instagram pe same caption pehle se ho to dobara post nahi karta. Email sirf dikkat pe aata hai.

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
   - Graph API Explorer > apna app chuno > User Token > ye permissions: `instagram_basic, instagram_content_publish, instagram_manage_insights, pages_show_list, pages_read_engagement, pages_manage_posts, business_management, read_insights` > Generate > dono pages (mictalkclips, scoped moments.14) aur mictalkclips Instagram tick karo.
   - App ID, App secret aur ye token setup mein paste karo. Script khud kabhi expire na hone wale Page tokens bana lega.
4. **YouTube channel ID** (Scopedmoments.14): YouTube Studio > Settings > Channel > Advanced settings.

### Sirf phone se (Hostinger, laptop nahi chahiye)
1. **PR merge:** phone pe GitHub app ya Chrome (Desktop site on) mein PR #1 kholo, "Merge pull request" dabao.
2. **Terminal:** Chrome mein hpanel.hostinger.com > VPS > Manage > upar **Browser terminal**. Root se khulta hai.
3. **Command:** upar wali ek line copy karke terminal mein lamba dabao > Paste > Enter.
4. **Deploy key:** script jo `ssh-ed25519 ...` line dikhaye, use copy karo. Naye tab mein GitHub ka deploy key page kholo, Title `reel vps`, key paste, **Allow write access** tick, Add key. Terminal mein wapas aake Enter.
5. **Gmail:** chaho to Enter daba ke skip karo (sirf alert email ke liye hai, Instagram abhi band hai). Bharna ho to app password pehle se bana ke rakho.
6. **Meta:** App ID, App secret aur Graph API Explorer ka token ek-ek karke paste karo (password jaisa chhupa rehta hai, screen pe nahi dikhega).
7. **YouTube:** Enter (gaming band hai).
8. Aakhir mein `reelposter test` khud chalega. Sab hara aaye to bas itna bacha: Claude wala posting routine pause, phir `reelposter live on`.

Pehle se ready rakho: GitHub login (phone pe), Meta developer app ka App ID + App secret (app **Live** mode mein), Graph API Explorer ka taaza token upar wali permissions ke saath. Docker VPS pe pehle se hai (QuantumEdgeX usi pe chalta hai), alag se kuch install nahi karna.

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

- **Own films (RULE 52/54/56):** a Facebook reel with `"slot": "YYYY-MM-DD HH:MM IST"` waits for that slot and then goes first. Reels marked `"reserve": true` (RULE 54, second clip of an episode) never go out.
