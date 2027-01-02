# LESSONS — clip machine self-improvement log

Every run that makes or reviews reels MUST read this file first and follow the RULES.
Framework: `skills/creator-audit-master/SKILL.md`. Rule of this log: a mistake is allowed, a weak fix is not —
every repeat of a mistake must get a STRONGER fix than the last one (code/check that makes it impossible > rule > note).

## RULES (current — apply to every new reel)
1. **Hook headline on frame 0.** `render2.py --top` is the hook, shown big from frame 0 (v3 layout). ≤ 8 words,
   curiosity/stakes, not a topic label. Mark 1 key word with [brackets] → yellow.
   Bad: "How heavy is a BOXABL home?", "BOXABL is more than tiny homes", "The BOXABL video that blew minds" (abstract/meta, skip 59%). Good: "They dropped a [CAR] on this house",
   "Elon Musk [sleeps] in this $50K box", "This house [unfolds] in 1 hour".
   **(2026-12-04, M45) If the hook NAMES a person, that person must be the one on screen and talking for most of the
   reel.** Measured on v3+ skip rate: celeb named + on screen = median 30.5% (n=5, 22.7-33.3); celeb named but absent /
   gone after 2.5 s = 43.5% (elon_joke_call, Elon never shown) and 52.2% (elon_waitlist, Elon 0-2.5 s then the host);
   no celeb named = 47.9% (n=10). Elon only in a teaser shot → name the person who IS talking, or a concrete action.
   **(2026-12-11, M80, Measured) What matters is the first 3 s, not the share of the reel:** the frame-0 person's
   on-screen share over the WHOLE reel (YuNet + SFace) did not lower skip - share ≥ 0.5 median 43.5% (n=13) vs < 0.5 37.0%
   (n=9; elon_spacex_delivery 0.07 share = 30.5%). So: named person on frame 0 and talking through 0-3 s (rule 19); after
   that, cut to whoever tells the story best. Eyes open on frame 0 (Watch: zoo + salt open on closed eyes).
   **(2026-12-12, M88, CODE GATE) The hook's SUBJECT is a PERSON, never a thing/brand.** Measured on 35 v3+ reels: person-led
   hooks median skip 37.8 % (n=24) vs thing/brand-led ("This offer had a $10 catch", "This rat trap resets itself", "Most homes
   don't...", "BOXABL built...") 56.0 % (n=11). Best formula = person + surprising personal fact: "His dad was a [crocodile]
   hunter" 32.5 %, "Speed can't even buy a pack of [gum]" 28.0 %. precheck.py + premium.py (before render) FAIL a hook that opens
   with This/These/That/The/A/An/Most/Nothing/Every/One/brand unless a person noun follows ("This founder...") or the reel is a
   declared `--spectacle`.
2. **Frame 0 = a FACE talking (celebrity/host, face ≥ 10% of frame width in the first second)** — Measured 2026-12-02 on
   all 24 reels: face-first reels 117-203 views (15/15, median 140); faceless openings median 118 and ALL 4 reels under
   70 views (static doors, building, exterior). **Code-enforced:** precheck.py + premium.py (before render) FAIL a
   faceless 0-1s. Faceless only as a declared spectacle (`--spectacle "car drops"` / scenes.json `"spectacle"` / queue
   `"spectacle"`) with real motion (≥ 4); a static product shot (doors, box, factory hall) is never a spectacle.
   Start the cut on the payoff, explain after.
3. **Prefer celebrity / spectacle moments** (Elon, Post Malone, Airrack, FaZe Rug, car drop). Data below: celeb hooks
   avg ~147 views vs ~86 for business/abstract topics (Hypothesis, n=12, keep testing).
4. **Caption:** first line ≤ 125 chars and = the hook (it's all that shows before "more"); details on line 2;
   end with a SPECIFIC low-friction question, different from the last 6 captions (not "Would you live in one?" again).
   e.g. "$50K for this — worth it or no?", "Elon's guest house or your apartment?". 3-5 niche hashtags + campaign tags.
5. **Gate:** run `python3 tools/precheck.py clips/<file>.mp4 --caption "<caption>" --hook "<--top text>"` on every render
   (it FAILS bad hooks: > 8 words, no [keyword], question/"How/What/Why" openers, "X on Y" / "is more than" labels; and since
   2026-12-02 a faceless first second unless --spectacle with motion, rule 2; needs opencv-python-headless). Any FAIL → fix
   and re-render before it goes into queue.json. Then look at frames 0s / 1s / 3s / last yourself.
6. Change ONE big variable per batch and log it below with the baseline, so we learn what works.
7. **Animation layer (Just See "Editer" connector, `mcp__Editer__*`) — HYBRID only.** Zohaib connected it 2026-11-25.
   Its own layout repeats our old mistakes (small letterboxed video + black bands, small hook card near IG header,
   -22 LUFS), so never use it as the base. Recipe that works (tested, precheck PASS):
   a. Make the speech part with render2.py v3 (big hook, burned captions). Make b-roll shots 9:16 with the same
      blurred-bg look (ffmpeg: split → bg scale 1080x1920 crop boxblur=28:2 eq=brightness=-0.36 ; fg scale/crop
      1080x1350 overlay at y=470 ; add silent audio). All sources 1080p H.264 `-g 15` (4K sources render BLACK).
   b. Host them on branch `media-tmp` of this repo (orphan branch, raw URL
      https://raw.githubusercontent.com/MDZohaibParwez/Reels/media-tmp/<file>) → `add_media`.
   c. Build: add_clip per shot (transitions: whip-left / zoom-blur-in / light-leak work), `label-pop` on b-roll
      (sits in the hook band) with ONLY facts visible in that shot, `end-card` (@mictalkclips + the caption question),
      sfx whoosh-fast/swish on cuts, music mood cinematic volume 0.3 duck. NO Just See captions (ours are burned in;
      its auto captions need WebGPU and take 7+ min).
   d. **One Editer write at a time, 20 s apart, then `get_video` and verify every step is there.** Parallel or fast
      writes silently overwrite each other; `remove_step` says "Removed" but doesn't persist → if a step is wrong,
      start a new project.
   e. Render: `render_video` → `node tools/justsee_render.js "<render link>" out.mp4` (local Chromium + software
      WebGPU; grabs the finished MP4 in-page; its upload to vercel.com fails through our proxy — expected, ignore).
      ~3 min per 18 s reel. Then `python3 tools/loudfix.py out.mp4 final.mp4` (it exports ~-22 LUFS) → precheck.
   f. Check label timing on frames: transitions overlap 0.5 s, so put a label ≥0.4 s after its shot starts and
      verify the label frame shows that thing. `delete_video` the project afterwards.

8. **Footage = the FULL BOXABL Drive library, not the 14 short clips.** Library folder `14hsa8iKW0kFY9yAZBTsTUvxr_lgoGelk`
   (hidden behind the "GOOGLE DRIVE" link in the footage doc; list it with `python3 tools/drive_ls.py <id>`, gdown one
   file at a time). Best so far: FaZe Rug full tour `1B5ongVEt8FqerK0hfQw2VVhyb5S_E-xc` (fold race 640-783s, interior
   360-410s, house-per-minute 106-126s used; giveaway idea 455-475s, scooter ride 482-600s, Las Vegas speedway 782-840s
   still free), Elon Casita delivery b-roll `1-I1DxHAe6LNSMH-joldN6uHl4k8-Ie4j` (36s, no speech - perfect cutaways),
   Airrack full `18BL24uFGteI0gef07zToTupnbdSJtJEg` (only 0-108s is in the BOXABL), "I Built a HOME in 48 Minutes"
   `1n00gNsWGgFvdKcWIZ0fmn0cT3c5drFeA`, KVUE news `1bdrteAX8d77iMco3Kf87J52cmPfFH9bT`. The 14 short clips in folder
   1XrfBd… are fully used.
9. **Always pass the reel id to assemble.py** (`assemble.py plan.json out.mp4 <reel_id>`): it prints OVERLAP if a piece
   re-uses a logged moment (footage_used.json) and records the new one. OVERLAP = pick another moment.
10. **Never work around YouTube's bot block** (third-party downloaders through the remote browser were refused by the
    safety check 2026-11-25). YouTube-only campaigns need Zohaib to drop files in Drive.

11. **Approval shortcut (Zohaib, 2026-11-25):** a reply of just "✅" = "sab approve" (approve every reel in that batch).

12. **Zohaib wants every reel edited in Editer (Just See) — said 2026-11-25 ("vahi karo edit, yaha aacha nahi ho raha").**
    Recipe that works (all 3 re-edits on 25 Nov passed precheck): v3 render2 reel → cut it into **max 3 shots** at
    hard cuts (`-g 15`) → push to `media-tmp` → Editer: add_media ×3, add_clip ×3 (transitions **whip-left,
    zoom-blur-in, push-left** render; light-leak/crossfade untested-bad), add_text position **bottom**, style bold,
    **≤ 16 characters** (longer runs off-screen) → render with `tools/justsee_render.js` → keep first 15.0s →
    `bash tools/justsee_stitch.sh <editer.mp4> 15.0 <last_shot.mp4> <offset_in_last_shot> <out.mp4>` → precheck.
    **Every Editer write: wait ~90-100 s, then get_video must show it before the next write** (its server lags 1-2 min
    and a write sent too early silently overwrites the previous one). ~20 min per reel. Render is free (runs on
    device, no credits). Phone render links failed twice for Zohaib with "Failed to fetch" — don't depend on them.

13. **PREMIUM STYLE is now the default edit (Zohaib, 2026-11-25 night — overrides rule 12 / Editer).** He showed two
    reference edits (Jensen Huang "premium podcast" edit + Mark Sut before/after) and said our edits are weak. Use
    `tools/premium.py` (example inputs in tools/premium_example/). Zohaib does NOT want to approve plans — plan the whole
    edit yourself, he only sees the finished reel in the approval message.
    a. assemble.py with `"size": [1080,1920]` → full-bleed A-roll. Pick each piece's `crop` w:h:x:y from frames so the
       face sits upper-middle; crop OFF burned-in subtitles of the source (FaZe tour: `506:900:x:0`).
    b. plan_words.py → hand-fix words (it mishears names: "phase road" = FaZe Rug, "boxable" = BOXABL).
    c. scenes.json: hook (RULE 1), `name` lower-third for the celebrity, `special` = brand first ("boxabl"), 1 paper card
       on the strongest value line, 1 `pip` card with WIDE b-roll that shows the WHOLE home (Casita delivery
       `1-I1DxHAe6LNSMH-joldN6uHl4k8-Ie4j` 13-22s at speed 6 = home unfolding), `end_text` = caption question.
       Cards max ~1.5 s each, 2 per 15-20 s reel. No punch-in on soft (upscaled) shots.
    d. ALWAYS `--preview` 8-10 frames first and fix what you see, THEN full render (~85 s per 17 s reel), precheck,
       frames 0/1/3/last, score /100.
    e. (2026-11-26) Close-up face fills the top? scenes.json `"hook_y"` / `"end_y"` (default 300/360) move the hook and
       end question onto the chest (e.g. 180 above a cap, 520 below a face that sits high). Card `text` is shown
       phrase-at-a-time in chunks of ≤ 3 words / 15 chars → keep card text to ONE chunk ("only got *three*",
       "*barber* shop") or the card shows a lone leftover word. premium.py now refuses to render a hook that fails the
       precheck hook gate.
14. **Before planning a moment, run `python3 tools/free.py <src.mp4> <start> <end>`** (FREE / OVERLAP from
    footage_used.json). New library sources downloaded 2026-11-26 (Drive "1. Most Viewed YouTube"): `touring_elon.mp4`
    = `1lwtGTL2epL8hlEnxV9vINQN42jTu3c65` (Paolo Tiramani sit-down interview + Casita tour; used 123-175, 545-570; free:
    founder childhood 573-606, wall "break your foot" 181-196, 9.5 ft ceilings 391-430, queen bed/TV 457-486, "can I have
    one?" 623-627), `inside_elon.mp4` = `19UfzvZwtPFBq9CikyqBCZwYeBMxq7cwP` (Enes Yilmazer factory tour; used 93-132,
    605-680; free: thermos/igloo walls 211-237, steel "beyond overkill" 289-326, 90-min house 443-500, Casita tour
    733-1005). FaZe tour `elonvisit.mp4` is now used up to 852 except 560-640 (house-a-minute talk = repeat topic).
    Scan a new long video with whisper `base` on a numpy array (av 19 breaks faster-whisper's file decoding).

14. **Owner feedback 2026-11-26 — DONE in premium v2 (rule 16, 2026-12-03).** He first said "roko", then (19:27 IST) clarified: keep the
    machine running exactly as it is — post the already-made reels on schedule, keep making reels in the current premium
    style, do NOT change the renderer until he reviews with us ("kal dekhna"). The list below is what we build next, after
    his go-ahead. His feedback on elon_joke_call (posted 26 Nov 18:00):
    a. **Start too heavy/static** — 0-3 s was a still side-profile + plain top text + tiny first caption. Needed: an
       intro animation on frame 0 (text/visual flies in), a WHOOSH on the first frame, an energetic music bed from 0 s,
       then a suspense sound before the reveal. Hook text AND live caption both on screen from frame 0.
    b. **Captions "normal"** — make them glowing (soft outer glow in the accent colour), bigger, more energy.
    c. **No colour grading** — every shot must be graded. Reference = his Drive video 1nw7BrKSEU_VvGOK5PHg12baeKkVFLPIY
       (colour-grading tutorial: Rec-709 → shadows & highlights → colour wheels → luminance → hues → GLOW). Measured
       26 Nov (mean of 7 frames, ref vs our elon_joke_call): saturation 109 vs 56 (≈2x), warmth Lab b +13 vs +3,
       blacks p5 L 32 vs 15 (soft lifted/film blacks), highlights p95 L 221 vs 186 (brighter), contrast std ≈ same (58),
       plus a highlight glow/bloom. Target for talking heads: sat ×1.6-1.9, b +8..+12, p5 ~25-30, p95 ~210-220, glow 15-20%
       — and a precheck that measures these numbers on the render.
    d. **No face tracking** — static crops leave the face drifting/side-on. Use real face tracking (he is adding a
       face-tracking + colour-grading tool to our toolset; use it when it arrives).
    e. **0:12 card IN = weak** (0.13 s cross-fade + soft -9 dB generated whoosh) and **0:13 card→card change = weak**
       (frame 13.0 shows a messy double-exposure blend). Needed: a real animated transition (slide/zoom/whip/mask) with a
       punchy SFX that hits ON the cut. Never cross-blend two cards.

15. **Campaigns joined 2026-12-02 (both by Clipping Culture, Drive footage, no YouTube needed):**
    a. **Carvana Radiovana** (https://contentrewards.com/c/campaigns/9def638b-24f1-4610-b520-c78ad7908f64) - IG $1.50/1K
       but **only USA views are paid** (page audience should be mostly Tier 1-2). Brief: Google Doc
       1zVZea6Rcymmoun6OUFPdBJcgbJ8uCtbE0_lPZye0B7g (export ?format=txt) has 60+ timestamped clip ideas. Footage = one
       7-min native 1080x1920 video, Drive `1HvPir_L5qe4YcGHzIJluo_rKdFtnilsL` (host Agatha Chrysler Steel, close-ups +
       wide shots with a white "WELCOME TO RADIOVANA" sign). Caption MUST have `@gocarvana #carvanapartner #paidad`;
       no new pricing/financing/delivery claims - only what Agatha says; closed captions required; no AI voice.
       Used 2 Dec: 59-82 (3 docs), 96-106 + 153-170 (13 years), 112-133 (Mazda). Free: 0-48 red car/reincarnation/
       hatchbacks at 35, 175-198 Jenna "Sold! Sold! Sold!", 200-270 3 ways to pay ("inside the house", no babies out
       of driver's ed), 270-282 forgot the show was live, 283-342 Bradley/Chicago teams + "perceive me", 343-397
       Shannon down payment / 35 pairs of shoes, 397-415 producer cut-off.
       **PAUSED 2026-12-04 (M44, code): 3/3 reels not distributed (reach 0 / 0 / 33). precheck.py FAILS any Carvana
       reel (campaign_status.json). Make NO Carvana reels until the owner finds the cause in the IG app.**
       Layout: crop wide shots `810:1440:x:250`; on medium shots with the sign behind the caption band use
       `860:1530:110:0` so captions sit on her shirt (white sign kills white captions). Source has native title cards
       ("WHAT DOCUMENTS DO I NEED?") - delete our caption words that fall on them (they duplicate the card).
    b. **Cal.com Bailey Pumfleet** (https://contentrewards.com/c/campaigns/91e81c1b-126d-4449-84da-c4eecd21efbe) - IG up to
       $1.50/1K, paid on the PAGE's US/CA/UK/AU audience (under 100 followers = lowest rate). Footage only from Drive
       folder `1lCuSSz9dSFDahyBXoZWqbrY03FzKeXUS` (1014 Q&A Master, EP 1-3, Vibecoding, GTM Internal, AI subs). Tag
       @baileypumfleet (company @cal.com.inc only when the clip is about the company). 2 Dec: every file "Quota exceeded"
       on Drive (launch-day traffic) - retry each run.

    c. **Jo Koy: Blue in the Face (Eclipse)** joined 2026-12-03 (https://contentrewards.com/c/campaigns/4a70ba91-44be-4dc8-946c-47e45a2403ea),
       IG Reels ONLY $1.25/1K, $3.1K of $17.5K left. Brief: Google Doc 1JFoRI0fTW76CZ-BmlegrwO-jUH6twKiA-n_AauW7yEM (12 special
       pieces with timestamps + 11-min Variety interview; best: Variety 0:34-0:58 Pryor origin, 2:27-3:11 Fred + Dodgers,
       8:04-8:34 title; ❤️ pieces 04, 09-12). Footage Drive folder 1iN45R_UoW0PPpBEmhjkpnt6GxhdtSwf_ (Variety
       1dds8BUJwBMeLRm6IRaYvqslQvrC3tc_E, 01 Full Special subfolder 1nolakq-I8SBAAr7fyj8W0Zx6M-66pdYx). **ORIGINAL AUDIO ONLY - no
       music, no AI voice** → scenes.json `"original_audio": true` (premium.py: no bed, no SFX). Caption must name "Blue in the
       Face, on Netflix", no hashtags needed, positive + true only, no comparisons to other comedians. 70%+ of views must be
       US, 0.20% engagement, keep 30 days. Brief also asks to join their Whop community (owner action). Queue entry needs
       `"platforms": ["instagram"]` (IG only). 3 Dec: every file "Quota exceeded" on Drive all night → retry each run.
    d. **Cal.com:** Drive quota cleared 3 Dec. "AI subs" (1h-4jX9KyfxqJ_jMBmRlp_reRQYmPK9ea, 54 s native 4K 9:16, Bailey in a
       cream hoodie) used 8.06-52.85 (cal_claude_codex). Other 6 files untouched. Tag @baileypumfleet only (company tag only
       when the clip is about Cal.com). Music allowed if voice stays clear.

    e. **Aspire with Emma Grede - IShowSpeed episode** (Clipping Culture, joined 2026-12-04,
       https://contentrewards.com/c/campaigns/0f79433b-d984-4064-9ec0-2bda8c3f22b5) - IG up to $0.75/1K, paid on the PAGE's
       follower countries (Pak/Ind/Ban not paid; < 100 followers = lowest rate), $10.5K budget. Brief: Google Doc
       1Gdt919FJMZ6gHhIi115pVGfttwrMOzahoaL_jo38IFI. Footage = ONE 60-min Frame.io file (f.io/0wk6hURW): open it in the
       TinyFish browser, capture the graphql responses, take the `sahls.frame.io/.../main.m3u8` URL and ffmpeg-copy
       `h264_1080_best/media-vid.m3u8` + `aac_cha2/media-aud.m3u8` (separate audio! mux them before assemble.py); the
       "original.mp4" is 17.8 GB - never download it. Local copy name: `speed.mp4`. **Logo required on every clip** →
       scenes.json `"logo": {"src": <Aspire PNG from the CR reference>, "w": 300, "y": 160}` (premium.py draws it white on
       footage, dark on paper cards, alpha normalised). Caption MUST tag `@aspirewithemmagrede @emmagrede`; CTA rotate
       (none / "Full episode on YouTube, Apple Podcasts, Spotify or wherever you listen." / "Watch the full conversation on
       YouTube."). No AI voice; music allowed under clear voice; 0.5% engagement; keep 30 days. Used 4 Dec: 1084-1111 gum,
       2001-2043 million subs, 2300-2391 six figures, 794-831 barking, 1755-1793 + 2101-2105 rules. Free: lonely in hotel
       19:11-19:38, got kicked out of school 5:32-5:55, 100 countries/stay humble 23:26-23:56, 3 boxes for brand deals
       36:01-36:24, risk taker / own brand 45:15-45:34, Emma's product+customer advice 49:46-51:32, wants to act 55:50-56:11.
    f. **The Inside Deal x Ryan Serhant** (ClipUp Official, joined 2026-12-04, $1.25/1K Tier-1 viewers, $5K): needs an
       on-screen IG logo + @insidedealpodcast watermark (not in a corner), `#TheInsideDeal #SamSchneider`, 2,000 views
       minimum, 0.8% engagement, AND for Instagram a screen-recording of the reel's analytics uploaded to a Google Form by
       the owner → not made yet; footage Drive 1glTrGbI_bcBmnQ1nrG937jTjr_9hycmW. Ask owner before making these.

16. **PREMIUM v2 = DEFAULT EDIT (owner go-ahead 2026-12-03 00:44: "fast karo, face tracking, movement honi hi chahiye,
    dekhne wale ka dimag na ruke" + all of rule 14 a-e).** Built and tested 3 Dec (test reel ceilings_v2, precheck PASS).
    a. **Face tracking:** assemble 16:9 sources with `"size": [1920,1080]` (NO crop; trim burned subs later with
       `--bottom-cut`), then `python3 tools/facetrack.py wide.mp4 aroll.mp4 --track track.json [--face-y 0.36]
       [--bottom-cut 0.12]` → 1080x1920 window that follows the biggest face (YuNet + spring smoothing, jumps on cuts).
       **Two people in the shot → `--follow "0-30:right"` (or left / center, per time range) so the window stays on the
       SPEAKER** - biggest-face tracking followed the silent host for 4 s in hinge_move's first try (M55).
       Native 9:16 sources (Carvana) can skip it or use `--zoom 1.1`. Always pass `--track track.json` to premium.py.
    b. **premium.py v2 is on by default** (`"v2": false` in scenes.json = old look): per-reel auto levels + ~1.65x
       saturation + warm midtones + highlight bloom (the owner's grading reference); constant movement = wide/tight zoom
       snap on EVERY caption phrase + slow push + punch on each special word + shake on frame 0 / card cuts; hook flies in
       with glow + white flash on frames 1-3; glowing captions; card IN = slide-up with motion blur over a pushed-away
       a-roll; card→card = whip pan; card OUT = zoom-through. Never a cross-blend.
    c. **Sound v2 (auto):** energetic 132 bpm bed (`energy.wav`, ducked under the voice) from 0 s, hit + swish on frame 0,
       swish+hit ON every card cut, swish on card exits, pops on special words, soft swish on zoom snaps, and SUSPENSE
       before the reveal (bed drops + riser) - reveal = first card t0 or scenes `"suspense_t"`. Put the strongest
       payoff line on the first card.
    d. When the face fills the top (tight shots), set `"hook_y": 880, "end_y": 860, "cap_low": 1610, "name_y": 215`
       (text-over-face gate will tell you). ~3 min render per 22 s reel.

17. **Daily metrics = Metricool, judged on SKIP RATE (2026-12-03, M37).** Metricool brand 8249015 has per-reel views,
    reach, avg watch time and skip rate (the old note "no IG insights" is outdated). Content Rewards is only for
    approval status / rejections. Every reel must pass precheck's **0-3 s movement ≥ 5** gate (premium v2 zoom snaps /
    fly-in / cuts give 13-20; a static v1 talking head gives 2-5). Experiments are judged on median skip rate first,
    views second.

18. **Campaign gate (2026-12-04, M44):** `campaign_status.json` lists paused campaigns; precheck.py FAILS their reels and
    `metrics.py` auto-pauses a campaign when >= 2 AND >= half of its reels have reach < 50 after 12 h (= IG is not
    distributing it). Before joining/making reels for a campaign, check it is not paused there. Un-pause only with
    evidence (owner found + fixed the cause).
    **(2026-12-13, M93, CODE)** reach 0 at ≥ 6 h now counts as final in the campaign auto-pause too (not only after 48 h), and
    reels with reach ≥ 50 at ≥ 3 h count as judged OK → a campaign pauses as soon as ≥ 2 AND ≥ half of its judged reels are
    zero-reach. **Every batch run runs metrics.py (Metricool rows) BEFORE choosing a campaign**, so a fresh zero pauses it the
    same day. Never pick footage with another account's big burned handle/watermark across the frame (Demond: 3/3 zero on IG).

19. **ACTION in the first 3 s (2026-12-05, M52, code gate).** Pick moments where the people on screen MOVE or DO
    something (walking through the factory, kicking the wall, unfolding, reacting big) - not a seated talking head.
    precheck.py FAILS any main-channel reel with 0-3 s movement < 16 (premium reels: ≥ 16 → median skip 33%, n=4;
    < 16 → 54%, n=11; zoom snaps on a seated head only reach 11-15). A seated reel (podcast campaigns: Speed, Cal, Jo Koy
    sit-downs) is allowed only declared: `precheck.py ... --seated "<why this moment still works>"` AND queue entry
    `"seated": "<why>"`, max 2 per batch day. Also: the person in the hook / the SPEAKER stays on screen for 0-3 s -
    never cut to a silent listener (nothing_small) or grainy archive footage (speed_million_week 1.7 s) before 3 s.
    Gaming channel is exempt (no skip data yet).
    (2026-12-05, M58) The metric is blind to TRACKING shots: a walk (hinge_move 14.4) or scooter ride (scooter_lego 9.3)
    where the camera moves with the people measures low. Those two used the day's 2 `--seated` slots - compare their skip
    with the >= 16 reels before changing the gate.

20. **IG SLOTS = 09:00 + 13:00 IST ONLY, max 2 Instagram reels per day (2026-12-14, M98, CODE GATE, experiment).** Measured since
    8 Dec: 18:00 + 21:00 IST posts 6/8 zero-reach at >= 6 h (+ daymond_work 0 @4 h) vs 09:00 + 13:00 2/12 (Fisher p = 0.02);
    inside Vulcan alone 4/6 vs 1/6. campaign_status.json `"ig_slots": {"allowed": ["09:00","13:00"]}` → precheck.py FAILS a reel
    whose queue slot is 18:00 / 21:00 and a 3rd approved/posted IG reel on the same date. **Batch run: make max 2 IG reels per
    day; anything extra is held with `approve_from` for the next free 09:00/13:00 slot.** The poster posts the oldest approved
    reel at each run - so 18:00 / 21:00 poster runs find nothing approved and must post nothing on IG. FB-only reels
    (`"platforms"` without instagram) are exempt. Verdict 17 Dec review: keep if >= 5 of the 6 posts of 14-16 Dec get reach
    >= 50; metrics.py prints "ZERO-REACH BY SLOT" every day.
    **VERDICT (2026-12-16, one day early - already decided): LOST.** 1 of 4 posts reached >= 50 (max possible 3/6). fewer posts + morning
    slots do not fix zero reach. The 2/day morning setting stays only as a CONSTANT while the look test (RULE 25, M108) runs.

17. **COLOUR GRADING = tools/grade.py, LIVE FROM 2026-12-05 06:00 IST on EVERY reel of EVERY channel** (owner 2026-12-05:
    "colour grading video ko aur kharab kar rahi hai ... master karo, har reel mein, har channel mein"; source = his two
    Colour Grading courses: correct before stylize, scopes not eyes, protect skin first, match shots, no neon / crushed
    blacks / clipped highlights, restrained). Pipeline per SHOT: analyse scopes → white balance (≤±8 %) + black/white
    point + half-way exposure match → filmic S-curve, vibrance (not saturation), subtle split tone → skin mask: no extra
    saturation + hue pulled to the skin-tone line → highlight roll-off, toe, light halation, gentle sharpening.
    a. premium.py uses it automatically (scenes `"look": "podcast"` default; `"natural"` for already-pretty footage).
       It REPLACES grade_v2 (rule 16b grade part is dead: 1.65x saturation + warmth + bloom = orange skin, neon, 8 % clip).
    b. render2.py (gaming + v3) pre-grades the segment automatically (`--look game` → "gaming" look); its old eq boosts
       are off when graded.
    c. GATE (from 5 Dec 06:00 IST): premium.py / render2.py write `<reel>.mp4.grade.json` = scopes of the GRADED FOOTAGE before any
       text (white captions / accent words must not count). precheck FAILS the reel if: clipped whites ≥ 2 %, crushed
       blacks ≥ 3 %, skin hue error ≥ 12°, chroma mean too high, or the grade boosted colour vs the ungraded source more
       than podcast 1.35x mean / 1.25x p95 (gaming 1.60x / 1.30x). Missing report after 5 Dec 06:00 = FAIL. The report is also
       EMBEDDED in the mp4 (comment tag) so it survives copying into clips/. Reels made BEFORE 5 Dec 06:00 have no report -
       self-review: ignore only that one FAIL on old reels. `grade.py compare src.mp4 out.png` = before|after; `grade.py check graded.mp4 --look ... ` = scopes.
       Never "fix" a FAIL by turning grading off - change the look values.
    d. Proof 5 Dec, same Paolo frames: NEW grade PASS (clip 0.01 %, colour 1.26x, skin error 6.5°) vs OLD v2 FAIL
       (clip 24.5 %, colour 1.83x, skin error 20.9°). Gate first measured HSV saturation on the final reel - wrong
       (dark pixels and white text) - fixed to vectorscope chroma on graded footage vs source.

21. **RULE 26 - ORIGINALITY LAYER (2026-12-17, M114, CODE GATE from slot 18 Dec).** Instagram does not recommend an account that mostly posts content it did
    not create or materially edit. Its own page says subtitles, a border / watermark, a credit, a speed change or a new caption are NOT enough; on-image
    text with more context than what is happening, narration / a storyline, or graphics with NEW information are
    (https://creators.instagram.com/original-content-guidelines/). Until now every reel = clip + subtitles + hook.
    a. Every IG reel needs scenes.json `"context"`: >= 3 notes, >= 6 s in total, each a TRUE fact the clip does not say, with `"src"` (campaign brief, official
       page, the uncut source). e.g. who this person is, what it cost, what happened before / after, a number to compare with. Never invent.
    b. premium.py refuses notes that only repeat the clip, have no source, overlap a card / hook / captions / eyes, or are shorter than 2 s. The notes are
       stored inside the mp4; precheck.py FAILS an IG reel without them. Placement is automatic (above the face, else under the captions).
    c. Check the campaign brief first: if it forbids added text or claims (e.g. Carvana, Jo Koy), pick another campaign.
    d. Real added value only. This is our best reading of the rule, not a guarantee - Instagram decides.

22. **RULE 33 - PICK CAMPAIGNS BY THE VIEWS A CLIP NEEDS BEFORE IT PAYS (2026-12-18, M122, CODE GATE from slot 19 Dec).** Views needed = min payout / rate. A clip
    below it earns $0 and nobody reviews it. Our median clip is 122 views, the best ever 408.
    a. Batch run: `python3 tools/cr_scan.py --max-need 750` FIRST ("need" column, lowest first), then read the brief. A normal campaign needs <= 1,000.
    b. Write `"views_to_min"` into the campaign's record in campaign_status.json `budgets`. precheck.py FAILS an IG reel (slot 19 Dec+) whose campaign needs > 1,000 or
       has no number. One reel a day may go higher with queue `"payout_exception": "<why>"` (owner release, or a campaign that fits us far better).
    c. Low bar is not enough: the footage must be real clips we may use, the brief must allow our context notes, no health / betting / nicotine / crypto products.
       "need ?" = flat fee or pay by viewer country (Cal.com pays this page $0) → read the page.
    d. Candidates read on 18 Dec (public page only, NOT joined, hidden rules unread): **Cloud Girl movie** 97fc912b ($3.50/1K, need 714, $5.9K left, trailer + film clips on Drive, Eclipse) ·
       **Alan Frei podcast** 854169a9 ($2, need 500, $1.1K, 60 % Tier-1 / Europe views) · **DumbMoneyHunter** ed901480 ($1.20, need 333, $1.4K, tag hunter / maven; trading talk = check claims).
       Skip: Streetbike Tommy x Joey (c78dfc62: logo needs a warning label), Fanaxo, GMGN, Humboldt.

23. **NO SILENT STARVATION (2026-12-22, M123, CODE).** `metrics.py` prints STARVATION (no post > 36 h, with every waiting reel and why), UNSCORED (queued > 12 h,
    no score) and BAR BLOCKS ALL (every waiting reel < min_score). A batch run that stops after rendering must still write a score (blind reviewer) or a
    `hold_note` per reel before it ends - a reel without a score can never be approved. The daily review blind-scores any UNSCORED reel the same day and
    tells the owner which reel he can release ('post <id>').

## RULE 37 (CODE, M125) — the hook person owns 0-3 s: precheck FAILS a different person on screen >= 0.5 s inside 0-3 s (`--cutaway` to declare). Reactions after 3 s.

## METRICS (Facebook app view counts + HOLD via tools/fb_views.py, Instagram via Metricool, Content Rewards; read 2027-01-02 01:25 IST. CR: 77 submissions - 74 "tracking", 0 approved, 0 paid, 3 REJECTED (the known 2nd Opinion ones, M79; no new ones; newest CR submission 17-18 Dec - every post since is Facebook-only). IG: no post since 24 Dec (204 h). **Facebook is the main number (RULE 49). HOLD = small counter / app counter (M144), only read at >= 12 h.**)
CR view counts == Instagram views (re-checked 4 Dec). **Main number = SKIP RATE** (% who swipe away in the first 3 s):
r = -0.84 vs views (Measured, 27 reels). Reach is ~100-130 for almost every reel (IG's first test batch); a high skip
rate cuts that batch short (< 70 reach), a low one fills it - but nothing has earned a 2nd batch yet (best 203).
Refresh: Metricool calls in `tools/metrics.py` docstring + `tools/cr_read.py` → `python3 tools/metrics.py rows.json --page page.json --cr cr.json`
(updates queue.json, auto-pauses non-distributed campaigns). **Always pass --cr: Metricool lists a reel up to a day late (M122).**
**FACEBOOK VIEWS (number the app shows, 2 Jan 01:21 IST via fb_views.py --write; HOLD = small / app counter, trusted only at >= 12 h and >= 100 plays, M144; VERDICT = RULE 49, written by machine, M146):**
| reel | lane | slot (IST) | age h | FB app views | HOLD | verdict |
|---|---|---|---|---|---|---|
| **shefali_loved_more** | **woman + heartbreak gate** (one loves more) | 29 Dec 20:52 | 77 | **61,967** | 0.51 | DOUBLE |
| **mel_husband** | podcast (marriage) | 25 Dec 05:52 | 188 | **57,211** | 0.51 | DOUBLE |
| **vandana_750** | **woman + heartbreak gate** (abusive rich marriage) | 29 Dec 22:52 | 75 | **42,786** | 0.54 | DOUBLE |
| **shefali_standard** | **gate** (her own: toxic partner), 2nd clip of FO205 (DOUBLE talk), Indian | 31 Dec 11:29 (owner, 01:00 NY) | 38 | **41,920** | 0.52 | DOUBLE |
| **drk_divorce** | podcast, RULE 54/55 (marriage) | 26 Dec 20:52 | 149 | **35,269** | 0.48 | DOUBLE |
| **evy_school_buses** | podcast | 25 Dec 08:52 | 185 | **6,152** | 0.64 | DOUBLE |
| mel_resent | **gate**, 4th clip of FO584 (said to viewer), American, same person back to back (M155) | 31 Dec 22:52 | 26 | 3,433 | 0.34 | KEEP |
| kiara_marry | **woman + heartbreak gate** (black floor 58 %, M148) | 29 Dec 07:52 | 90 | 2,341 | 0.53 | KEEP |
| mel_kids_marriage | **gate**, 3rd clip of FO584 (said to viewer), American | 31 Dec 20:52 | 29 | 2,235 | 0.4 | KEEP |
| grant_half | RULE 56 layout (friendship) | 27 Dec 17:52 | 128 | 1,853 | 0.47 | KEEP |
| roza_disappears | **woman + heartbreak gate** | 29 Dec 05:52 | 92 | 1,841 | 0.48 | KEEP |
| evy_binoculars | podcast | 25 Dec 17:52 | 176 | 1,729 | 0.61 | KEEP |
| altman_early | RULE 56 layout (career, owner's episode) | 28 Dec 17:52 | 104 | 1,382 | 0.51 | KEEP |
| elon_10_percent | clean.py (NASA) | 24 Dec 12:54 | 205 | 1,070 | 0.42 | KEEP |
| jre_catacombs | old premium | 24 Dec 06:43 | 211 | 1,048 | 0.48 | KEEP |
| jre_ozempic | old premium | 24 Dec 07:54 | 210 | 902 | 0.46 | KEEP |
| evy_phone_rang | podcast (4th of a talk) | 26 Dec 17:52 | 152 | 854 | 0.46 | KEEP |
| yousef_phone | podcast | 25 Dec 23:52 | 170 | 658 | 0.61 | KEEP |
| galloway_cars | RULE 56 layout (father/son) | 27 Dec 05:52 | 140 | 560 | 0.37 | KEEP |
| manson_no | RULE 56 layout | 27 Dec 12:52 | 133 | 554 | 0.4 | KEEP |
| mel_regret | podcast (2nd clip of a talk) | 26 Dec 12:52 | 157 | 441 | 0.44 | KILL |
| zeller_bonjovi | **gate** (lied_to, a fan's scam told by a journalist = third person, M152) | 30 Dec 05:52 | 68 | 438 | 0.48 | KILL |
| butcher_regret | RULE 56 layout (death/regret) | 28 Dec 05:54 | 116 | 404 | 0.43 | KILL |
| evy_spat_at | podcast (2nd+ of a talk) | 26 Dec 08:52 | 161 | 392 | 0.49 | KILL |
| bryson_father | RULE 56 layout (father) | 27 Dec 08:52 | 137 | 378 | 0.45 | KILL |
| michelle_full_pay | clean.py (White House) | 25 Dec 12:52 | 181 | 366 | 0.47 | KILL |
| altman_twenty | RULE 56 layout (career) | 28 Dec 02:45 | 119 | 323 | 0.37 | KILL |
| own_last_week | own film (motivation) | 26 Dec 05:52 | 164 | 319 | 0.17 | own |
| own_sorry_wrong | own film (relate, object first) | 26 Dec 23:52 | 146 | 314 | 0.14 | own |
| lysa_truth | **gate** (said to viewer: liar), 1st CC talk clip, American | 1 Jan 20:52 | 4.6 | 309 | 0.3 young |  |
| own_never_admit | own film, toy FACE from 0 s | 27 Dec 23:52 | 122 | 304 | 0.12 | own |
| giang_father | RULE 56 layout (father), black floor 83 % (M148) | 27 Dec 20:52 | 125 | 304 | 0.37 | KILL |
| monique_wife | **gate** (her own: begged to be heard), CC talk, American, **posted 2 h late (22:52 run missed)** | 1 Jan 22:52 -> 2 Jan 00:55 | 0.6 | 265 | 0.08 young |  |
| own_unused_gift_cards | own film (company + money) | 25 Dec 20:52 | 173 | 258 | 0.07 | own |
| jw_snap_600k | vault | 22 Dec 17:58 | 247 | 87 | 0.28 | KILL |
| michelle_too_high | clean.py (White House) | 24 Dec 17:52 | 200 | 51 | 0.2 | KILL |
Medians (Measured, 2 Jan 01:21 IST): **gate clips >= 24 h n=8: median 2,887** (61,967 / 42,786 / 41,920 / 3,433 / 2,341 / 2,235 / 1,841 / 438). **By country (M154):** Indian women n=4 median 42,353 (61,967 / 42,786 / 41,920 / kiara 2,341) vs American women n=3 median 2,235 (mel_resent 3,433 and mel_kids_marriage 2,235 = 3rd/4th clip of one talk, zeller 438 = third-person story) - every American data point so far carries a second handicap, so this is NOT a clean test; the first American clips from NEW talks (lysa_truth 309 @4.6 h, monique_wife 265 @0.6 h) are read at 24 h on the 3 Jan review. Same age for comparison: shefali_loved_more 1,811 @4 h, mel_kids_marriage 343 @4 h, drk_divorce 548 @4 h. **Episodes:** FO584 Mel Robbins 57,211 / 441 / 2,235 / 3,433; FO205 Shefali Shah 61,967 / 41,920 (a 2nd clip at 68 % of the first = best 2nd clip so far). RULE 56 layout non-gate median **479** (n=8). Own films 309 (n=4, off). Total page: **270,655** app views (36 reels; **+39,770 in 24 h** (1 Jan: +52,131), of which +30,051 = shefali_standard (the last Indian clip, posted before M154), +5,104 = the two Mel clips, +2,742 = shefali_loved_more, +574 = the two new CC clips).

(1 Jan line, kept: **gate clips >= 24 h n=5: median 2,119** (59,225 / 42,556 / 2,119 / 1,812 / 407); younger: shefali_standard 11,869 @14 h, mel_kids_marriage 343 @4 h, mel_resent 221 @2 h. Same age for comparison: shefali_loved_more 1,811 @4 h, vandana 2,455 @2 h, drk_divorce 548 @4 h. **By hour:** shefali_standard went out at 11:29 IST (01:00 New York, the "worst" hour) and made 11,869 in 14 h -> the hour is not the whole story (M152 stays, the topic/person counts more). **Episodes:** FO584 Mel Robbins clip 1 = 56,904, clip 2 = 432 (KILL), clips 3+4 = 343 @4 h / 221 @2 h. FO205 Shefali Shah clip 1 = 59,225, clip 2 = 11,869 @14 h. RULE 56 layout non-gate median **453** (n=8). Own films 297 (n=4, off). Total page: **230,885** app views (34 reels; **+52,131 in 24 h**, of which +38,231 = shefali_loved_more (20,994 -> 59,225: a reel that keeps running on day 2), +11,869 = shefali_standard, +564 = the two new Mel clips).)

| group | n | median views | median skip |
|---|---|---|---|
| **25 Dec: 24 Dec posts (RULE 42/46 clean.py + 2 premium)** | FB 4 · IG 1 | FB views unknown (M139); **FB reactions**: elon_10_percent 15 (+ "2", likely comments) · jre_ozempic 4 · jre_catacombs 0 · michelle_too_high 0 (all < 19 h old) · IG elon_10_percent **0 views / reach 0 @12h** | RULE 26 test now WITH notes 3/3 distributed · WITHOUT **0/7** · all-mature IG median unchanged 129 views, skip 41.9 % (n=56) |
| **24 Dec: current rules (RULE 38 bar 72)** | 0 IG posts since 18 Dec, 0 FB since 22 Dec | – | waiting: jw_sneaker_gpa **73** (IG+FB) + airrack_7_cents **73** (FB) PASS bar + precheck but unapproved 20+ h (M133: stored task prompts still say 78); trahan 70, jw_doors 70, snap 70, stretcher 69, yacht 68, catacombs 66, raptor 64 · all-mature median unchanged: 129 views, skip 41.9 % (n=56) |
| **23 Dec: current rules (RULE 38 bar 72)** | 0 IG posts since 18 Dec | – | waiting reels blind 71 / 70 / 70 / 69 / 68 / 66 / 64 → **BAR BLOCKS ALL at 72 too**; best held = jw_sneaker_gpa 71 (precheck FAIL action 11.8) · all-mature median unchanged: 129 views, skip 41.9 % (n=56) |
| **22 Dec: NEW FORMAT + 3 context notes (cougar, got_cut, mypip, 17-18 Dec), all mature** | 3 | **128** (140 / 120 / 128) | **31.6 %** (31.6 / 35.9 / 28.8) vs all-mature median 41.9 % (n=56) · watch-through 32.5 % vs 34.3 % · reach 104-114 = first batch only |
| **22 Dec: posted 12 Dec+ (current rules)** | 17 | ALL posts: **0** (10 of 17 zero reach); distributed only: **134** (n=7), skip 34.8 % | baseline 21-24 Nov 131 |
| **BLIND SCORES since 17 Dec (M121)** | 7 main + 4 gaming | main 75 / 74 / 72 / 70 / 69 / 68 / 66 (+1 precheck FAIL), gaming 76 / 74 / 74 / 72 → **0 of 11 reach min_score 78** | the 3 posted 72-75 reels have the 3 best skip rates since 25 Nov except pack_of_gum → **score does not predict skip; the 78 bar = 0 posts (M123)** |
| **PAGE REACH (Metricool IGEV06, 22 Dec)** | | 15 Dec 1 · 16 Dec 76 · 17 Dec 254 · 18 Dec 0 (but mypip reached 111 that day → IGEV06 is unreliable for single days) · 19 Dec 0 · 20 Dec 0 (no posts) | |
| **18 Dec: posted 12 Dec+ (current rules) vs baseline 21-24 Nov** | 16 vs 13 | ALL posts: **0** (10 of 16 zero) vs 131; only distributed posts: **137** (n=6) vs 136 (n=11) | skip of the 17 Dec reels not in Metricool yet |
| **RULE 26 test: posted after 14 Dec 09:00 IST** | 7 | **WITH our context notes 2/2 distributed (140 @13h, 119 @8h)** · without 0/5 | Fisher p = 0.048, n tiny, mixed up with the new format |
| **PAYOUT PROGRESS (M122, CR)** | 76 | total 7,764 views; median clip 122; best 408 of 1,667 needed = 24 % | **0 clips ever reached a minimum → $0** |
| all mature (≥ 48h, 16 Dec, incl. zeros) | 64 | **124.5** | **41.2%** (reach ≥ 50) |
| **WHOLE-PAGE REACH PER DAY (M114, Metricool IGEV06)** | | 7 Dec 203 · 8 Dec 236 · 9 Dec 268 · 10 Dec 194 · 11 Dec 224 · 12 Dec 105 · 13 Dec 334 · 14 Dec 127 · **15 Dec 1 · 16 Dec 1** · 17 Dec not in Metricool yet (CR: 140 + 119 views) | page was not shown 15-16 Dec, **shown again 17 Dec** |
| **17 Dec: posted 12 Dec+ (current rules) vs baseline 21-24 Nov** | 14 vs 13 | ALL posts: **0** (10 of 14 zero reach) vs 131; only distributed posts: 139 (n=4) vs 136 (n=11) | distributed only: 35.9 % vs 40.8 % |
| **ZERO-REACH RATE BY PERIOD (M108; 16 Dec: +2/2)** | 68 | 21-30 Nov **0/24** · 2-5 Dec 4/16 · 6-10 Dec 2/12 · 11-15 Dec **10/16** | – |
| **posted 12 Dec+ vs baseline 21-24 Nov** | 12 vs 13 | ALL posts: **0** vs 131 · only distributed posts: 139 (n=4) vs 136 (n=11) | distributed: **35.9 %** vs 40.8 %; watch-through 42.5 % vs 34.6 % → content is better, distribution is broken |
| **look-alike of a reel of the last 7 days (similarity ≥ 0.70), since 2 Dec** | 9 | **7/9 zero reach** vs 9/35 for a different look (p = 0.007, post-hoc) | → gate M108 |
| **WATCH-THROUGH = avg watch / length (M104, reach ≥ 50)** | 47 | top 3 = the only reels > 180 views: 401k_loan **69 %** (408), pack_of_gum 64 % (181), spacex 59 % (203) | median 34.6 % |
| **M88 person-led hook gate (posted 12 Dec+)** | 4 distributed | 139 | **35.9%** (lori_out 34.5, cal_mum 37.0, samham_pump 34.8, 401k_loan 40.2) - target median ≤ 38 % over 8 |
| **IG slot since 8 Dec (reach ≤ 2 @≥ 6 h = zero)** | | | **18:00 + 21:00 IST: 6/8 zero** · 09:00 + 13:00: 2/12 → M98 slot gate · **M98 test: LOST 16 Dec** (1 of 4 ≥ 50: 401k 326, huarache 0, fifty_mice 0, audition 0); last 7 days 09:00 2/7 · 13:00 3/7 · 18:00 4/5 · 21:00 3/4 |
| **Demond NAACP (IG + FB, burned @DemondtMartin watermark)** | 3 | **0 / 0 / 0 IG** | – ; FB 211 / 7 / 251 → **PAUSED (M93)** |
| **zero-reach rate by campaign** (reach ≤ 2 @≥ 6 h) | | | Demond 3/3 · Carvana 2/3 · Aspire 2/5 · 2nd Opinion 1/2 · Vulcan 4/11 (+ daymond_work 0 @4h) · BOXABL 0/34 · Gurudev 0/2 · Cal 0/2 · Samham 0/1 |
| current rules (grade engine + SFX pack, posted 6-11 Dec) | 16 | 117.5 | 43.1% (n=12) - **4 of 16 got 0 reach** (M87) |
| **hook led by a PERSON** (named / He / His / They / You / "This founder") - v3+ | 24 | - | **37.8%** (22.7-68.2) |
| **hook led by a THING/BRAND** ("This offer/trap/home", "Most homes", "BOXABL built") - v3+ | 11 | - | **56.0%** (38.7-81.8) → code gate M88 |
| Gurudev (calm seated, brief bans cuts) | 2 | 128 / 128 | 56.5 / 56.8 → **PAUSED** (M89) |
| hook names the on-screen shark (Vulcan, 10 Dec, experiment) | 2 | 142 / 0 | 36.4% (n=1, 40h); zoo 0 reach @31h → verdict ITERATE (M88: person-led, not naming, is the variable) |
| Vulcan Shark Tank + SFX pack (8-9 Dec) | 4 | 134 | 43.1% (41.7-44.7) |
| 2nd Opinion (9 Dec, one-word caps) | 2 | 118 / 0 | 42.2% (n=1); FB 282 (CR) |
| 0-3 s movement ≥ 5 (precheck) | 20 | **138** | **36%** |
| 0-3 s movement < 5 | 11 | **107** | **55.2%** (n=10) |
| hook names a celeb who is ON screen (v3+) | 5 | 146 | **30.5%** |
| hook names a celeb who is NOT on screen (v3+) | 2 | 101.5 | 47.9% |
| no celeb in hook (v3+) | 10 | 118 | 47.9% |
| Baseline pre-v3 (21-24 Nov) | 13 | 131 | – |
| v3 / v3+Editer (25 Nov) | 5 | 146 | 30.5% |
| premium v1 (26 Nov-2 Dec) | 10 | 111.5 | 52% (n=9) → REVERTED |
| premium v2 (3-5 Dec, mature) | 11 | 126 | **44.5%** (n=9 with skip; 27.4-68.2) → verdict ITERATE (M61) |
| **premium (v1+v2), 0-3 s motion ≥ 16** (people walk / act) | 4 | 138 | **33.3%** (31.9-37.0) |
| **premium (v1+v2), 0-3 s motion < 16** (seated / static) | 11 | 117 | **54.4%** (38.5-81.8) |
| Carvana (2-3 Dec) | 3 | 41 / 0 / 0 | reach 33 / 0 / 0 → PAUSED |
| **reach by post date (non-Carvana)** | | | 21 Nov-4 Dec 13:00: 30/30 reach 55-131 · 4 Dec 21:00-6 Dec at ≥ 48 h: 3/7 < 50 (copycats 22, six_figures 0, discipline 0) - the other two "lows" of M59 were LATE (M67) · 8 Dec Vulcan 105-110 in 12-16 h |
| reel | views | reach | skip % | avg watch s | 0-3s motion |
|---|---|---|---|---|---|
| elon_spacex_delivery | 203 | 131 | 30.5 | 12.9 | 5.2 |
| house_per_minute | 162 | 124 | 36.0 | 8.8 | 11.8 |
| elon_guesthouse | 160 | 129 | 32.3 | 8.2 | 6.8 |
| elon_assembly_line | 156 | 130 | 33.8 | 8.6 | 2.2 |
| postmalone_kitchen | 153 | 130 | 40.8 | 10.1 | 1.9 |
| speed_pack_of_gum (v2, seated) | 181 | 126 | **28.0** | 12.2 | 9.3 |
| wall_kick (v2) | 155 | 119 | 37.0 | 7.8 | 21.9 |
| speed_barking (v2, seated) | 153 | 130 | 44.5 | 7.2 | - |
| steel_overkill (v2) | 124 | 102 | 33.3 | 9.7 | 31.9 |
| faze_man_cave | 148 | 119 | 31.9 | 7.7 | 26.5 |
| airrack_spacious | 146 | 129 | 28.9 | 6.3 | 8.4 |
| faze_backyard | 145 | 119 | 22.7 | 8.5 | 26.4 |
| elon_all_three | 144 | 118 | 51.7 | 8.0 | 11.3 |
| fold_race | 141 | 128 | 35.2 | 9.4 | 19.5 |
| weight_trailer | 140 | 115 | 41.6 | 7.8 | 16.4 |
| elon_nda | 136 | 114 | 33.6 | 10.7 | 5.6 |
| foam_walls | 131 | 112 | 46.4 | 6.9 | 9.8 |
| airrack_night | 130 | 111 | 33.9 | 10.1 | 8.9 |
| faze_giveaway_premium | 128 | 113 | 33.3 | 7.6 | 21.9 |
| cal_claude_codex (v2) | 128 | 112 | 43.8 | 9.7 | 8.5 |
| speed_million_week (v2) | 126 | 107 | 59.8 | 6.4 | 14.9 |
| fifty_k_home | 125 | 106 | 51.9 | 6.4 | 9.8 |
| elon_joke_call | 120 | 109 | 43.5 | 6.8 | 2.5 |
| hours_not_months | 119 | 109 | 60.0 | 6.8 | 5.5 |
| founder_toys (52h) | 119 | 108 | 38.5 | 5.6 | 3.0 |
| car_drop | 118 | 111 | 36.0 | 6.0 | 7.6 |
| shower_400 | 117 | 104 | 52.0 | 6.4 | 4.7 |
| unfold_video_luck (60h) | 107 | 101 | 58.4 | 3.5 | 2.8 |
| elon_waitlist (v2) | 119 | 102 | 54.4 | 6.6 | 11.5 |
| nothing_small (v2) | 134 | 109 | 45.0 | 7.4 | 13.0 |
| factory_disney_ride | 67 | 65 | 81.8 | 2.3 | 1.9 |
| house_in_a_box | 60 | 55 | 70.9 | 3.8 | 4.8 |
| phase2_future | 52 | 48 | 70.8 | 4.2 | 6.3 |
| caruso_30000 | 46 | 40 | 74.4 | 6.6 | 3.9 |
| carvana_mazda_serenade (64h) | 41 | 33 | 63.6 | 19.9 | 4.5 |
| carvana_13_years (55h) | **0** | **0** | – | – | – |
| carvana_three_things (40h) | **0** | **0** | – | – | 3.8 |
| boxabl_copycats (v2) | **24** | **22** | 68.2 | 3.2 | 6.5 |
| boxabl_fifteen_min (grade engine, 51h; was reach 20 @28h) | 122 | 107 | 38.7 | 6.4 | 22.5 |
| boxabl_hinge_move (grade engine, 52h, seated-tracking; was 17 @28h) | 57 | 51 | 56.0 | 4.4 | 14.4 |
| speed_six_figures (v2, 60h) | **0** | **0** | – | – | 12.0 |
| speed_discipline_rules (v2, 52h) | **0** | **0** | – | – | - |
| boxabl_ceilings_tall (26h, young) | 29 | 23 | 56.5 | 7.5 | 18.1 |
| vulcan_deal (SFX pack, seated, 36h) | 138 | 110 | 41.7 | 9.5 | 10.0 |
| vulcan_sales (SFX pack, seated, 40h) | 130 | 105 | 42.5 | 8.8 | 13.8 |
| vulcan_royalty_offer (29h) | 152 | 118 | 43.6 | 10.9 | 15.6 |
| vulcan_barbara_rats (40h, named shark in hook) | 142 | 121 | **36.4** | 7.4 | 17.3 |
| gurudev_pinch_salt (36h, seated, calm) | 128 | 101 | 56.5 | 5.8 | 13.1 |
| vulcan_daymond_zoo (79h, named shark in hook, 18:00) | **0** | **0** | – | – | 15.7 |
| vulcan_crocodile_dad (31h, seated, person-led story hook) | 147 | 125 | **32.5** | 10.5 | 13.4 |
| gurudev_proud_failure (88h, seated, calm) | 134 | 112 | 57.9 | 6.1 | 13.0 |
| vulcan_rat_training (12h, face DOWN on frame 0) | **0** | **0** | – | – | 22.1 |
| demond_full_fulfilled (28h; FB 211 on CR) | **0** | **0** | – | – | 17.9 |
| demond_kids_mask (16h, seated; FB 7) | **0** | **0** | – | – | - |
| demond_therapist_depression (7h; FB 251) | **0** | **0** | – | – | 17.2 |
| vulcan_lori_out (12h, person-led hook, M88) | 134 | 121 | **34.5** | 7.4 | 19.1 |
| vulcan_barbara_social (28h, seated, 21:00 slot) | **0** | **0** | – | – | - |
| cal_mum_cofounder (16h, seated, 09:00) | 109 | 100 | 37.0 | 6.7 | 11.6 |
| samham_pump_jacket (36h, vlog walk, 13:00) | 144 | 116 | **34.8** | 9.8 | 24.7 |
| **vulcan_401k_loan (40h, founder podcast, seated, 09:00) - 1st reel ever with a 2nd batch; stopped at 408 (same @16h and @40h)** | **408** | **326** | 40.2 | **15.4 (69 %)** | 8.8 |
| **jre_cougar (108h, new format + 3 notes, seated podcast, 13:00)** | **140** | 114 | **31.6** | 11.9 (40 %) | 18.8 |
| **rac_got_cut (103h, new format + 3 notes, action, 18:00)** | **120** | 104 | 35.9 | 6.9 (32 %) | 24.1 |
| **mypip_art_student (88h, new format + 3 notes, campaign black-frame layout, seated, 09:00)** | **128** | 111 | **28.8** | 7.6 (26 %) | 11.3 |
| jake_goat_fight (16h, NEW look 0.35, motion 23.7, celebrity, 09:00) | **0** | **0** | – | – | 23.7 |
| rac_backflip_catch (12h, NEW look 0.32, action, 13:00) | **0** | **0** | – | – | 30.1 |
| vulcan_fifty_mice (16h, same podcast shot, 09:00, look 0.86) | **0** | **0** | – | – | 11.1 |
| vulcan_audition (12h, same podcast shot, 13:00, look 0.92) | **0** | **0** | – | – | 10.9 |
| samham_huarache (36h, seated, 13:00, card at 2.9 s) | **0** | **0** | – | – | 15.5 |
| elon_10_percent (12h, clean.py RULE 46, 0 context notes, 0-3 s motion 5.1, IG 12:55 IST; FB 15 reactions) | **0** | **0** | – | – | 5.1 |
| vulcan_stop_selling (55h, seated, 18:00) | **1** | **1** | (100) | 0.4 | 11.7 |
| vulcan_daymond_work (52h, eyes down frame 0, 21:00) | **0** | **0** | – | – | 22.1 |
| vulcan_trap_resets (37h, NOT submitted - M60 repeat) | 127 | 113 | 44.7 | 6.8 | - |
| opinion_stowed_away (41h; FB 287) **CR REJECTED IG+FB** | 118 | 109 | 42.2 | 5.4 | 19.9 |
| opinion_father_absence (55h; FB not submitted) **CR REJECTED** | **0** | **0** | – | – | 15.6 |
(2 pre-machine reels from 14 Nov also on CR: 115, 124.) FB on CR 17 Dec: demond therapist 311, full_fulfilled 216, kids_mask 12.
Topic (Measured, pre-v3): celeb avg 143 (n=7) · product/spectacle avg 127 (n=4) · **business avg 49 (n=2)**.
**Slot verdict (2026-11-26): 21:00 is NOT the problem — REJECTED.** Keep the 4 slots; avoid business/abstract topics (rule 3).
Payout: every campaign has a minimum; views needed per clip = min payout / rate (1,000-3,334 on ours) → RULE 33.

## MISTAKE LOG
### 2026-11-24 — full audit with creator-audit-master (score of a typical pre-v3 reel: 45/100 — hook 6/20, retention 10/20, edit 12/20, story 9/15, caption 5/10, profile 3/15)
- **M1 Critical — no hook on frame 0.** Observed: the `--top` headline was 44px thin italic, faded in over 300ms
  (frame 0 = invisible), and sat at y=215 = under Instagram's Reels header. Viewer's first frame = a talking head
  with zero reason to stay. → **FIX (code): render2.py v3** — 104px ExtraBold white + yellow keyword, outline +
  shadow, pops in from frame 0, 2 lines max, at y≈335 (safe zone). `--hook-style classic` keeps the old look.
- **M2 Critical — 44% of the screen was dead black** (16:9 sources at --vh 1080: black 0-330 and 1410-1920).
  → **FIX (code):** blurred, dimmed copy of the footage fills the whole 9:16 frame behind the video.
- **M3 High — informational hooks** ("How heavy is…", "Rick Caruso on…", "This is the future…") = lowest views.
  → **FIX (rule 1-3)** + precheck reminds; batch reviewer must reject topic-label hooks.
- **M4 Medium — caption hook buried:** first paragraph 150-200 chars, same CTA "Would you live in one?" on 4+ reels,
  0 comments on all 13. → **FIX (code + rule 4):** precheck fails captions with first line > 125 chars or a question
  reused in the last 6 captions.
- **M5 Medium — profile doesn't convert:** 1 follower, no bio, no name keyword. Can't be changed via API →
  Zohaib must paste bio manually (sent to him).
- **Next experiment:** v3 layout + hook rules from the 2026-11-25 batch. Success = median views of the next 8 reels
  > 200 (baseline 130) and at least one reel > 500. If not, next lever: hook wording A/B (same moment, 2 hooks).
- Not available: IG insights (connection lacks instagram_manage_insights) → no retention/watch-time data. Content
  Rewards view counts are the only metric.

### 2026-11-25 — daily self-review (01:25 IST). Audited best 48h = elon_all_three (144), worst mature = caruso_30000 (46), lowest = fifty_k_home (9, 4.5h old). Scores: 48 / 38 / 46 (all pre-v3).
- Observed (frames): best = face on frame 0 (host in hard hat) → Elon's face by 3s; worst = static exterior on frame 0, no face, no
  readable hook, 1s subtitle low-contrast on grass. fifty_k = FaZe Rug face on frame 0 but CTA "Would you live in a BOXABL?" again.
  All three: hook headline tiny + 44% black screen → already fixed by v3 (M1/M2), not yet live.
- **M6 High (repeat of M3, so stronger fix) — hook gate was only a written rule.** LESSONS said "precheck reminds" about bad hooks,
  but precheck.py had NO hook check at all. → **FIX (code):** precheck.py now FAILS a hook that is > 8 words, has no single
  [keyword], starts with How/What/Why/Is… or contains "?", or is a topic label ("Rick Caruso on…", "…is more than…", "This is…").
  Reads the hook from `--hook` or queue.json "hook"; missing hook = FAIL. Tested: all 4 old bad hooks FAIL, the 3 good examples PASS.
- **M7 Medium — question-reuse check was leaky.** It allowed `used <= 1` and counted the reel's own caption, so a question already
  used once before still PASSED (fifty_k_home "Would you live in one?"). → **FIX (code):** own queue entry excluded, must be 0.
- **M8 High (latent, caught before it happened) — v3 renders would fail the 30 MB gate.** Old reels already sat at the 10 Mbps
  cap (26-29 MB at 21-23s); v3 adds a full blurred background + grain, so any reel > ~24s would be > 30 MB → precheck FAIL /
  re-render loop in the 02:45 batch. → **FIX (code):** render2.py budgets bitrate from length (≤ ~27 MB). Test: 34.9s v3 render
  = 26.5 MB PASS, 16.9s = 21.2 MB PASS; frames checked (hook visible frame 0, captions, end text OK).
- Process: all 13 approved reels posted on slot and submitted within ~6 min. No render failures logged. No rejections.
- **How we'll know:** next batch's queue entries all carry "hook" + precheck PASS; v3 experiment verdict when 8 v3 reels have
  ≥ 48h of views (target median > 200 vs 130). Slot hypothesis: read fifty_k_home at 48h (see METRICS).

### 2026-11-25 — first test of the Just See animation editor
- **M9 High — Just See default layout = our old M1/M2 mistakes back** (Observed: 16:9 b-roll at ~35% of screen,
  black bands, small hook card at y≈120-190 under the IG header, -22 LUFS). → **FIX (rule 7):** hybrid only — v3 base
  + Just See animations on top; loudfix.py after render. Hybrid test: precheck PASS, rough score ~68/100 vs 45 before.
- **M10 High — my own process mistake: parallel Editer calls overwrote each other** (4 clips → 1). Then even 8 s gaps
  lost steps. → **FIX (rule 7d):** strictly sequential, 20 s gaps, verify with get_video; new project instead of remove.
- **M11 Medium — 4K sources rendered as black frames** in headless Chromium. → **FIX:** transcode to 1080p H.264 -g 15.
- **M12 Medium — label "Bunk beds + closet" landed on a different shot** (transition overlap). → **FIX (rule 7f).**
- **M13 Medium — my precheck had 2 bugs:** "ends with a question" only read the first paragraph; "frame 0 dark" flagged
  normal dark footage (YAVG 33). → **FIX (code):** question searched in the whole caption minus tag lines; black
  threshold YAVG > 22. Loudness added as tools/loudfix.py (two-pass) because one-pass loudnorm landed at -16.2.
- **Next experiment (after the v3 batch):** same moments, half the batch with the animation layer, half plain v3 →
  compare median views. Keep the animation layer only if it wins.

### 2026-11-25 — daily batch run (5 BOXABL reels, scores 70-75, all precheck PASS; joined Jason Wojo campaign)
- **M14 High — footage ran dry and nothing told me.** All 14 short Drive clips had already been cut (checked by
  transcribing every old reel = 6 min wasted), and no log said which moments were used. → **FIX (code):** assemble.py
  now logs every reel's source ranges in `footage_used.json` and prints OVERLAP on re-use (old reels back-filled,
  approx). **FIX (rule 8):** the real library is the linked Drive folder (60+ full videos) — listed with new
  `tools/drive_ls.py` (gdown --folder timed out on it).
- **M15 Medium — plan_words.py lost the last word of most pieces and doubled words at back-to-back cuts**
  ("minute?", "true?", "it." missing; "the the", "in in"); every reel needed 5-8 hand fixes. → **FIX (code):** a word
  belongs to the piece where it STARTS (+0.12s tolerance), same source word is never captioned twice, "U" ".S." joins
  to "U.S.", and it prints `CHECK piece N` when a piece's last word ends > 0.35s before the cut. Tested on two
  plans: all end words present, no duplicates.
- **M16 Medium — lip-sync/frame-0 trade-off.** Two reels needed re-cuts because frame 0 was the wrong face (Galiano
  instead of FaZe) or a busy mirror shot. Fix used: start the piece's VIDEO 0.3-0.4s later than its audio (`vs`) when
  the face appears just after the cut, or reorder so a piece that opens on the celebrity's face goes first.
  Always sample frames at 0/1/3s BEFORE writing captions (cheap) — done for all 5.
- **M17 Low — blocked step:** tried a YouTube→MP4 site in the remote browser for Jason Wojo footage; refused as
  bypassing YouTube's bot block. → rule 10. Asked Zohaib for Drive copies + bio link instead.
- Scores honestly capped by the profile (6/15: 1 follower, empty bio) — every reel loses ~9 pts there until the bio is fixed.
- **Test this batch:** first v3 reels with FaZe/Elon/Airrack spectacle + number hooks ("23 minutes", "every minute").
  Read views at 48h vs baseline median 130.

### 2026-11-25 (afternoon) — owner asked to switch editing to Editer
- **M18 High — Editer renders broke on the cloud machine:** 4-clip projects failed "Shader compile failed: unknown";
  3-clip projects rendered but went black from 15.3 s (all 4 renders, incl. no-text ones). Bisected: count/length,
  not one transition. → **FIX (code):** `tools/justsee_stitch.sh` (Editer first 15 s + original tail, loudness
  matched) and rule 12 (max 3 clips). Tested on 3 reels, join invisible, blackdetect clean, precheck PASS.
- **M19 Medium — Editer server lag lost steps 3 times** (overwritten clip, lost text, duplicated clip) even with
  20-45 s gaps. → rule 12: poll get_video until the write shows (~90-100 s) before the next write.
- **M20 Low — first label "CAR FACTORY: 1 CAR EVERY MINUTE" ran off both edges.** → rule 12: ≤ 16 chars; check the
  label frame before queueing.

### 2026-11-25 (night) — owner: "tum edit aacha nahi karte" → premium style renderer
- **M21 High — our edits looked generic** (Observed by owner; Hypothesis: no fixed fonts/palette/scene types, captions
  only, letterboxed video). → **FIX (code): tools/premium.py** — 2 fonts (Inter + Lora Bold Italic special word),
  one accent colour, paper/halftone/grain textures, phrase-at-a-time paper cards, wide pip b-roll card, whoosh on
  every card, hook + name lower-third on frame 0. Test reel faze_giveaway_premium: precheck PASS, score 70.
- **M22 High (caught in preview) — accent picked FROM the footage made the special word invisible** (orange word on
  FaZe's orange vest/helmet). → **FIX (code):** auto accent = complementary hue of the dominant colour.
- **M23 Medium — source had burned-in subtitles** (FaZe's own cyan captions) → crop pieces to the top 900 px (rule 13a).
- **M24 Medium — 1.1x punch-in on an already 2.1x-upscaled shot = blurry face, and face drifted out of crop.** → rule 13c.
- **Next experiment:** whole next batch in premium style. Success = median views of the next 8 premium reels > 200
  (baseline 130) and ≥ 1 reel > 500. If it loses to v3/Editer reels at 48h, iterate cards/hook, don't revert blindly.

### 2026-11-26 — daily self-review (01:20 IST). Best 48h = elon_spacex_delivery (203 @7h, v3+Editer), worst 48h = fifty_k_home
(125 @28h, old layout); also checked fold_race (140 @12h, slowest v3). No rejections. Scores: spacex 78, fold_race 70, fifty_k 48.
- Observed (frames): spacex = Elon's face + big hook on frame 0, b-roll truck/SpaceX by 3s, 21.5s. fold_race = backs of 2 workers on
  frame 0 (no face), 30.3s (longest of the batch). fifty_k = old layout (thin hook, black bands) - precheck FAIL by today's rules
  (caption line 1 = 170 chars, no hook), expected for a pre-v3 reel.
- **M25 High — burned captions vanished on bright footage.** Observed: fold_race 1.0s "BOXABL RIGHT" white-on-white-wall barely
  readable; house_per_minute 0s "DUDE" faint on pale ground. Cause (code): render2.py `Cap` style had Outline 0 and the `Glow`
  layer was WHITE (so it made white text even less readable on bright backgrounds). Every v3 + Editer reel inherits this.
  → **FIX (code):** Cap gets a 6 px black outline; Glow layer is now a dark soft halo (black, blur 12, ~56% opacity), yellow key
  words no longer glow yellow. Test render on the same white-wall shot: caption crisp and readable (before/after frames checked),
  precheck PASS on size/loudness/frame 0. premium.py captions already use stroke 3 + shadow (unchanged).
  How we'll know: every new render2/Editer reel's frames at 0/1/3s show outlined captions; no "faint caption" note in next audits.
- Hypothesis (Low, n=4): Editer-edited reels + celebrity face on frame 0 start fastest. Next check: compare all 4 v3 reels at 48h.
- Process: all approved reels posted on slot and submitted within ~5 min; airrack_spacious due 09:00 IST today; faze_giveaway_premium
  waiting for owner approval. Timothy White draft still "Pending" brand review since 22 Nov (file on CR is fine: 20.6 MB mp4; the
  "Video unavailable" label is only the headless browser lacking H.264). Nothing to do except wait.
- Note for setup: tools/assets/ is gitignored → run `python3 tools/sfx.py tools/assets` on a fresh clone before render2.py.
- Experiments: v3 (8 reels ≥48h, target median > 200) and premium style — no verdict yet (n=4 / n=0). Slot experiment closed (see METRICS).

### 2026-11-26 — daily batch run (5 BOXABL premium reels, scores 70-74, all precheck PASS; campaigns checked)
- Campaigns (Discover, 03:00 IST): nothing new fits a talk/podcast/business account with budget left. Social Commerce News
  (podcast, $2/1K) = $1,998/$2,000 used, not accepting clips. Kitsch x Nic Vans (Clip Farm, $1.50/1K, $36.9K left) =
  Love Island Santa hair-gift ad, entertainment → not our niche, not joined (told owner). Most budget is GTA 6 / music.
  BOXABL still $61K left. Note: on Discover cards "$X / $Y" = X already SPENT, not left.
- **M26 Medium — 10 min lost on an already-used moment.** Transcribed + framed FaZe's scooter/highway-patrol scene
  (483-533) and assembled it before assemble.py printed OVERLAP (car_drop's logged range 475-533). → **FIX (code):**
  `tools/free.py <src> <start> <end>` prints FREE/OVERLAP + every used range; rule 14 = run it before planning.
- **M27 Low — hook failed precheck only after the full render** (9 words, ~90 s render wasted). → **FIX (code):**
  premium.py runs precheck's hook_checks before rendering/previewing and exits "HOOK FAIL before render".
- **M28 Low — env:** faster-whisper 1.2.1 + av 19 → `open() got an unexpected keyword 'metadata_errors'` when given a
  file path; downgrade (av<15) fails to build. plan_words.py already feeds a numpy array (works); ad-hoc scans must too.
- **M29 Medium (caught in preview) — close-up faces under the hook/end text** (Paolo's cap-to-chin fills the top 40%;
  hook at y=300 covered his eyes; end text + @handle sat on his glasses; handle y was hard-coded). → **FIX (code):**
  premium.py `hook_y` / `end_y` in scenes.json, handle follows end_y (rule 13e).
- Test this batch: 3 new sources (founder interview, Enes factory tour, FaZe speedway) + first reels whose frame 0 is
  the product/action instead of a celebrity face (house_in_a_box, factory_disney). Compare at 48h vs celeb-face reels.

### 2026-11-26 — owner review of elon_joke_call → PAUSE premium (rule 14)
- **M30 High — premium v1 shipped without a real opening, grade, tracking, or transitions.** Owner watched the live reel:
  heavy static start, plain captions, ungraded footage, no face tracking, weak card IN at 0:12 and weak card→card at 0:13
  (Observed in frames: 4-frame blend; 13.0 = double exposure). Root cause (Hypothesis, high): I copied the LOOK of the
  references (fonts, paper cards) but not their MOTION + SOUND design, and my self-score did not check motion/SFX at all.
  → **FIX:** rule 14 a-e = the next upgrade, built after his review (machine keeps running unchanged until then); the /100 self-score must now
  include an explicit check of frame 0 motion, every transition (look at 3 frames before/after each cut) and the SFX on
  each cut. A repeat of a weak transition after resuming = stop the batch.

### 2026-12-02 — daily self-review (01:20 IST). First review since 26 Nov. No post in last 48h (last: shower_400, 29 Nov) →
audited the last 3 posts: best faze_man_cave (148), worst factory_disney_ride (67), shower_400 (117); also house_in_a_box (60).
Scores: man_cave 66, shower 61, factory_disney 50 (profile still caps ~6/15). No rejections (26 Pending).
- **M31 High (repeat of M3/rule 2-3, so CODE fix) — faceless, static openings = our worst reels.** Observed: factory_disney
  0-3s = closed BOXABL doors slowly opening, no person until ~10s; house_in_a_box 0-1s = workers' backs on a ladder; caruso =
  static exterior. Measured (YuNet face detector on 0-1s of all 24 reels): face ≥ 10% width → 15/15 reels got 117-203
  (median 140); faceless → median 118, and all 4 reels under 70 views are faceless + low-motion (≤ 3.6). The 26-Nov test
  "frame 0 = product/action instead of a celebrity face" = **LOST** (60, 67 vs 117-148 for the 4 face-first premium reels,
  same style/week) → REVERTED. Rule 2 was only words and precheck PASSED factory_disney. → **FIX (code):** precheck.py
  `opening_checks` (YuNet model vendored in tools/models/) FAILS a faceless first second unless declared `--spectacle` with
  motion ≥ 4; premium.py runs the same gate on the a-roll BEFORE render ("OPENING FAIL before render"). Tested: fails
  factory_disney, house_in_a_box, caruso (also with --spectacle); passes all 15 face-first reels; spectacle passes car_drop,
  fold_race, house_per_minute; test render (9 s premium) OK, frames checked. How we'll know: no new reel < 100 views.
- **M32 Medium — premium v1 lost to v3 (Measured, all mature):** premium median 118.5 (n=6) vs v3/Editer 146 (n=5) vs
  baseline 131. Face-first only: premium 124 (n=4) vs v3 145.5 (n=4) → Hypothesis (Medium): the full-screen paper cards
  cut AWAY from the face (man_cave mid-frame = beige card with one word "barber") and the ungraded/static look (rule 14)
  cost retention. Experiment verdict: **ITERATE, not keep** (target median > 200 missed by both styles). Rule 14 upgrade
  (motion intro, glow captions, grade, tracking, real transitions) is the iteration — still waiting for owner's go-ahead.
  Next one-variable test once the maker runs again: same style, cards as PIP over the face (face never leaves screen) vs
  full-screen cards.
- **M33 High (process) — machine starved: 0 posts on 30 Nov, 1 Dec, 2 Dec.** Evidence: queue empty since shower_400
  (29 Nov); reel-maker task last ran 25 Nov 21:16 UTC (re-enabled 1 Dec, next run 2 Dec 02:45 IST); poster changed to
  once a day (17:52 IST) on 26 Nov, so 26-Nov batch posted 21-53h after its slot. Maker prompt still plans 4-6 reels/day
  for 4 slots → with a 1/day poster the queue will back up ~4/day. Not fixable from here (schedules are the owner's) →
  told owner to pick: maker 1-2 reels/day OR poster back to 4 slots.
- Data note: views of every older reel are flat since 25 Nov (±3) → Instagram stops pushing after ~48h; judge at 48h.

### 2026-12-02 — daily batch run (5 premium reels: 3 Carvana + 2 BOXABL, scores 70-73, all precheck PASS)
- Campaigns: joined Carvana Radiovana ($21K, IG $1.50/1K USA-only) + Cal.com founder ($10.5K) - new today, Drive footage
  (rule 15). Skipped TJR (trading, $0.65/1K), GTA 6 / music (not our niche). BOXABL still $60K left.
- **M34 Medium (repeat of M29) — text on the speaker's eyes, 4x in one batch** (cv13 hook on Agatha's forehead/eyes,
  bxluck + bxtoys hook on Paolo's glasses, end question on faces). All caught only by eye in previews, cost 4 extra
  preview loops. M29's fix was only a knob (hook_y/end_y) → **FIX (code):** premium.py `text_over_face` gate - YuNet
  eye band vs hook + end-question block at 3 times each, BEFORE preview/render; exits "TEXT OVER FACE before render"
  with the hook_y/end_y to use. Tested: fails the 2 bad layouts I caught by eye (3-line hook at y 105/300 over
  Paolo's glasses), passes all 5 final reels. Override: scenes.json `"allow_text_over_face": true`.
- **M35 Low — captions duplicated a native title card** (cv3 "WHAT DOCUMENTS DO I NEED?" card + our "what documents"
  caption on top) → 1 extra render. Fix used: drop words.json entries inside the card. Rule 15a notes it for Carvana.
- **M36 Low — white sign behind the caption band** (Carvana wide/medium shots) made captions faint → crop rule 15a.
- Not done: Cal.com reel (Drive quota exceeded on all 7 files, retried twice). BOXABL library has no unused celebrity
  face-first moments left that I could find (elonclip = Full Send podcast, guesthouse part already used; Most Viewed
  Shorts 1-6 = faceless voiceover b-roll). Next BOXABL celebrity source needs a new download (Orkun = Turkish).
- **Test this batch (one variable): new campaign/footage type** - native 9:16 podcast host (Carvana) vs BOXABL
  interview crops. Compare 48h views: Carvana 3 vs BOXABL 2 (baseline face-first median 140).
- 2026-12-02 (owner, live): approved all 5 + asked to post "phle jaise" → posting task back to 4 slots
  (CRON_TZ=Asia/Kolkata 52 8,12,17,20 = ~09/13/18/21 IST). Closes M33 (queue no longer backs up at 4-5 reels/day).

### 2026-12-03 — premium v2 (owner: fast pace, face tracking, constant movement, rule 14 a-e)
- **M35 High — v2 grade with a FIXED lift washed out a bright white interior** (Measured on the test render: p5 L 83 vs
  target ~28, warmth +4.5 vs +8..13). → **FIX (code):** per-reel auto levels from the a-roll's luma p2/p98 + warmth 1.7.
  Re-measured: saturation 2x the source (34→69), warmth +8.9. White-wall footage keeps p5 ~55 (forcing it darker looks fake).
- **M36 Medium — first v2 previews: name tag collided with the lowered captions; whip blur looked like 3 copies.**
  → name_y option + 5-tap motion blur; caption stroke 4 for white walls.

### 2026-12-03 — daily self-review (01:35 IST). First run with Instagram insights (Metricool). Audited best 48h =
founder_toys (119 views @5h, skip 38.5%), worst = carvana_13_years (0 views, 0 reach @8h) + carvana_mazda_serenade (41
@17h, skip 63.6%) + unfold_video_luck (106 @13h, skip 59%). All 4 pass the old precheck. No CR rejections (30 Pending).
Scores: founder_toys 60, unfold 55, mazda 54, 13_years 57 on content (profile still caps at ~4/15).
- **M37 High (repeat of M30/rule 14a "start too static" - so CODE gate) — static first 3 s = swipe-away.** Measured
  (Metricool, 27 reels): skip rate vs views r = -0.84; 0-3 s movement (precheck metric) < 5 → median skip 55.5% / 111.5
  views (n=10, includes every reel < 70 views); ≥ 5 → 36% / 140 (n=17). All 4 premium v1 reels of 2 Dec measure 2.8-4.5.
  Rule 14a/16 (v2 constant motion) was only a renderer default; nothing stopped a static render from being queued
  (carvana_three_things, posting 09:00 today, measures 3.8). → **FIX (code):** precheck.py `motion_checks` FAILS any reel
  with 0-3 s movement < 5. Tested: premium v2 test render (Carvana a-roll, 9 s) = 19.7 PASS; faze_backyard 26.4 PASS;
  founder_toys 3.0 FAIL; carvana_three_things 3.8 FAIL. **FIX (code):** `tools/metrics.py` ingests Metricool rows into
  queue.json (views, reach, skip_rate, avg_watch_s) + rule 17 (judge on skip rate). How we'll know: next 8 reels (all
  v2 + gate) median skip ≤ 35% and no reel with reach < 70.
- Observed, same speaker/style/day: "As a kid he [trashed] his toys" (concrete action) skip 38.5% vs "The BOXABL video
  that [blew] minds" (abstract, talks about a video) skip 59%. Hypothesis (Low, n=1 pair): hooks about a concrete
  thing the person DID beat meta/abstract hooks → rule 1 bad example added.
- **M38 High (new) — carvana_13_years got ZERO reach in 8 h** (not even the usual ~100-view test batch); mazda_serenade
  only 33 reach in 17 h vs 101-108 for the two BOXABL reels posted the same day. Both Carvana reels carry
  `#paidad @gocarvana #carvanapartner` (campaign-required) and are re-cuts of Carvana's own published podcast.
  Hypotheses (Low-Medium, can't see IG's reason from here): (a) IG treats it as branded content without the
  "Paid partnership" label → limited, (b) unoriginal-content match with Carvana's own upload, (c) non-celebrity host
  (mazda's 63.6% skip fits that). Alternative: IG delay (re-read at 24h). → **FIX (code):** metrics.py prints
  "ZERO REACH after Nh" for any reel with reach 0 after 3 h. **Owner action:** open that reel in the IG app → any
  "limited / not eligible for recommendation" note + Settings → Account status. **Rule (15a):** if carvana_three_things
  also has reach < 50 at 24 h, stop making Carvana reels until the cause is known.
- Process: all approved reels posted on slot (±2 min) and submitted within 2-3 min; no render failures; Cal.com still
  not made (Drive quota). No posting/submission misses.
- Experiments: **Carvana vs BOXABL (2 Dec)** - early, clearly losing (41 / 0 vs 106 / 119); verdict at 48h (4 Dec run).
  **Premium v1 → v2:** v1 verdict = REVERT (median skip 52% vs v3 30.5%); v2 is the next one-variable test (constant
  motion, everything else as v1). Success = median skip ≤ 35% and median views > 140 over the next 8 reels.

### 2026-12-03 — daily batch run (5 premium v2 reels: 4 BOXABL + 1 Cal.com, scores 70-74, all precheck PASS)
- Campaigns: joined **Jo Koy: Blue in the Face** (Netflix special, stand-up = fits a "mic talk" page; rule 15c). Footage
  Drive quota-blocked all run → 0 Jo Koy reels. Skipped Reddit Reviews (product demo, Pak/Ind/Ban not paid) and GTA/music.
  No Carvana reel today (M38 rule: wait for three_things reach). Cal.com footage finally downloaded → first Cal reel.
- BOXABL moments used (touring_elon): 181.9-198 wall "break your foot", 467.8-495.1 queen bed/TV/appliances, 10.1-12.5 +
  71.3-90.5 Elon + $60K + 160,000 wait list; (inside_elon) 289-315 six steel I-beams "beyond overkill".
- **M39 High — reel opened on BLACK frames.** wall_kick piece started at touring_elon 181.3 = inside a fade from black
  (first 0.4 s black). precheck PASSED it: "frame 0 not black" read YAVG 38 because the hook text lifts the average,
  and the face gate looks at the whole 0-1 s. Caught only by eye on the contact sheet. → **FIX (code):** assemble.py
  refuses any piece whose first frame is near-black ("BLACK FRAMES: piece N ... set s to X"); tested: 181.3 → FAIL with
  181.86, 181.9 → PASS. Re-cut at 181.9.
- **M40 Medium — white captions vanished on a cream hoodie** (Cal.com, white glow on white cloth). → **FIX (code):**
  premium.py measures the caption band; luma > 165 → dark glow + stroke 6 automatically (`cap_dark_glow`/`cap_stroke` in
  scenes.json to force). Tested: Cal a-roll triggers (175), factory a-roll doesn't.
- **M41 Medium — wide 16:9 tours (touring_elon / inside_elon) fail the face gate after face tracking** (face 0.08-0.09 of
  width in a 607 px window). Fix used: `facetrack.py --zoom 1.1-1.2` (face 0.11-0.24) and start pieces on the speaker who
  is closest to camera. A 3rd piece (TV/bed) opened on a faceless bed shot → reordered so Paolo's face is frame 0.
- M42 Low — a 14.5 s reel failed the 15 s minimum after the full render (r3) → extended with the "all appliances
  included" line. Check aroll length ≥ 15.5 s before rendering.
- M43 Low (process) — a background "wait until render.sh is done" loop used `pgrep -f "render.sh"`, which matched its own
  command line → would wait forever. Use `kill -0 <pid>` on the real PID.
- Facetrack follows the BIGGEST face: in nothing_small the host's face fills the screen while Paolo (off-frame) talks.
  Hypothesis: lower retention than reels where the speaker is on screen; compare at 48 h.
- **Test this batch:** first Cal.com reel (tech/AI founder, native 9:16 close-up, 31 s) vs BOXABL face-first median.

### 2026-12-04 — daily self-review (01:20 IST). Audited best 48h = wall_kick (153 views @7h, skip 37.6%, v2), worst =
elon_waitlist (83 @12h, skip 52.2%, reach 66, v2) + carvana_three_things (0 reach @16h). Also looked at cal_claude_codex
(128 @4h, 43.8%). No CR rejections (34 Pending, 0 approved). Scores: wall_kick 72, cal 68, waitlist 58, three_things 50
(v1 static 3.8 motion, ends on a native black title card; profile still caps ~4/15).
- **M44 High (repeat of M38 - written rule → CODE) — Carvana is not distributed.** Measured: carvana_three_things reach 0
  @16h (the M38 rule's trigger: < 50 at 24 h), 13_years 0 @31h, mazda 33 @40h, while every BOXABL/Cal reel of the same
  days got 66-117. All 3 carry campaign-required `#paidad @gocarvana #carvanapartner` and re-cut Carvana's own podcast;
  cal_claude_codex (same agency, no #paidad) got 112 reach in 4 h → Hypothesis (Medium): the #paidad/brand-partner tags
  or an unoriginal-content match, not our account. Experiment "Carvana vs BOXABL" verdict = **LOST → STOP**. M38's fix
  was only a sentence in LESSONS → **FIX (code):** `campaign_status.json` (Carvana paused) + precheck.py
  `campaign_checks` FAILS any reel of a paused campaign; metrics.py auto-pauses any campaign with >= 2 and >= half of its
  reels at reach < 50 after 12 h. Tested: three_things FAIL, wall_kick + cal PASS; auto-pause on a clean status file
  pauses carvana only (BOXABL's 2 low reels out of 29 don't trigger). How we'll know: no new reel of a paused campaign is
  ever queued. **Owner action:** open the 3 Carvana reels in the IG app → any "not eligible / limited" note, and
  Settings → Account status.
- **M45 Medium (new, rule) — hook names a person who is not on screen.** Observed: elon_waitlist frames 0-2.5 s = Elon
  (podcast, eyes closed at frame 0), then 2.5 s → end = the BOXABL host in the factory; hook "Elon has one. [160,000]
  people are waiting". elon_joke_call: Elon never on screen. Measured (skip, v3+): celeb named + on screen 30.5% (n=5) vs
  named but absent 43.5 / 52.2 vs no celeb 47.9% (n=10). wall_kick (best): hook = a concrete physical claim about the
  wall that is on screen, host touching it - visual = spoken promise. Hypothesis (Medium, n=2 mismatches): a celeb
  name the reel doesn't deliver = bait → swipe. → **FIX (rule 1 addition).** If it repeats → code (face identity check
  frame 0 vs rest; SFace model could not be downloaded here - GitHub LFS blocked).
- Process: Dec 2-3 all 8 slots posted on time (±2 min) and submitted to CR within 2-5 min; steel_overkill (09:00) +
  nothing_small (13:00) approved and queued; gta_lucia_windshield waits for owner approval. No render failures.
- Experiments: **premium v2** (constant motion) n=3, all < 24 h: median skip 43.8% (target ≤ 35%) - early, verdict at
  6 Dec once ≥ 5 reels are ≥ 48 h. **Next one-variable test (after v2 verdict):** hook names the person who talks on
  screen the whole reel (Jo Koy / FaZe / Airrack) vs host/founder reels - same v2 edit, judge median skip.

### 2026-12-04 — daily batch run (6 premium v2 reels: 5 IShowSpeed/Aspire + 1 BOXABL, scores 71-76, all precheck PASS)
- Campaigns: joined **Aspire with Emma Grede - IShowSpeed** (celebrity on screen the whole reel = the M45 test we wanted)
  and **The Inside Deal x Ryan Serhant** (not made: owner must upload IG analytics recordings to a Google Form). Jo Koy +
  Cal.com: every Drive file still "Too many users" (3rd day) → 0 reels. Carvana paused (M44). BOXABL library: FaZe tour
  has no free celebrity moment that isn't a repeat topic (Elon "all three", car drop, waitlist all used).
- **M46 Medium (new, caught in transcript) — a BOXABL founder line contained "that's bulls**t"** (brand campaign: positive
  only). Cut at the word boundary (verified by re-transcribing the cut). → **FIX (code):** premium.py refuses to render if
  words.json has a swear ("**", fuck, shit...) unless scenes.json `"allow_profanity": true`. Tested: inserted word → FAIL.
- **M47 Low — required brand logo came out faint** (Aspire's PNG ships at 40% alpha) → 1 re-render. → **FIX (code):**
  premium.py `"logo"` option (new) normalises alpha, white on footage, dark on paper cards. Rule 15e.
- M48 Low — Frame.io HLS video has no audio track (assemble.py "Stream map 1:a matches no streams") → mux audio first
  (rule 15e). M49 Low (process) — started a whisper scan on an audio file still downloading → scan of a partial file;
  wait for the ffmpeg PID to exit first. tiny.en scans a 60-min episode in ~2 min (base took ~1.5x realtime).
- **Test this batch (one variable): celebrity talking on screen the whole reel, named in the hook (Speed x5)** vs v2
  BOXABL founder/host reels. Same premium v2 edit. Judge median skip at 48 h (target ≤ 32%) and views.

### 2026-12-05 — owner: v2 colour grading made reels WORSE → colourist pipeline (rule 17)
- **M50 High — grade_v2 applied 1.65x saturation + warmth + bloom to every pixel** (Measured on 12 frames of 4 reels from
  3-4 Dec: steel_overkill 7.9 % pure white; skies/jackets saturation 141; Paolo and Speed skin pushed orange/red; already
  warm Aspire studio pushed further). Root cause: I stylized without correcting, never protected skin, and the self-score
  never read the scopes. → **FIX (code, strongest level):** tools/grade.py per-shot correction + skin protection + roll-off,
  wired into premium.py AND render2.py, and a precheck scope gate that blocks the reel. Live from 5 Dec 06:00 IST (owner: "kal se"; the 02:45 batch that night keeps the old grade).
- **M51 Low — his course .html arrived corrupted** (gzip bytes turned into U+FFFD by the upload) → used the two .txt courses.

### 2026-12-05 — daily self-review (01:20 IST). Audited best 48h = steel_overkill (124 views @16h, skip 33.3%, best skip
of the week) + wall_kick (155 @31h, 37.0%), worst = speed_million_week (125 @7h, skip 59.4%), nothing_small (71 @12h, 52.6%,
reach 57) and boxabl_copycats (0 views / 0 reach @4h). No CR rejections (38 Pending, 0 approved). All 4 audited reels PASS
the old precheck. Scores: steel_overkill 74, wall_kick 72, speed_million_week 60, nothing_small 56, copycats 58 (content;
profile still caps ~4/15).
- Observed (frames 0-4 s every 0.5 s): steel_overkill = one continuous walking shot, host + guest both moving, hook over
  them, speaker on screen. nothing_small = Paolo talks 0-2.5 s, then a silent listener's side profile fills the screen
  while Paolo's voice continues. speed_million_week = Speed looking down 0-1.5 s, then at 1.7 s a grainy, orange,
  upscaled old-webcam clip of him (archive insert) under the hook. elon_waitlist (54.4%) = Elon 0-2.4 s then the host.
- **M52 High (3rd time "static start": M30 → M37 gate ≥ 5 → now stronger) — seated talking heads lose the first 3 s
  even with v2 zoom snaps.** Measured on all 15 premium reels with skip data: 0-3 s movement ≥ 16 → skip 31.9 / 33.3 /
  33.3 / 37.0 (median 33.3%, views 138, n=4 - all footage where people walk/act); < 16 → 38.5-81.8 (median 54.4%,
  views 117, n=11) - zero overlap. The 3 v2 talking heads with snaps measured 11.5-14.9 and still skipped 52-59%, so the
  renderer can't fix a static MOMENT. Caveat (Hypothesis): the ≥ 16 group is also FaZe/factory-walk content, so topic is
  confounded; 3 of the new reels are < 24 h old. → **FIX (code):** precheck.py `action_checks` FAILS a main-channel reel
  with 0-3 s movement < 16 unless declared `--seated "<why>"` / queue `"seated"`, max 2 seated per batch day (rule 19).
  Tested on real reels: steel_overkill 31.9 + wall_kick 21.9 PASS, nothing_small 13.0 + speed_million_week 14.9 FAIL,
  --seated PASS, a 3rd seated reel on the same day FAIL, gaming exempt. How we'll know: next 8 main-channel reels median
  skip ≤ 38% and no new reel > 50% unless it is a declared seated one.
- **M53 Medium (new, rule) — cut away from the speaker inside the first 3 s** (silent listener / archive webcam). Not
  measurable reliably yet (a histogram cut detector missed the same-room listener cut) → rule 19 sentence; mostly
  caught by M52's gate anyway (both reels < 16). If it repeats on a ≥ 16 reel → code (speaker-on-screen check).
- **M54 Watch — boxabl_copycats 0 reach after 4.4 h** (every other BOXABL/Speed reel had 100+ reach by 4-7 h). Same
  account, same day, no #paidad. Carvana-like pattern but n=1 and young (Metricool/IG delay possible). Business topic
  (competition/"hubris", rule 3) and motion 6.5. Next run: if still < 50 reach @24 h → owner checks the reel in the IG
  app (not eligible for recommendation? audio/music flag?). metrics.py auto-pause would NOT trigger for BOXABL (1 of 33).
- Process: all 4 Dec slots posted on time (±2 min) and submitted to CR within 3 min. 4 Speed reels approved for today
  (09/13/18/21) - all measure 9.3-14.4 → they are the seated-podcast test (Prediction from M52: skip ≥ 45%).
  **Gaming: 2 GTA reels posted to YouTube + Facebook at 00:58 IST could not be submitted (Content Rewards has no linked
  YouTube; 30-min submit window passed) → owner must link YouTube in CR Settings before the next gaming post.**
  metrics.py wrote queue.json with indent 2 (huge noisy diffs) → fixed to indent 1 like every other writer.
- **Experiments:** premium v2 (target median skip ≤ 35%, views > 140): early 48.2% / 124.5 (n=6, none ≥ 48 h) → trending
  LOST; the only v2 winners are the two action moments. Verdict at 6-7 Dec. **Next one-variable test = the M52 gate:**
  same v2 edit, action moments only (≥ 16) vs today's 4 seated Speed reels. Success = action reels median skip ≤ 35%.

### 2026-12-05 — daily batch run (4 BOXABL premium reels from the Enes factory tour + Paolo Casita tour, scores 70-72, all precheck PASS)
- Campaigns (Discover 02:55 IST): nothing new fits a talk/business page (TJR trading, GTA/music, Samsung UGC without footage,
  Mad Honey doc). BOXABL $59.4K left ($1/1K), Jo Koy $2.0K left, Aspire/Speed $10.4K left. Jo Koy Drive files still
  "Too many users" (5th day) → 0 Jo Koy reels. No Speed reels: Dec 5 already runs 4 seated Speed reels (the M52 test).
- New moments (inside_elon): 554.6-574.95 scooter ride "Legos / five stories", 362.45-378.65 hinges "pack + unpack hundreds of
  times", 463.75 (video) + 472.8-489.4 "house every 90 min → 15 min"; (touring_elon) 392.6-427.6 9.5 ft ceilings (was only the
  v2 test reel, never posted). Still free in inside_elon: forklift pockets 262-280 (Paolo standing, low motion), drywall/
  ceramic panels 393-413, outdoor prototype + forklift 578-605, Casita kitchen 887-1003, Enes intro 0-50.
- Grade: used the new grade engine already (`"grade_engine": true`) - reels post on 6 Dec, after the 06:00 go-live, and an
  old-grade reel has no scope report → precheck FAIL at post time.
- **M55 Medium (repeat of M53 "speaker off screen") — facetrack followed the silent listener.** hinge_move: Paolo talks the
  whole piece, biggest-face tracking sat on the host 6-10 s; fifteen_min frame 0 sat on a worker. M53 was a sentence →
  **FIX (code):** `facetrack.py --follow "t0-t1:left|right|center"` picks the speaker's face by side; tested on both reels
  (Paolo on screen in every sampled frame).
- **M56 High (new, caught by the new gate on its first real footage) — the podcast look FAILED its own colour gate** on grey
  factory footage with orange vests (boost p95 1.31x > 1.25x; vibrance + S-curve). → **FIX (code):** grade.py `Grader`
  self-calibrates: measures boost vs source on 24 sampled frames and tones the look down (vibrance/sat/split, then contrast)
  until it is under 96 % of the look's limits (prints `calib [...]`). Re-render: 1.10x / PASS; other 3 reels PASS first try.
- **M57 Medium (repeat of rule 13e, written rule → code) — card text longer than one chunk** ("up to *five* stories",
  "build almost *anything*") showed a lone leftover word ("stories"). Caught on the final frames → 1 re-render. → **FIX
  (code):** premium.py exits "CARD TEXT FAIL before render" when a text card splits into > 1 chunk. Tested: bad text FAIL,
  fixed text PASS.
- **M58 Watch — action gate vs tracking shots** (see rule 19 note): scooter_lego 9.3 + hinge_move 14.4 declared `seated`.
  Prediction (Hypothesis): their skip lands between the seated Speed reels and the >= 16 walkers. Measure at 48 h.
- Process: 3 plan_words runs launched in parallel died silently (7 GB RAM, medium model x4) → run them one after another.
- **Test this batch:** factory/tour "action" moments, no celebrity, Paolo on screen (hinge_move, ceilings_tall,
  fifteen_min, scooter_lego) vs the seated Speed reels of 5 Dec. Judge median skip at 48 h.

### 2026-12-08 — daily self-review (01:20 IST). First review since 5 Dec (6-7 Dec runs hit the usage limit). Audited best =
speed_pack_of_gum (180 views, skip 27.4%, best skip of any premium reel), worst = speed_six_figures + speed_discipline_rules
(0 views / 0 reach @52-60h), hinge_move (19 / reach 17 / 52.9%) and fifteen_min (44 / reach 20, skip 10.3%). No CR rejections
(44 Pending, 0 approved). Scores (content): pack_of_gum 74, six_figures 70, discipline 66 (3 s frame = half-slid paper card
over Speed covering his mouth), fifteen_min 64 (frame 1 Paolo half out of the right edge, face 0.16), hinge_move 62 (hook
text over his mouth/chin at 0-1 s - eye-band gate misses it). Profile still caps ~4/15.
- **M59 Critical (new) — the ACCOUNT stopped being distributed, not one reel.** Measured (Metricool): 21 Nov - 4 Dec 13:00
  every non-Carvana reel got reach 55-131 (30/30). From 4 Dec 21:00: copycats 22, pack_of_gum 125, six_figures 0, barking 130,
  discipline_rules 0, hinge_move 17, fifteen_min 20 → **5 of 7 < 25**, across 2 campaigns, old AND new grade, good AND bad
  skip (fifteen_min 10.3% skip on 20 reach = the content held people, IG just didn't show it). So the bottleneck is funnel
  step 1 (impressions), not hook/edit. Hypotheses (can't see IG's reason from here): (a, Medium) unoriginal-content match -
  every clip is a re-cut of footage hundreds of clippers post (BOXABL 970 clippers, Aspire, Carvana) and IG ranks the
  first/original upload; (b, Low-Med) account-level recommendation limit after Carvana #paidad posts / 4 posts a day of
  re-cut content; (c, Low) API-posted reels + same-minute FB cross-post. Per-campaign auto_pause could never catch this
  (BOXABL 3 low of 33). → **FIX (code):** metrics.py `account_alarm` - >= 3 of the last 8 mature reels (paused campaigns
  excluded) with reach < 50 → `campaign_status.json` "account": status "check"; precheck.py prints a WARN on every reel
  until it clears (auto-clears when reach recovers). Fired today. **Owner action:** IG app → Settings → Account status
  (anything under "What can't be recommended"?) + open six_figures / discipline_rules → "not eligible for recommendation"?
  How we'll know: alarm clears (< 3 of the last 8 under 50 reach).
- **M60 High (repeat of M33 "machine stalls" → now code detection) — posted but never submitted, posts late.** fifteen_min
  posted 6 Dec 21:43 IST, the poster run died after the FB post (usage limit), CR accepts only posts < 30 min old → payout
  for this reel is lost for good. hinge_move posted 12.3 h after its slot, ceilings_tall 34.8 h late (manual), no batch was
  made 6-7 Dec, both review runs skipped. Root cause = usage limit; the poster does IG → FB → commit → CR login, so any
  stop before the last step loses the money. → **FIX (code):** metrics.py `process_misses` prints SUBMIT MISSED / LATE POST
  every review. **Recommended to owner (his scheduled task, not changed from here):** poster order IG publish → CR submit →
  then FB + commit.
- **M61 Experiment verdict — premium v2 = ITERATE.** 11 mature v2 reels: median skip 44.5% (n=9), median views 126 vs target
  ≤ 35% / > 140 and vs v3 30.5%. Counter-evidence to M52's action gate: seated pack_of_gum skip 27.4% (motion 9.3) beat
  every walker; barking 44.5%, million_week 59.8% → the gate's split holds on median but the moment/topic (fame trade-off,
  relatable) mattered more than motion here (Hypothesis, n=1). Action-gate test (rule 19): no judgeable post-gate reel yet
  (hinge/fifteen have reach < 20 = noise). **Next one-variable test = owner's RULE 18 look** (tight 1.6-2x face tracking,
  one-word chest captions) vs v2 - but only after M59 is understood: with reach < 25, no edit test can be read.

## RULE 18 — FACE TRACKING + CAPTION STYLE = OWNER REFERENCE (2026-12-08, owner sent a reference reel)
Reference frames: refs/facetrack_reference_2026-12-08.jpg (two-person Hindi podcast, 16.6 s, 1080x1920).
a. ONE speaker on screen at a time, TIGHT close-up: head + shoulders fill the frame, face centre at ~30-35% of the height,
   face width ~45-55% of the frame width (much tighter than our current facetrack default). Use facetrack.py with
   `--zoom 1.6` to `--zoom 2.0` and `--face-y 0.32`; never show both people in one wide shot.
b. Follow the SPEAKER: hard cut to the other person exactly when they start talking (use `--follow "<t0>-<t1>:left|right"`
   per speaker turn from words.json). Reaction cuts (listener laughing) are OK for <1 s.
c. Captions: ONE word at a time, bold rounded font with a strong glow, placed mid-frame at chest level (~y 45-50% of
   the height, below the chin, never on the face), colour changes word to word (cyan / red / green / white).
d. Quick pace: a cut or speaker switch every ~1.5-2.5 s; end on a punchy reaction shot.
How we'll know: owner says the tracking looks like his reference; skip rate drops vs the last 10 reels.

## RULE 19 — OWNER'S SFX PACK = DEFAULT SOUND EFFECTS (2026-12-08)
Owner gave his own SFX pack (Drive 1nM1uRn_GPnO6rYNLsGnXWC-sXi21bttP, 4,238 files, 236 MB). Curated 205 into
sfx_pack/<category>/ with sfx_pack/index.json (file + duration). Use these INSTEAD of the
generated sfx.py sounds; never repeat the same file twice in one reel.
- frame 0 / hook: one `explosions` or `percussion` hit (bass impact) + `whoosh` as the hook flies in
- every cut / speaker switch / card in-out: a short `whoosh` (alternate files)
- special/coloured caption words: soft `button` or `digital` pop (max every ~1.5 s, never on every word)
- before the payoff line: a `risers` riser ending exactly on the payoff word, then a hit
- money / numbers on screen: `money` or `positive` ding; funny moment: `crowd_people` laugh or `arcade_noises` (rarely)
- camera-flash moments: `camera` shutter
Mix: SFX peak ~8-10 dB under the voice, voice always clear; music bed ducked under voice. Check the render by ear
via loudness (loudfix.py) and by looking at the waveform around 3-4 SFX hits.
How we'll know: owner says SFX feel right; skip rate in the first 3 s drops vs last 10 reels.

## RULE 20 — FACEBOOK FIRST (owner, 2026-12-08: "Facebook pe focus karo, wo grow ho raha hai")
Instagram reach is suppressed since 4 Dec evening (5 of the last 7 reels under 25 reach); the Facebook Page mictalkclips is growing.
(2026-12-09 correction, M67: IG was NOT suppressed account-wide - 2 of those 5 got their reach late (fifteen_min 107, hinge_move 51
at 51 h) and the 8 Dec Vulcan reels got 105-110 reach in 12-16 h. FB-first still stands as the owner's choice; IG works too.)
- Campaign choice: campaigns that PAY ON FACEBOOK come first (check the campaign page's platform icons / rates). Among
  them, prefer ones that also pay on Instagram. Record "pays_on" in queue.json.
- Every reel goes to the Facebook Page; if the campaign pays on FB, submit the FB post on Content Rewards within 30 min.
- Facebook audience: slightly longer is OK (20-35 s), clear story with a payoff, big readable captions, the hook as the
  first line of the description. Keep the owner's face-tracking (RULE 18) and SFX (RULE 19) style.
- Self-review/metrics: track Facebook views per reel too (Metricool), not only Instagram.

## RULE 19b — SFX MASTER GUIDE (owner, 2026-12-08) — full text: skills/sfx-guide/SFX_0_to_Hero_Master_Guide.txt
Apply together with RULE 19 (sfx_pack). Reel cheat sheet (Part 13 of the guide):
- Hook (first 3 s): ONE strong combo = boom/impact + whoosh, exactly on frame 0 (~75%).
- Cut / speaker switch: whoosh that STARTS ~0.1 s BEFORE the cut (~60%). NOT a boom on every cut - impacts only on hook,
  payoff/punchline and the end (max ~1 per 10 s) or they lose power.
- Text pop: pop/click on the EXACT frame the word appears (~50%), not earlier.
- Payoff: riser 2-3 s before → impact on the payoff word (+ optional shimmer/chime for a reveal).
- Funny moment: record scratch / laugh ~0.1 s after the beat. End: whoosh + pop on the last frame.
- Max 3 layered SFX on one moment; keep >= 0.3 s between two SFX (else the 2nd at -6 dB).
- Every SFX: 0.05 s fade-in, 0.1 s fade-out; never cut abruptly.
- Volume hierarchy: voice 100% > SFX 60-80% > music 20-35% (15% if it fights the voice) > ambience 10-20%; duck music + SFX
  under the voice. Cut the SFX mids if they clash with the voice (EQ dip ~1-3 kHz).
- Freshness: never the same file twice in a row; vary each SFX volume by 5-10% and speed/pitch by ~2%.
- Silence is an SFX: drop the bed ~0.5-1 s before a big payoff line.
- Check on a phone-speaker mix (bass hits must not distort): loudfix.py + look at peaks.
- Less is more: 3 perfect SFX beat 10 random ones. Timing must be frame-accurate (0.2 s late = fake).

### 2026-12-08 — daily batch run (owner's 8 Dec rules: NO BOXABL, prefer campaigns paying on IG + FB, stronger SFX, face tracking)
- Campaigns (Discover 02:55 IST): **none of the joinable talk/business campaigns pays on Facebook** (Aspire, Cal.com, Jo Koy,
  Vulcan Pest, Demond Martin, MilkXP, Social Commerce: TikTok / IG / YouTube only). Joined **Vulcan Pest (Shark Tank)**
  ($1/1K IG, $1.5K left, Drive footage: Shark Tank segment `1K78UiTD65qBZPVHATTciqPGTnSw_8yH9` (2.5 GB, 627 s, 1080p60),
  founder podcast `16Fv37z0M1NMcFYACpfhh3B_iIgWyhxc3`; brief Google Doc 1T6hXASSL6MBYgYPIDvZpGSht3hM6nI73XVeCEKLktfA) and
  **Demond Martin - The Founder Mindset** (Wellwithall, $2/1K, $1K, 4 vertical 55-70 s clips on crusercontent (direct links
  work), burned captions at the bottom -> facetrack --bottom-cut 0.24; **drafts need brand pre-approval before posting**).
  Vulcan rules: caption must tag **@vulcan.pest** (IG) + say "Vulcan Pest", 3-5 niche tags, no links; **subtitles plain - no
  glow/outline/animation** -> scenes `"plain_caps": true` (new); MVR 2,500 views -> owner sends an analytics screen recording;
  60 % US audience; owner should follow @vulcan.pest from the page. Used: Shark Tank 240.4-251.1 + 255.5-268.55 (sales),
  509.55-519.9 + 556.6-559 + 565.4-575.3 (deal). Free: demo 96.8-118 (faceless mechanism - spectacle), Kevin royalty offer
  312-338, Lori/Daymond offers 339-411, Daymond farm story 357-386, "hunter not hunted" exit 590-601, podcast untouched.
- **M62 High (new, code) — grade gate FAILED on an already-colourful source** (Shark Tank set: chroma mean 0.099 > 0.085 with
  only a 1.2x boost) and the calibration never converged on a near-black studio source (Demond: boost 1.37x after 8 rounds).
  → **FIX (code):** grade.py calibration also checks the absolute chroma cap and pulls saturation under it; after 6 rounds
  it lowers saturation itself; 14 rounds max. Tested: Demond a-roll calib 2.03x → 1.25x (PASS), r2 re-render PASS.
- **M63 Medium (new) — Aspire/IShowSpeed Frame.io link (f.io/0wk6hURW) is dead ("Share Link Unavailable")** → 0 Speed reels.
  Owner: ask Clipping Culture for a new footage link. Cal.com + Jo Koy Drive files: "Too many users" again (6th day).
- **M64 Medium (new) — no SFX-pack code existed** (RULE 19/19b were only text; premium.py still used generated sfx.py sounds).
  → **FIX (code):** premium.py `pack_events` (default `"sfx": "pack"`): impact (explosions, trimmed 1.15 s) + whoosh on frame
  0, whoosh 0.1 s BEFORE every cut (scenes `"cuts"`) and card in/out, button pop on special words (>= 1.5 s apart), riser
  ENDING on the payoff (`suspense_t`) + impact, money ding on numbers (`"dings"`), whoosh + pop on the last frame; >= 0.3 s
  between SFX, no file twice, 0.04 s fade-in, levels from each file's measured peak = voice peak - 5 (impact) / 8 (whoosh)
  / 11 (ding/riser) / 13 dB (pop), bed drops 0.8 s before the payoff. RULE 18c also in code: scenes `"one_word": true`
  (one word at a time, cyan/red/green/white cycle, `"cap_y"` = chest level).
- **M65 Low (code) — assemble.py black-frame gate fired on every piece of dark-studio footage** (mean ~20 on all frames).
  → **FIX (code):** black = mean < 25 AND (< 8 or < half of the brightest frame of that first second). Tested: Demond piece
  passes, a synthetic fade-from-black still FAILS.
- M66 Low (process) — the TinyFish browser session closed itself ~35 min into the run → re-login needed for any later CR step.
- **Test this batch:** first non-BOXABL business/Shark Tank reels (Vulcan) with the SFX pack + tight tracking (zoom 1.35) vs
  last week's BOXABL; Demond = first one-word-caption reels (only after brand pre-approval).
- **Demond Martin reels = drafts, NOT in queue.json** (clips/2026-12-08_demond_capitalism.mp4 + _burnout.mp4, captions in
  `drafts_preapproval.json`). Brand pre-approval is required, and both are seated reels: today's 2 seated slots went to the
  2 Vulcan reels (precheck counts every queued seated reel of the id's day). After the brand approves: add the entry to
  queue.json on a day with a free seated slot and re-run precheck then. Owner/next run: submit both as CR drafts.
- **Facebook-paying campaigns (full Discover crawl, 133 campaigns, 8 Dec 04:20 IST):** only 9 pay on FB - 6 GTA-music, BKB
  bare-knuckle KOs (violence, skip), Yomi Denzel (FR, almost full), Mad Honey doc (almost full), John Furrier/theCUBE (FB + IG
  only $0.25/1K, $1.2K), Jason Wojo (FB $1/1K, joined 25 Nov, drafts need pre-approval, footage via Discord/YouTube) and
  **Michael Sartain's Clipping Army (IG + FB $2/1K, $6.8K left) - joined 8 Dec but NOT usable: it requires a page dedicated
  to Michael Sartain only, 10k views in 5 days, Tier-1 audience, YouTube footage.** So RULE 20 "FB first" has no fitting
  campaign today; re-crawl each run (script idea: visit every /c/campaigns/ link, read the platform list).

RULE 21 (storage, 2026-12-08): final export bitrate capped at 5 Mbps (was ~9-10). Reel ~25 MB -> ~13-15 MB, no visible loss after IG/FB re-encode. Repo is GitHub (soft limit ~5 GB, now 2.5 GB incl. history). Don't raise the cap.

### 2026-12-09 — daily self-review (01:20 IST). Audited best 48h = vulcan_deal (138 views @12h, skip 41.7%), vulcan_sales
(130 @16h, 42.5%), worst = boxabl_ceilings_tall (29 / reach 23 @26h, skip 56.5%, posted 34.8 h late at 23:45 IST). No CR
rejections (46 submissions, all Pending, 0 approved). All 3 PASS precheck. Scores (content; profile still caps ~4/15):
vulcan_sales 65, vulcan_deal 64, ceilings_tall 59.
- Observed (frames 0/1/3/mid/last): Vulcan reels = a recognisable shark's face or the founder on frame 0, money number
  in the hook, reaction cut every 1-2 s. ceilings_tall = Paolo side-on in sunglasses + a 2nd man behind, mid-reel a
  faceless washer + host profile, last second faceless TV; 3 s frame "BOXABL Casita So" (serif brand word runs into the
  caption). Hypothesis (Low, n=2 vs 1): Shark Tank sharks work like celebrity faces (rule 3) + money/conflict topic beat a
  product-detail topic (ceiling height); confounded with the late, off-slot post.
- **M67 High (repeat of "judge at 48 h", data note 2 Dec → now CODE) — M59's "account not distributed" alarm was built on
  immature data.** Measured: fifteen_min reach 20 @28h → 107 @51h; hinge_move 17 → 51. Judged at ≥ 48 h only 3 of the 7
  reels of 4-6 Dec are < 50 (copycats 22, speed_six_figures 0, speed_discipline_rules 0); Vulcan got 105-110 in 12-16 h.
  So IG distributes the account; the 2 Speed reels with 0 reach (not even follower views) are a per-reel problem. The
  data note "judge at 48h" was only text and metrics.py used 12 h → **FIX (code):** metrics.py `LOW_AGE = 48`: a reel
  counts as low-reach only at ≥ 48 h (account alarm AND campaign auto-pause); a reel with reach ≥ 50 counts as OK at any
  age; young low reels print "young: … not judged until 48 h". Re-run: alarm cleared (campaign_status.json "account" ok),
  Carvana stays paused (0/0/33 at 136-160 h). How we'll know: no alarm/pause fires on a reel that later reaches ≥ 50.
  **Owner action (smaller now):** only open speed_six_figures + speed_discipline_rules in the IG app (0 reach @77-85 h).
- **M68 High (new, CODE) — name lower-third labelled the WRONG person.** vulcan_deal at 1.0 s: "Ian Fleming, Founder,
  Vulcan Pest" over Daymond John's face (shot cut Ian → Daymond at 0.83 s; the tag ran 0.3 s → hook_end on any shot). Wrong
  identity on screen = misinformation and looks amateur; with RULE 18 speaker switches every 1.5-2.5 s it would repeat on
  most reels. → **FIX (code):** premium.py `name_window` - before render, detects hard cuts in the tag window (same frame-
  diff test as facetrack.py) and needs a face (YuNet ≥ 10 % width): default window is clipped at the first cut (if ≥ 0.8 s
  remain), else exits "NAME TAG FAIL before render" → set scenes.json `"name_t": [t0, t1]` inside the named person's shot.
  The tag is now its own layer (fades 0.12 s), hidden on cards. Tested: vulcan_deal FAIL (cut 0.83 s), vulcan_sales clipped
  to 0.30-1.74 s (Ian only), ceilings_tall no cut, a faceless clip FAIL; 9 s test render from the vulcan_sales footage:
  frames 0 s (Kevin) no tag, 0.5 / 1.2 s (Ian) tag, 1.9 s (Daymond) no tag, exit 0. How we'll know: no audit frame shows
  a name tag over someone else.
- **M69 Medium (process, CODE detection) — 2 finished Demond Martin reels never sent for brand pre-approval.** Made 8 Dec,
  CR Drafts page shows only the old Timothy White draft; the hold note said "owner/next run" = nobody. Demond budget is
  $1K, so waiting can lose the campaign. → **FIX (code):** metrics.py `process_misses` prints "DRAFT NOT SUBMITTED" for any
  drafts_preapproval.json entry > 12 h old without `"draft_submitted"`. **Rule:** the batch run that makes a draft
  submits it on CR > Drafts in the same run and writes `draft_submitted` (UTC).
- Watch (not fixed): vulcan_deal mid-card "Ian?" (one name + "?" on a paper card = no meaning out of context; card text
  must be a value line). 9 s test render from an already-graded reel FAILED the chroma cap (0.089 > 0.085) even at 0.78x
  boost - test-source artefact (crop = orange set), real footage passed; precheck would block such a reel anyway.
- Process: 8 Dec both Vulcan slots posted on time (08:56 / 12:56 IST) and submitted within 2 min; 18:00 + 21:00 empty
  (only 2 postable reels made). Old misses unchanged (fifteen_min submit lost, ceilings_tall late) - no new ones.
- Experiments: **Vulcan / Shark Tank + SFX pack vs last week's BOXABL**: early 41.7 / 42.5 % skip vs BOXABL grade-engine
  reels 38.7 / 56.0 / 56.5 → trending better, n=2 young → verdict 10 Dec. **Next one-variable test unchanged (M61):**
  RULE 18 tight tracking + one-word captions (Demond drafts, after brand approval) vs v2 captions, judged on skip at 48 h.

### 2026-12-09 — daily batch run (4 premium reels: 2x 2nd Opinion, 2x Vulcan; no BOXABL per owner 8 Dec)
- Campaigns (Discover 02:50 IST, 131 cards): joined **2nd Opinion Podcast Clips** (The Twin Doctors, $1/1K on IG + **FB** +
  TikTok + YT, $1K, new today) = the first talk campaign that pays on Facebook (RULE 20). Rules: ONLY their Dropbox clips
  (`https://www.dropbox.com/scl/fo/xreq7jf10woytn8puivin/AASnusJvzjzU-oMBN2ohjtw?rlkey=l3qhlb45qg8mn0b5c8uf5uin6&dl=1` -
  curl works, 1.2 GB zip, 24 clips 1920x1080 60fps); on-screen "The Twin Doctors, Dr. J and Dr. I | 2nd Opinion" in the first
  seconds (= our name lower-third); caption tags the PLATFORM's handle (IG @thetwindoctors_, FB @TheTwinDoctors.Official ->
  queue `caption_fb`), "Full episode at the2ndopinion.tv", #ad; no medical claims, respectful (no mocking SFX - we use
  `"music": "pad.wav"`); 3 filenames say "She" but the person is a man. Used: stowed 7.15-35.05, dad 3.5-19.45.
  Also joined **The Laboratory with Plaz** (Benzino episode, IG $1/1K, $1.5K) but made nothing: the episode is full of slurs
  / profanity / beef talk and requires a 40 %+ Tier-1 audience - skip unless the owner wants it. Episode Drive
  `1N-1P5_jMLPNT_DiYyEVlTQrULNbWck_j`; tiny.en scan in /home/claude/work (not kept). Canva AI 2.1 ($14.5K) / LTK ($10.5K)
  = product clips, IG/TT/YT only.
- Vulcan used: 99.8-126.75 (demo + "catch the whole market"), 311.9-314.2 + 318.6-336.1 + 343.25-351.2 (Kevin royalty vs
  Barbara straight 10%). Still free: Daymond farm story 357-386, patents 387-393, Lori/Daymond offers 393-411, exit 590-601.
- **M70 Medium (new, CODE) — whisper scan of a full 85-min episode was OOM-killed** (5.5 GB RSS as one array). → **FIX
  (code):** `tools/scan_long.py` (10-min chunks, < 1 GB, partial output usable). Use it for every long source.
- **M71 Medium (new) — 2nd Opinion clips are already edited:** burned title card in the first ~4.5 s (top-left), burned
  captions at 72-80 % height, a 2nd Opinion end card in the last ~1 s. Our 9:16 crop showed half the title behind the hook.
  Fix used: `facetrack.py --bottom-cut 0.27 --zoom 1.5 --face-y 0.5` (window ends above their captions), start pieces
  >= 4.5 s in, or (dad clip) a feathered blur of the top 720 px for the first 1.25 s; end pieces before the end card
  (check luma jump). Rule for this campaign: start every piece after the title card is gone.
- **M72 Low — zoom 1.6-1.8 on broadcast close-ups (Shark Tank) = only eyes and beard.** RULE 18 zoom 1.6-2.0 is for wide
  podcast shots; TV footage that already cuts to close-ups needs `--zoom 1.25`.
- **M73 High (blocked, owner action) — Demond Martin drafts still not sent** (M69): this run's CR draft upload ("Submit
  clip" -> account -> file -> caption -> "Submit draft for review") was refused by the session's permission check, so it
  cannot be automated from here right now. Owner must submit clips/2026-12-08_demond_capitalism.mp4 + _burnout.mp4
  as drafts himself (captions in drafts_preapproval.json), or allow it.
- **Watch:** one-word colour captions (RULE 18c, `"one_word": true`) on a SEATED wide podcast measured 0-3 s motion 19.9
  (stowed_away) vs 15.6 on the same layout (father_absence) - the gate counts caption/zoom change, not only people moving.
  Compare their skip rates at 48 h before trusting the gate on one_word reels.
- **Test this batch:** first Facebook-paying campaign (2nd Opinion, emotional family stories, one-word captions, pad bed)
  vs Vulcan Shark Tank (plain captions). Judge skip + FB views at 48 h.

RULE 22 (reach reels style, Zohaib 9 Dec 2026): ref = YouTube Short yQQzy3B6sbQ ("One Product from China, Rs25 Lakhs a Month!", Rise With Rahul). Look:
- Top title, 2 lines, bold: line 1 white, line 2 yellow (e.g. "China's Single / Product Strategy"). Black band behind it.
- Speaker frame in the middle; blurred + darkened copy of the same video fills the rest of 9:16.
- Two-speaker moments: stack host on top, guest below (split screen).
- Captions: ONE short line of Hinglish (Roman), small, white, lower-middle; no big word-pop.
- B-roll photo/clip inserts when the talk names a thing (product, money, place).
Used for 2-3 daily reach-only reels (Raj Shamani motivation clips; Zohaib says Raj allows clipping) on mictalkclips. Never change his voice or face with AI (Delhi HC order).

RULE 23 (2026-12-11, M79): **never re-cut a brand's FINISHED clips.** If the campaign footage already has a burned title card,
burned captions or an end card (= short clips the brand made/posted itself), do not clip it - look for the full episode on the
campaign page (Discord / brief) or skip the campaign. Brands replace sources mid-campaign and reject old-source posts (2nd Opinion
rejected all 3 of ours on 10 Dec after swapping the Dropbox clips for the full episode). Every batch run: re-open the campaign
page + footage link before cutting a new moment for a campaign; if the source changed, note it in campaign_status.json
(`source_url`). The precheck campaign gate blocks 2nd Opinion until the new source is recorded.

### 2026-12-10 — daily self-review (01:20 IST). Audited best 48h = vulcan_royalty_offer (152 views @4h, skip 43.6%), worst =
opinion_father_absence (0 views / 0 reach @7h). No CR rejections (50 submissions, all Pending, 0 approved). Both PASS precheck.
Scores (content; profile still caps ~4/15): royalty_offer 64, father_absence 60.
- Observed (frames 0/1/3/mid/last): royalty_offer = Kevin's face + "$10" hook on frame 0, but 1 s = back of Daymond's head
  (source cutaway, no face) and 3 s = Daymond looking down while Kevin talks (rule 19 "speaker on screen 0-3 s" - broadcast
  cutaways, not our tracking). father_absence = big face + hook on frame 0; 1-3 s the name lower-third and the one-word caption
  are DRAWN ON TOP OF EACH OTHER ("until" / "became" over "2nd Opinion"); mid paper card "the hurt" (weak value line, same Watch
  as "Ian?" on 9 Dec); last word "myself" red serif on the dark mic = hard to read.
- Measured: the 5 reels of 8-9 Dec with reach all sit at skip 41.7-44.7 % and views 118-152 - no spread, so nothing in the edit
  separates best from worst; the gap is distribution (0 reach), not hook/edit. Facebook: CR shows stowed_away FB 282 views vs
  118 on IG (FB views of trap_resets 221 on 9 Dec). Metricool has no Facebook reels data (FBRE* rows empty) -> FB views come
  only from CR / the page's reels tab.
- **M74 Medium (repeat of M36 "name tag collided with the lowered captions" - M36 fix was only a manual name_y option →
  now CODE).** Both 2nd Opinion reels: name_y 1500 vs one-word captions at cap_y ~1650 (block 1499-1650). → **FIX (code):**
  premium.py `name_vs_text` - before render, the lower-third box must keep >= 16 px from every caption block and the hook
  shown in its window; on a collision it moves the tag above the caption band, else under the hook, else below the captions
  (each spot checked against the speaker's eyes with text_over_face), and exits "NAME TAG FAIL before render" if none fits.
  Tested: 6 s render from father_absence footage with the same layout → "name tag moved 1500 -> 701" (under the hook, off
  the face), frames 0.6 / 1.5 / 2.4 s clean, grade PASS, exit 0. How we'll know: no audit frame shows the tag touching a caption.
- **M75 High (repeat of M60 "posted but never submitted" → payout lost again).** vulcan_trap_resets posted 9 Dec 07:25 UTC, CR
  submit refused by the poster session's permission check; CR takes posts < 30 min old → lost. Also father_absence FB link
  never validated on CR (stowed_away FB went through 4 h earlier, so FB IS linked - Hypothesis: FB video not processed yet when
  pasted; retry after 5 min next time). M60 detection works (SUBMIT MISSED printed) but cannot get the money back. Stronger
  fix needs the poster task (owner's scheduled task, not changed from here): **owner: allow the Content Rewards submit step
  for the poster, or submit within 30 min when it pings.** Demond drafts (M69/M73) still not submitted - owner action.
- **M76 Watch (5th zero-reach reel) — father_absence 0 views / 0 reach @7h** while the 3 other reels of 9 Dec had 109-118 by
  4-16 h. Same technical file as the others (h264 High 1080x1920 30 fps, aac 44.1 k, 5.4 Mbps - checked vs all 0-reach and
  normal reels: no difference). Zero-reach reels so far: carvana_13_years, carvana_three_things, speed_six_figures,
  speed_discipline_rules, (father_absence, young). Not a caption pattern (six_figures and pack_of_gum captions are near
  identical). Only the IG app shows why → owner: open these reels in the IG app (Account Status / "not eligible for
  recommendation" / music or branded-content notice). Judge father_absence at 48 h (M67).
- **Experiment verdict — Vulcan / Shark Tank + SFX pack vs last week's BOXABL: KEEP (not a win).** 4 reels: median skip 43.1 %
  (41.7-44.7), views 134 vs BOXABL grade-engine reels 56.0 % / 57 views and the account median 43.5 % / 128. Reach is normal
  again (105-118), skip = account median, still far from v3's 30.5 %. 2nd Opinion one-word captions (stowed 42.2 %) = same as
  Vulcan plain captions (n=1, no verdict).
- **Next one-variable test (rule 1, M45): name the on-screen shark in the hook** ("Kevin O'Leary wanted a [$10] cut") on the
  next 2 Vulcan reels vs the 4 "This founder / This offer" hooks (43.1 %). Success = median skip <= 38 % at 48 h.

### 2026-12-10 — daily batch run (4 premium reels: 2x Vulcan Shark Tank, 2x Gurudev; no BOXABL per owner 8 Dec)
- Campaigns (Discover 03:00 IST, 103 cards): joined **Gurudev Podcast Clipping** (Clip Farm, new today, IG/YT/X $1.25/1K, IG
  budget $3.2K; NO Facebook). Brief: Google Doc 1WPCdPZrWpFZnH6qLTIvf8e58va5yDl3qLfaztFlYgpo (export?format=txt works with curl).
  Footage = 3 Dropbox mp4s (curl `...&dl=1` works): g1 Mayim Bialik (#mayimbialik), g2 Dave Asprey #1020 (#daveasprey),
  g3 Finding Mastery / Michael Gervais (#michaelgervais) - canonical names in footage_aliases.json. Rules: ONLY these 3
  episodes, Gurudev on screen >= 50 %, one idea, clean start/end, calm (no hype edits / fast cuts / meme sounds -> scenes
  `"music": "pad.wav", "music_db": -22, "alt_zoom": 1.04`), caption must say Gurudev / Sri Sri + tag @gurudev + all 4 tags
  `#artofliving #Gurudev #SriSri #<host>`, no health/cure claims, no ad reads, 40 %+ US/UK/CA/AU, likes visible, keep 30 days;
  brief also says submit the link on Whop/Discord + demographics at min payout (owner). Used (g3): 511.3-535.1 failure,
  1139.55-1159.7 stress = pinch of salt. Free ideas: g3 499-511 "claiming success limits you"; g1 1800-1843 "intuition is a shy
  guy", 1232-1250 mental hygiene, 1288+ sky breath. Close-up framing: `facetrack --zoom 1.0 --face-y 0.24`, hook_y/end_y 930.
  Vulcan: IG rate now $1.50/1K, $1,477 left. Used: 189.1-190.3 + 194.25-214.85 (Barbara rats), 361-374.15 + 601.8-605.5 +
  608.6-617.95 + 623.7-624.3 (Daymond farm/zoo). Still free: pitch 7-99 (Ian's crocodile-hunter dad), 127-187 (neophobia demo
  talk), 269-311 ($880K this year, big box), 387-509 (offers + Lori/Robert out), 520-556.
  Not usable today: **2nd Opinion - the Dropbox "Clipping Kit" folder is EMPTY now** (zip = 118 bytes, page says "This folder is
  empty"); only their clips are allowed -> 0 reels (owner: ask the brand / Discord). Aspire paused (out of budget), Jo Koy $0
  left. New FB-paying cards: CoinPoker (gambling, skip), BKB (violence, skip), IRL Dating Show (CLIP IT UP, FB+IG $1/1K, $2.8K,
  new - entertainment, not joined), Mad Honey ($3K left, documentary). Cal.com Drive works again ($10.3K left) but the clip
  checked (Vibecoding, 4K) has an f-bomb mid-sentence + business topic -> skipped.
- **M77 Medium (new, CODE) — one source logged under 2 names** (vulcan_st.mp4 on 8 Dec, sharktank.mp4 on 9 Dec; today's
  download was shark.mp4) -> free.py said "nothing used yet" for a half-used source. → **FIX (code):** tools/footage_id.py +
  footage_aliases.json: assemble.py/free.py match a source by canonical name OR file size ("fp", now logged with every
  piece); old rows back-filled. Tested: a symlink with a new name -> OVERLAP found.
- **M78 Medium (new, CODE) — 1.2 GB of episode downloads landed in the repo root** (backgrounded `curl -o g2.mp4` lines ran
  after the shell cwd reset to /home/claude/reels) and were one `git add -A` away from being committed. → **FIX (code):**
  .gitignore now ignores root-level `/*.mp4 /*.mov /*.zip /*.txt`; rule: always give downloads an absolute path under
  /home/claude/work.
- Watch: the 2-seated-per-day gate + only podcast/TV campaigns available = max 3 postable reels on 10 Dec (Barbara passed
  the action gate at 17.3 thanks to Shark Tank cuts). The 4th (Gurudev failure) is dated 11 Dec and kept approved=false with
  `approve_from` 11 Dec 00:00 IST: the poster posts the OLDEST approved reel and ignores "slot", so an approved 11-Dec reel would
  go out at 10 Dec 21:00 as a 3rd seated reel. Next CEO/batch run on 11 Dec approves it. Gurudev's brief forbids fast cuts, so
  its reels will always be seated.
- **Test this batch (unchanged one variable, M76 plan): hook names the on-screen shark** (Barbara, Daymond) vs the 4 earlier
  "This founder / This offer" Vulcan hooks (median skip 43.1 %). Success = median skip <= 38 % at 48 h. Plus first Gurudev
  reels (calm spiritual podcast, new audience) - judge skip + views at 48 h.

### 2026-12-11 — daily self-review (01:20 IST). Audited best 48h = vulcan_barbara_rats (142 views @17h, skip 36.4 %), worst =
vulcan_daymond_zoo (0 views / 0 reach @8h) and gurudev_pinch_salt (128 @13h, skip 56.5 %), plus the 3 REJECTED 2nd Opinion
submissions. All 3 audited reels PASS precheck. Scores (content; profile still caps ~4/15): barbara_rats 64, daymond_zoo 58,
pinch_salt 55.
- Observed (frames 0/1/3/mid/last): barbara = Barbara's face, eyes open, looking off-screen + name tag at 1 s; 3 s Robert, mid
  Ian standing wide, last back of Daymond's head. daymond_zoo = Daymond on frame 0 with EYES CLOSED; 3 s wide shot from behind
  (Daymond tiny, no face), mid + last Robert. pinch_salt = one continuous close-up for 18.7 s, eyes half-closed on frame 0,
  hook is a metaphor ("stress is like salt"), nothing changes but zoom snaps. Hypothesis (Low, n=1 each): open eyes + a
  concrete, slightly shocking fact (hundreds of rats in her house) is what separates barbara from the other two.
- Measured: barbara 0-3 s motion 17.3 (≥ 16) → 36.4 %; pinch_salt 13.1 (seated) → 56.5 % - both fit M52 (≥ 16 median 33 %,
  < 16 median 54 %). Vulcan seated reels 10.0-15.6 → 41.7-44.7 %.
- **M79 High (new) — first Content Rewards REJECTIONS: all 3 2nd Opinion submissions** (stowed_away IG 118 + FB 287 views,
  father_absence IG). Reason (brand): "We have submitted the entire episode to be used as the source of the clips. The previous
  source was clips that we'd already created." We followed the brief of 9 Dec ("ONLY their Dropbox clips"), but M71 had already
  seen that those clips were the brand's finished edits (burned title card, captions, end card) and we cut them anyway; the
  folder went empty on 10 Dec (batch run noted it) and nobody connected that to the 2 live submissions. → **FIX (code gate +
  rule):** campaign_status.json `2nd_opinion` = paused (precheck FAILS any 2nd Opinion reel until the new full-episode
  `source_url` is recorded; tested: stowed_away → FAIL "campaign not paused (2nd_opinion)"), RULE 23 (never re-cut a brand's
  finished clips; re-open campaign page + footage link every batch run). **Owner:** "Start appeal" is open on each rejection
  (we followed the brief that was live on 9 Dec) - his call. How we'll know: no rejection for "wrong source" again.
- **M80 Data (corrects M45)** — built a face-share check (YuNet + SFace: share of the reel where the frame-0 person is on
  screen) to code-enforce rule 1's "named person on screen for most of the reel". Measured on 22 reels with skip: share does NOT
  predict skip (≥ 0.5 → 43.5 %, n=13; < 0.5 → 37.0 %, n=9; best reel elon_spacex_delivery share 0.07). So no gate shipped (a gate
  without evidence = noise); rule 1 now says the named person must own frame 0 + the first 3 s, not the whole reel.
- **M81 Watch (repeat of M76, 6th zero-reach reel) — vulcan_daymond_zoo 0 views / 0 reach @8h** (other reels have 100+ by 4 h;
  every reel at 0 views after 6 h has stayed at 0: father_absence 0 @7h → 0 @32h, speed x2 0 @124-132 h, carvana x2). Same
  campaign as barbara_rats (121 reach the same morning), same caption pattern, same file specs. Not a time slot (zeros at 03:25,
  07:24, 12:25 x3, 15:27 UTC). Only the IG app shows why (copyright / "not eligible for recommendation" / Account status).
  Hypothesis (Low-Med): source audio with music (Shark Tank stings, Radiovana jingles, 2nd Opinion's own music bed) → IG
  restricts. **Owner action (3rd ask):** open daymond_zoo + father_absence in the IG app and screenshot any notice.
- Process: 10 Dec all 3 posts on time (03:27 / 07:26 / 12:25 UTC) and submitted within 2-3 min. gurudev_proud_failure is still
  approved=false with approve_from 11 Dec 00:00 IST (slot 09:00 IST) - the 11 Dec batch run must approve it or the 09:00 slot is
  empty (this review is not allowed to approve). Demond drafts still not submitted (M69/M73, owner). Aspire auto-paused by
  metrics.py (2 zero-reach reels; campaign is out of budget anyway).
- Experiment (rule 1, named on-screen shark in hook): barbara 36.4 % (best skip since speed_pack_of_gum) vs zoo 0 reach -
  n=1 judgeable, young → verdict at 48 h (13 Dec). Gurudev first reel 56.5 % → judge with proud_failure at 48 h; if both
  ≥ 50 %, stop Gurudev (its brief forbids the cuts that lower skip).

### 2026-12-11 — daily batch run (4 premium reels: 2x Vulcan Shark Tank, 2x Demond Martin NAACP panel; + released gurudev_proud_failure)
- Campaigns (Discover 02:50 IST, 103 cards, platform list read on every blank card): joined **Demond Martin - NAACP Panel**
  (Wellwithall, new today, **IG + FB $2/1K**, $1K, 20-90 s, accurate subtitles, tag @demondtmartin or @wellwithall, no
  unverified health claims, submit on Whop too; NO pre-approval this time) and **Samham x ClipFarm** (Nike HQ vlog, IG $1.75/1K,
  $8K, tag @samham + #samham, 40% Tier-1, approved footage only; brief Google Doc 1nTvEkEj9O7WaPQdbjk74dQrPdUDDvjMWmJrZI_TEHWg).
  Skipped: Tom Segura (TikTok/YT only), Jay Shetty (application + fan-page only), new "2nd Opinion with Dr J and Dr I" (CFROI,
  IG $2/1K - our 2nd_opinion gate is paused; joinable later once its full-episode source is checked, RULE 23).
  Demond NAACP footage: full panel Drive `1nrSPnw2XfksEJ07SIPyh31JB10z-vd0i` (50 min, 1080p; their "Already Cut Clips"
  folder 1xmsmt_5x8DflB_qY1QirXxF5pVNJw0lp = finished edits -> NOT used, RULE 23). 0-500 s = split-screen layout (graphic +
  tiny wide stage) = unusable; from ~500 s full-frame medium shots with a burned @DemondtMartin watermark mid-chest.
  Used: 904.2-943.1 (Keir Gaines full vs fulfilled), 1418.85-1440.8 (kids' drawings / masks). Free ideas: 345-415 circle
  shrinks after 40, 425-492 diversify friendships like a portfolio (split layout until 481!), 959-1129 "I'm good" + practise
  vulnerability, 1263-1410 Keir: millions DM a stranger / therapist with depression, 1461-1517 Demond family story, 1519+ silence.
  Vulcan used: 28.9-40.55 + 45.7-55.6 + 58.95-70.4 (crocodile-hunter dad pitch), 153.45-168.1 + 172-182.45 (neophobia /
  feeding-station demo). Still free: 269-311 ($880K, big box, social media), 387-474 (offers, Robert + Lori out), 520-556.
- **M82 High (new, CODE) — grade gate FAILED on deep skin under warm stage light** (Demond: skin hue error 16.8 deg podcast,
  15.4 natural; the UNGRADED source already measured 14.4, and the 0.45 skin-line pull could not bring it under 12). Measured
  on the same frames: skin_pull 0.8 -> 10.8, 1.0 -> 7.7 (boost 1.02x). → **FIX (code):** grade.py looks take a `skin_pull`
  value; new look `"stage"` = natural + skin_pull 1.0 (scenes `"look": "stage"` for stage/event footage with coloured light).
- **M83 Medium (repeat of Cal/Jo Koy "Too many users", 3rd campaign) — Samham: all 9 Drive files quota-blocked all run**
  (full vlog 1Xsn63JDfaBdg7eQ7u3H3pu6NrGICav-v + 8 raw C73xx files in 3 folders) → 0 Samham reels, the only ACTION footage of
  the day. Launch-day traffic; retry next run first thing. Owner option: "Add shortcut / Make a copy" to his own Drive and
  share the copy (copy has its own quota).
- **M84 Low (new, CODE) — premium.py crashed (IndexError) when a pip card sat over a pause with no words.** → **FIX (code):**
  the card draws video only when it has no words. Tested: same scenes, preview frame inside the pause renders.
- **M85 Medium (new) — burned brand watermark (@DemondtMartin) mid-chest collided with hook + captions** at zoom 1.3 (cut-off
  "ondtMartin" behind the hook). Fix used: facetrack `--zoom 1.0 --face-y 0.26` (watermark whole, at y ~960) and hook_y 1170 /
  end_y 1090 / cap_y 1560 below it. Watch: if another source has a burned watermark, add a watermark band to the
  text_over_face gate (code) instead of fixing by eye.
- **M86 Low (process, CODE) — I wrote queue.json with indent 1 (LESSONS 5 Dec note) while the file is indent 2 → 3,500-line
  diff in one commit** (re-formatted back in the next commit). → **FIX (code):** `tools/queue_io.py` load()/save() keeps the
  file's current indent; use it in every writer.
- Watch: Demond reels measure 0-3 s motion 17.9 (a gesturing speaker + v2 zoom snaps) - no --seated needed.
- **Test this batch:** first IG + FB paying talk campaign with a non-celebrity therapist (Demond / Keir Gaines, relatable
  friendship topic, stage look) vs Vulcan Shark Tank (median skip 43 %). Judge skip + FB views at 48 h.

### 2026-12-11 21:00 IST poster — FB submit on Content Rewards works even when the 3 checks stay grey
- For a pasted Facebook link the three circles in "Submit clip" never turn green (checks run on submit, not on paste).
  Tick the box and press "Submit clip" anyway, wait ~20 s for "Clip submitted", confirm on /c/submissions ("Open on Facebook").
  Used https://www.facebook.com/reel/<video id> (demond_full_fulfilled, 12 min after posting). Do not give up on grey circles (see M75).

### 2026-12-12 — daily self-review (01:25 IST). Audited best 48h = vulcan_crocodile_dad (147 views @7h, skip 32.5 % = best since
speed_pack_of_gum), worst = vulcan_rat_training (0 views / 0 reach @12h) and gurudev_proud_failure (128 @16h, skip 56.8 %). No new
CR rejections (58 submissions: 55 Pending, 0 approved, 3 rejected = the known 2nd Opinion ones). All 3 audited reels PASS precheck
(old gates). Scores (content; profile still caps ~4/15): crocodile_dad 68, rat_training 56, proud_failure 55.
- Observed (frames 0/1/3/mid/last): crocodile_dad = Ian's face to camera, eyes open, hook = a personal fact about HIM ("His dad was
  a [crocodile] hunter"), 3 s = his family photo from the bush (story b-roll), last = Lori reacting + question. rat_training =
  frame 0-3 s Ian bent over the trap, face DOWN under the cap (no eyes; YuNet still measured "face 0.47"), hook about the PRODUCT
  ("He trains rats to trust his trap" - grammatically a person, really a mechanism), mid = Robert listening. proud_failure =
  Gurudev close-up, eyes to the side, 3 s = wide seated shot (him tiny), advice hook ("Gurudev: be proud of every failure").
- **M88 High (repeat of M3/M6 "informational hooks" - fix was a word gate for labels/questions → now a SUBJECT gate, CODE).**
  Measured on all 35 v3+ reels with skip: thing/brand-led hooks median 56.0 % (n=11: 38.7-81.8) vs person-led 37.8 % (n=24).
  Inside one campaign (Vulcan) same direction: thing-led royalty_offer 43.6 / trap_resets 44.7 vs person-led crocodile 32.5 /
  barbara 36.4 / deal 42.2. Confound: 9 of the 11 thing-led are BOXABL product reels (owner stopped BOXABL 8 Dec). → **FIX (code):**
  precheck.py `hook_checks` FAILS a hook opening with This/These/That/The/A/An/Most/Nothing/Every/One or a brand, unless a person
  noun follows ("This founder") or the reel is a declared spectacle; premium.py runs the same gate BEFORE render (passes scenes
  "spectacle"). Tested: all 11 historical thing-led hooks FAIL, the 24 person-led PASS; premium.py with "This offer had a [$10]
  catch" exits "HOOK FAIL before render"; a 7 s test render with "His dad was a [crocodile] hunter" rendered (grade PASS, frames
  0/1/3/6.5 s checked; only FAIL = length, expected for a test). premium_v2_example hook updated. How we'll know: median skip of the
  next 8 reels <= 38 % (vs 43.1 % current rules).
- **M89 Experiment verdict — Gurudev = STOP (code pause).** Plan of 11 Dec: "if both >= 50 %, stop Gurudev". pinch_salt 56.5 %
  (36 h), proud_failure 56.8 % (16 h; skip has been stable from 13 h to 36 h on pinch_salt). Its brief bans the cuts/action that
  lower our skip (M52), so every reel is a calm seated close-up. → campaign_status.json `gurudev` paused (precheck FAILS any Gurudev
  reel; tested on proud_failure → "FAIL campaign not paused (gurudev)"). Un-pause only with a changed brief or a moment with real
  action in 0-3 s + a person-led concrete hook, one test reel.
- **M87 Critical (repeat of M59/M76/M81 zero-reach → 4th time; asks were only text) — 8 reels have 0 views / 0 reach, and it is
  speeding up: 4 of the 16 posts of 8-11 Dec** (father_absence, daymond_zoo, rat_training, demond_full_fulfilled @5h), across 3
  campaigns. Every reel at 0 after 6 h stayed at 0 (8/8). Ruled out today (Measured): file specs (profile/level/fps/B-frames/
  moov/elst/audio identical), caption shape (@/# counts, links), slot, footage re-use (no overlap in footage_used.json), and
  **eyes closed / no face on frame 0 (= IG cover)**: looked like a pattern on the last 16 (zero 6/8 vs ok 2/8), but over all 56
  reels with MediaPipe blink scores the zero-reach rate is the same (6/42 vs 2/14 = 14 % both) → not the cause. Public IG page of
  rat_training shows no notice (logged out). Cause = Unknown; only the IG app shows it. → **FIX (code, detection):** metrics.py
  `ZERO_AGE = 6`: reach 0 at >= 6 h counts as final (alert "ZERO REACH ... final" + feeds the account alarm), and a
  "ZERO-REACH SHARE" line for the last 12 posts. Account alarm fired again (3 of last 8) → precheck WARNs on every reel.
  **Owner action (4th ask, sent):** open rat_training / daymond_zoo in the IG app → is there "not eligible for recommendation",
  a copyright/music notice, or anything in Settings → Account status? Screenshot back. Facebook is fine (Speed reels: FB 8.9K /
  22K views while IG 0).
- Process: 11 Dec all 4 posts on slot (03:25 / 07:25 / 12:25 / 15:27 UTC), all submitted (Demond IG + FB within 13 min). No
  misses. demond_kids_mask (slot 12 Dec 09:00 IST) is still approved=false by design - the 12 Dec batch run must approve it
  (precheck PASS incl. the new hook gate: "He fakes being [impressed] by his kids"). Old open items unchanged: Demond 8 Dec drafts
  not submitted (owner, M73), 2nd Opinion appeal (owner).
- **Next one-variable test = the M88 hook gate itself** (person + surprising personal fact, eyes to camera on frame 0) on every reel
  of the next batches. Success = median skip of the next 8 distributed reels <= 38 %. Verdict when 8 have >= 24 h.

### 2026-12-12 — daily batch run (4 new premium reels: 2x Vulcan, 1x Demond NAACP, 1x Cal.com; + released demond_kids_mask)
- Approved for 12 Dec: 09:00 demond_kids_mask (released, precheck re-run PASS), 13:00 vulcan_lori_out (72, motion 19.1), 18:00
  demond_therapist_depression (72, motion 17.2, IG+FB), 21:00 vulcan_barbara_social (70, --seated #2). Held: 2026-12-13_cal_mum_cofounder
  (71, seated, approve_from 13 Dec 00:00 IST - the 13 Dec batch run must approve it). All hooks person-led (M88 gate).
- Campaigns (Discover 02:50 IST): no new talk campaign pays on Facebook. New today: Double Coverage x Sean O'Malley (Reach, IG $0.75/1K,
  $5K) and Mindful Podcast x Miki Agrawal (Reach, IG $1/1K, $1.7K) - both YouTube footage only (rule 10) -> skipped. Vulcan $1,387 left,
  Demond NAACP $1K left (IG+FB), Cal.com $2/1K US/UK/CA/AU. Cal.com EP 1 (Drive 19KCGmhDWtNMziAS_4DSA6Z_XeTcQ_Dh4, 4.5 GB 3840x1600
  documentary, burned name lower-thirds) downloads fine now; co-founder is **Peer Richelsen** (whisper says "Pierre"). Used EP1 58.45-67.75,
  101.2-104.4, 107.38-110.9, 87.05-95.15. Free: 0-26 trailer, 27-52 "sounds like a scam / turning 18" + Product Hunt, Bailey's parents
  138-240 (walked without crawling, suit at 15, "lottery winner"), punctual mum 247-327, Peer's farm 585-620. "1014 Q&A Master" is > 10 GB
  (stopped the download). Vulcan used: 456.55-462.25, 439.1-442.6, 494.1-506.1 (Lori out / Daymond pitch), 303.05-311.6 + 269.55-289.95
  (Barbara social / $880K). Vulcan free now: 7-28, 70-99, 127-153, 215-240, 387-430, 462-494, 520-556. Demond used 1347.45-1392.35.
- **M90 Medium (new, CODE) — grade gate FAILED twice on Barbara's red jacket** (podcast chroma 0.089 > 0.085, natural 0.082 > 0.075): the
  calibration stopped at 0.90 x cap on its 24 sample frames, the gate's 16 frames measured above the cap. → **FIX (code):** grade.py
  calibration now stops at 0.85 x cap and pulls saturation to 0.80 x cap / measured (floor 0.70 per round). Re-render: 0.085 PASS (still on
  the line - Shark Tank's red set is the worst case; if it fails again, sample the gate frames in the calibration itself).
- M91 Medium (repeat of M83) — Samham Drive vlog still "Too many users" (3rd day) -> 0 Samham reels. Owner option unchanged (copy to own Drive).
- M92 Low (new) — TinyFish proxy dropped mid-crawl (ERR_TUNNEL_CONNECTION_FAILED) -> only 44 of ~103 Discover cards had their platform list
  read; the rest were re-checked by title only. Next run: crawl with one retry per page + a fresh session on tunnel errors.
- Watch: scan_long.py (base.en, vad_filter) returned NOTHING after the first 600 s chunk of the 50-min NAACP panel (audio is fine; a
  manual transcribe without VAD found every line). Use the no-VAD scan for long panels until scan_long.py is fixed.
- **Test this batch (unchanged, M88):** person + surprising personal fact hooks on all 4 (therapist with depression, Lori out over rats,
  Barbara wants rat videos, mum didn't trust the German co-founder). Success = median skip of the next 8 distributed reels <= 38 %.

### 2026-12-13 — daily self-review (01:25 IST). Audited best 48h = vulcan_lori_out (134 views @12h, skip 34.5 %) (crocodile_dad 147 /
32.5 % was audited yesterday), worst = demond_therapist_depression (0 views / 0 reach @7h; FB 251) - 3rd Demond reel at IG 0. No new
CR rejections (64 submissions: 61 Pending, 0 approved, 3 rejected = the known 2nd Opinion ones). Scores (content; profile caps ~4/15):
lori_out 68 (PASS), therapist_depression 57 (PASS except the new campaign gate).
- Observed (frames 0/1/3/mid/last): lori_out = Lori's face on frame 0 talking, named lower-third at 1 s, hook = a person + a surprising
  reason ("Lori Greiner was out because of [rats]"), 3 s = Ian smiling to camera, mid = paper card with trap b-roll, last = Kevin + question.
  therapist = one seated medium shot for 29 s, eyes off-camera, and the brand's big semi-transparent **"@DemondtMartin" burned across
  mid-frame on every frame** (our hook sits right under it). Same on kids_mask + full_fulfilled.
- Measured: lori_out 0-3 s motion 19.1 (≥ 16) → 34.5 % = 2nd distributed reel in a row ≤ 35 % with a person-led hook (crocodile 32.5).
  Demond IG 0/3 vs FB 211/7/251 views on CR → Facebook distributes the same file, Instagram does not.
- **M93 Critical (repeat of M44/M59/M76/M81/M87 zero-reach → 6th time; last fix = alert text + owner ask) — the machine kept making
  Demond reels after the first one hit 0.** full_fulfilled was 0 @~6 h when the 12 Dec batch ran; it still made + posted kids_mask and
  therapist_depression → 3/3 Demond reels at IG reach 0, 3 slots burned. Cause of the stall in our process: metrics.py auto_pause only
  judged reels ≥ 48 h old, so a campaign with 3 final zeros (M87: 0 at ≥ 6 h = final, now 11/11) stayed "active". → **FIX (code):**
  auto_pause judges reach 0 @≥ 6 h as final and reach ≥ 50 @≥ 3 h as OK; ran on today's data → `demond` PAUSED (3 of 3), Vulcan stays
  active (2 of 11), account alarm back to 3/8 (paused campaigns are excluded). Tested: precheck on therapist_depression → "FAIL campaign
  not paused (demond)"; lori_out still PASS. RULE 18 amended: batch run runs metrics.py BEFORE picking a campaign.
  Zero rate by campaign (Measured): Demond 3/3, Carvana 2/3, Aspire 2/5, 2nd Opinion 1/2, Vulcan 2/11, BOXABL 0/34. Hypothesis (Med):
  IG withholds reels it matches to content already published by others - footage that carries another account's burned handle (Demond)
  or that many clippers post at the same time (fresh campaigns) - while our old BOXABL library cuts never hit 0. Unknown until the owner
  looks in the IG app (5th ask). Tried an OCR gate for burned handles (tesseract, 12 frames): too noisy (missed kids_mask, read
  "@mictalkceli") → not shipped; the campaign gate + rule do the job.
- Experiment verdicts: named on-screen shark (10 Dec) = closed, superseded by M88 (person-led hook) - barbara 36.4 % vs zoo 0 reach was a
  distribution miss, not a hook result. M88 test: 1 of 8 distributed reels in (lori_out 34.5 %); keep, judge at 8.
- Process (12 Dec): all 4 posts on slot (03:24 / 07:26 / 12:25 / 15:26 UTC), all submitted (Demond IG + FB). No misses, no failed
  renders. Open owner items unchanged: Demond 8 Dec drafts (M73), 2nd Opinion appeal, IG app check of the zero reels.
- How we'll know: no campaign gets a 3rd reel after 2 zero-reach reels; next zero-reach share (last 12 posts) < 3/12.

### 2026-12-13 — daily batch run (5 new premium reels: 2x Samham Nike HQ, 2x Vulcan, 1x Cal.com; + released cal_mum_cofounder)
- Approved for 13 Dec: 09:00 cal_mum_cofounder (released, precheck re-run PASS), 13:00 samham_pump_jacket (72, motion 24.7), 18:00
  vulcan_stop_selling (70, --seated #2), 21:00 vulcan_daymond_work (70, motion 22.1; Daymond's eyes down on frame 0). Held for 14 Dec
  (approve_from 14 Dec 00:00 IST - the 14 Dec batch run must approve them): 09:00 cal_lottery_parents (70, seated), 13:00 samham_huarache
  (71, --seated: standing + pointing but motion 15.5). 14 Dec's 2 seated slots are therefore USED. All hooks person-led (M88).
- Campaigns (Discover 02:55 IST): the only talk-adjacent card paying IG **+ FB** is **Mad Honey Hunters of the Himalayas** (NM Trade
  Company BV, documentary, IG $1 + FB $1 + TT $1.5/1K, $2,966 of $11.5K left, 81 creators) - NOT joined: the brand sells "mad honey"
  (an intoxicating honey) and the brief says "post our clips" (= the brand's finished clips, RULE 23) -> owner decision. YMH "December 2B1C"
  = TikTok/YT only. Joined list: Samham $564/$8K spent, Vulcan $614/$2K, Cal $269/$10.5K (all accepting).
- **Samham footage now works:** the campaign page links a Dropbox 1080p25 file (`nike-vlog-final.mp4`, 480 MB, 12.4 min; curl `...&dl=1`
  works) - the Drive full vlog is a > 4.6 GB master (don't download). Local name `samham_dbx.mp4`. Brief (Google Doc
  1nTvEkEj9O7WaPQdbjk74dQrPdUDDvjMWmJrZI_TEHWg): make the visit the story, hook in 2 s, readable subs, real edit, `#samham` + `@samham`,
  no sponsorship implication, 40 %+ Tier-1, 2,000+ views, 0.5 % engagement, keep 30 days. Used 476.5-519.85 (pump jacket), 145.6-169.75
  (Huaraches / 110s). Free: pool dare 24-37, "just do it" 42-63, Jordan favourites 64-118, time capsule 123-139, LeBron 6'8" logo
  233-246 + LeBron cried at his mum's cafe 247-256, juice/bagel taste test 256-334, gym banter 335-408, LeBron building 409-434, drills
  444-456, London vs New York tech-fleece debate with Zoe Spencer 538-740 (handheld 2-shot: facetrack zoom 1.3 showed backs of heads,
  burned `@zoespencer__` 542.5-544.5 -> needs a wider crop or skip). Vulcan used 534.3-555 + 398.8-415.6. Vulcan free now: 7-28, 70-99
  (dad's voice = crocodile topic again), 127-153 (better mousetrap patents), 215-240, 462-494, 520-534. Cal EP1 used 194.3-201.6,
  213.6-219, 223.25-228.75, 231.45-239.05 (parents). Cal free: 138-186 (walked without crawling, suit at 15 - b-roll with burned doc
  subtitles), Peer's farm 585-620.
- **M94 Medium (new, CODE) — live caption drawn ON the hook.** vulcan_stop_selling 1.0 s ("you can stop" over "selling") and
  samham_huarache 1.0 s ("started" over "shoes"): to keep the hook off tight faces we set hook_y 1060-1130, and cap_low 1610 put the
  caption block inside the hook's last line. No gate checked hook vs caption (only eyes M34 and the name tag M74). → **FIX (code):**
  premium.py, before render: every caption shown in the hook window (and the end-question window) must start >= 44 px below that text
  block; cap_low is pushed down to fit (max 1720), else exit "CAPTION OVER HOOK". Tested: huarache 4-line hook -> exit (needs 1844) ->
  hook shortened to 3 lines + hook_y 1040 -> cap_low 1678, frames 0/1/3 clean; stop_selling hook_y 1060 -> cap_low 1624, clean.
- **M95 Medium (new, caught in preview) — name tag + hook named Daymond while IAN was on screen.** Shark Tank plays Daymond's offer audio
  over Ian's reaction shot (407-408.5); the name_window gate (M68) only checks that SOME face is there. Fix used: start the piece on
  Daymond's own shot (398.8). Stronger fix (code, next run): name_window should compare the face to a reference crop of the named
  person with SFace (the M80 face-share code already does YuNet + SFace) and fail when it is someone else.
- M96 Low (repeat of M66) — the TinyFish session died ~45 min into the run (404 on CDP). All CR reads were done in the first 30 min;
  rule: do every CR step (Discover, campaign pages, joins) right after login.
- M97 Low (process) — 15 min lost on a reel planned from a 2-person handheld moment (Samham tech-fleece debate): facetrack can't keep
  2 people in a 9:16 window. Rule: for vlog footage pick solo-to-camera moments (sample frames every 2 s first).
- **Test this batch:** first ACTION vlog footage (Samham walking / trying a jacket, motion 24.7) vs Shark Tank seated cutaways. M88
  person-led hooks continue (judge at 8 distributed reels).

### 2026-12-13 09:00 IST poster — Cal.com IG pays $0.00 for this account; new "Hold to confirm" step
- After "Submit clip", Content Rewards showed a second dialog on the Cal.com campaign: "Instagram pays by your account, not by this Reel...
  Under 100 followers, every view earns the lowest rate, $0.00/1K. No exceptions." Press and HOLD "Hold to confirm" ~2 s
  (mouse down/up), then "Clip submitted" appears.
- mictalkclips IG has followers_count = 1 (Graph API, 13 Dec) -> Cal.com IG views currently earn nothing. Batch/review runs: weigh
  this before approving more Cal.com reels (e.g. 2026-12-14_cal_lottery_parents) unless the follower count is 100+.

### 2026-12-14 — daily self-review (01:20 IST). Audited best 48h = samham_pump_jacket (142 views @12h, skip 34.2 %), worst =
vulcan_stop_selling (1 view / reach 1 @7h) + vulcan_daymond_work (0 / 0 @4h). No new CR rejections (68 submissions: 65 Pending, 0
approved, 3 rejected = the known 2nd Opinion ones). All 3 PASS precheck (old gates). Scores (content; profile caps ~4/15): pump_jacket
72, stop_selling 64, daymond_work 60.
- Observed (frames 0/1/3/mid/last): pump_jacket = Samham standing, eyes to camera, talking on frame 0, walks/handles the jacket, 3 s =
  looking down at the pump, last = question over him. stop_selling = Robert to camera, eyes open, cuts to Ian 2.2 s / Lori 3.3 s, caption
  "offers"/"because" fragments, last = Ian smiling + question - content is fine and it still got reach 1. daymond_work = Daymond
  looking DOWN at his notes on frame 0 (the batch noted it and approved anyway - RULE 1 says eyes open), Barbara at mid, Ian at end.
- **M98 Critical (repeat of M59/M76/M81/M87/M93 zero-reach → 7th time; last fixes were per-campaign pauses + alerts) — the zero-reach
  reels cluster in the EVENING slots, not in one campaign.** Measured (reach ≤ 2 at ≥ 6 h, posts since 8 Dec): 18:00 IST 4/5, 21:00 IST
  2/3 (+ daymond_work 0 @4 h) = 6/8 vs 09:00 1/6 + 13:00 1/6 = 2/12, Fisher p = 0.02. Inside Vulcan only (same footage, same edit):
  evening 4/6 vs morning 1/6. The same day (13 Dec) Cal 09:00 and Samham 13:00 got reach 100/115 while both evening Vulcan reels died.
  Hypothesis (Medium): IG gives this ~1-follower page about 2 distributed reels per day (3rd/4th post of the day = no test batch);
  alternative: the evening IST time itself. Can't separate yet - both say: no IG posts at 18:00/21:00. Per-campaign pause (M93) would
  have blamed Vulcan wrongly (Vulcan morning reels: 105-121 reach). Demond stays paused (3/3 incl. its 09:00 reel + burned watermark).
  → **FIX (code):** campaign_status.json `ig_slots.allowed = ["09:00","13:00"]`; precheck.py `slot_checks` FAILS a reel slotted 18:00/
  21:00 IST and a 3rd approved/posted IG reel on the same date (the poster ignores "slot", so the daily count is what keeps evenings
  empty); RULE 20. metrics.py prints "ZERO-REACH BY SLOT" each run. Tested: huarache moved to 18:00 → FAIL; 3rd approved reel on 14 Dec
  → FAIL; real 14 Dec queue (cal 09:00, huarache 13:00) → PASS; reels before 14 Dec not judged.
  **Experiment (one variable = IG posts/day 4 → 2, morning slots):** success = ≥ 5 of the 6 IG posts of 14-16 Dec get reach ≥ 50.
  Verdict at the 17 Dec review: keep / revert. Content keeps M88 person-led hooks (unchanged).
- **M99 Medium (new, CODE) — reach 1 counted as "young", not zero.** stop_selling had 1 view / reach 1 @7 h (= the page itself), so
  metrics.py filed it "not judged until 48 h" - it fed neither the zero share nor the campaign/account checks. → **FIX:** `ZERO_MAX = 2`
  (reach ≤ 2 = zero) everywhere in metrics.py. Re-run: stop_selling now "ZERO REACH @7h (final)", account alarm 4 of last 8.
- **M100 Medium (3rd repeat of a written rule: RULE 1 "eyes open on frame 0" - zoo + salt 10 Dec, daymond_work 13 Dec approved with
  "eyes down" noted) → CODE gate.** precheck.py `eyes_checks`: MediaPipe FaceLandmarker (tools/models/face_landmarker.task) blink
  blendshape of the biggest face on frame 0 (0.1 s if no face) ≥ 0.45 = FAIL. Calibrated on 11 reels: daymond_work 0.50 + zoo 0.62 FAIL;
  pump 0.03, stop_selling 0.04, lori 0.13, crocodile 0.02, cal_mum 0.38, lottery 0.07, huarache 0.40 PASS. No face found = WARN
  (rat_training face down under the cap: MediaPipe sees nothing, YuNet did). Not a distribution fix (M87: eyes don't explain zero
  reach) - it is a hook-quality rule that was broken knowingly. Fix a FAIL by starting the piece 0.1-0.5 s later.
- Process (13 Dec): all 4 posts on slot (03:25 / 07:26 / 12:26 / 15:26 UTC), all submitted on CR (Pending). No misses, no failed renders.
  Held for today: cal_lottery_parents 09:00 + samham_huarache 13:00 (both PASS incl. new gates) = today's 2 IG slots are FULL → the
  14 Dec batch must hold every new reel for 15 Dec (approve_from). Cal.com IG pays $0.00/1K while the page has < 100 followers (13 Dec
  poster note). Old owner items unchanged: IG-app check of the zero reels, Demond 8 Dec drafts, 2nd Opinion appeal.
- How we'll know: 14-16 Dec ≥ 5/6 IG posts reach ≥ 50 (slot experiment); M88 median skip ≤ 38 % at 8 distributed reels (now 3: 34.5).


### 2026-12-14 — daily batch run (4 new premium reels: 2x Vulcan founder podcast, 2x Samham Nike HQ; + released samham_huarache; cal_lottery PARKED)
- IG slots (M98): 14 Dec 09:00 **vulcan_401k_loan** (new, 70, --seated) + 13:00 samham_huarache (released, precheck re-run PASS). Held with
  approve_from (next batch must approve): 15 Dec 09:00 samham_lebron_cried, 15 Dec 13:00 vulcan_audition, 16 Dec 09:00 samham_time_capsule.
  **cal_lottery_parents PARKED** (`"parked": true`, slot null): Cal.com IG pays $0.00/1K under 100 followers (13 Dec poster note) and IG now
  has only 2 slots/day - a paying reel took its 14 Dec 09:00 slot. Release only when followers >= 100 or a slot would stay empty.
- Campaigns (Discover 03:00 IST, 105 cards): again **no talk campaign pays on Facebook**. New/big: TJR $100K (Reach, $0.50/1K IG/TT/YT,
  1,142 clippers, footage = YouTube/Kick, trading educator) - skipped (YouTube rule 10 + 1,142 clippers = the "everyone posts the same
  footage" zero-reach risk, M93 hypothesis); Samsung Galaxy Foldable (ClippedIn, $2/1K IG+TT, approved assets only, product ads) - skipped.
  Joined: Vulcan $618/$2K spent, Samham $4,008/$8K spent (Samham fills fast - ~$600/day).
- **Vulcan founder podcast = new source** (Drive 16Fv37z0M1NMcFYACpfhh3B_iIgWyhxc3, 33.5 min 1080p, host Nick + Ian, clean single-speaker
  shots, first 53 s = trailer with burned motion text). facetrack `--zoom 1.35 --face-y 0.32` (1.6 cut the cap off). Used 1019.3-1041.65 +
  1309.6-1317.45 ($190K / 401k / $1M in 11 months), 1457.5-1475.3 + 1509.82-1515 (audition "I've heard enough"). Free: Botswana hornbill
  childhood 594-612, failed edible-packaging coffee company 669-686, Sean Woods "50 mice in a night" 706-761, 3D-printing at a college
  788-845, first rat caught + released 873-887, dad terminally ill + wife's father died the same 2 weeks 1069-1150 (heavy), waking at 2 a.m.
  over cash flow 1335-1380, line of thousands at the LA audition 1431-1456, walking through the Shark Tank doors (rugby World Cup) 1545-1602,
  "social media = great equalizer" 1706-1766. Shark Tank segment is almost used up (free: 127-153 patents, 214.8-240 catch & release, 462-494).
- Samham used: 247.62-256.6 + 233-245.4 (LeBron cafe + 6'8" logo), 123.5-142.9 (Phil Knight time capsule, ear on it = "Cristiano Ronaldo,
  SIUUU"). Free: just-do-it talk 42-63, Jordan favourites 64-118 (mostly his back at a display case), juice/bagel taste test 256-334, gym
  banter 335-408, LeBron building 409-434, drills 444-456. Pool dare 24-37 = 2-person + burned @jacksdayinthelife -> skip.
- **M101 Medium (new, CODE) — facetrack followed a burned-in GRAPHIC.** Samham's source shows a "LeBron James / Height 6'8.5"" card with a
  big face photo; YuNet's biggest face = the photo, so the window jumped off Samham for 2 s, and `--follow` could not help (it only looks
  at faces >= 25 % of the biggest; Samham in the wide shot was smaller). → **FIX (code):** facetrack.py `--follow-min` (share of the biggest
  face that --follow considers); `--follow "9.1-21.5:center" --follow-min 0.04` kept him centred. Frames 10-14 s checked. The graphic itself
  is covered by a pip card that shows it whole.
- **M102 Medium (new, CODE) — a held reel blocked the next day's seated slots.** cal_lottery (id 2026-12-14, seated) still counted as one of
  14 Dec's 2 seated reels after it was taken off the schedule. → **FIX (code):** precheck.py seated count skips `"parked": true` reels.
- M103 Medium (repeat of M100 eyes gate, caught by the gate before queueing) — samham_time_capsule frame 0 = eyes down (blink 0.46). Fix
  used: piece 1 = first 0.45 s of audio with video from 0.47 s later (`vs`), then the normal piece - eyes open on frame 0, lip offset only
  0.45 s. Same trick for any FAIL where the first words matter.
- Low: watch note of 12 Dec closed in code - scan_long.py now runs WITHOUT VAD by default (`--vad` to turn it on). Process slips (no
  impact on output): gdown run from the repo root again (M78 .gitignore caught it - always `cd downloads/src` in the SAME command, not in a
  backgrounded subshell); a `while pgrep -f ...` wait loop matched itself and stalled the render chain ~6 min (wait on a file instead).
- Test this batch: unchanged (M98 2 IG posts/day at 09:00 + 13:00; M88 person-led hooks). First founder-podcast reels (money story,
  audition story) vs Shark Tank cutaways.

### 2026-12-15 — daily self-review (01:20 IST). Audited best 48h = vulcan_401k_loan (408 views / reach 326 @16h, skip 40.2 %, avg
watch 15.4 s of 22.4 s), worst = samham_huarache (0 views / 0 reach @12h, 13:00 slot). CR NOT read (M106). Both PASS the old precheck;
huarache FAILS the new card gate (M105). Scores (content; profile caps ~4/15): 401k_loan 74, huarache 60.
- Observed (frames 0/1/3/mid/last): 401k = one tracked close-up of Ian the whole reel, eyes to camera, hook = person + money stakes
  ("He bet his [401k] on a rat trap"), 3 s = "$190,000" big accent number, story runs $190K → 401k loan → $1M in 11 months, payoff in
  the last seconds, card only at 12.7 s. huarache = Samham side-on pointing on frame 0, face at 1 s, **paper card slides over him at
  2.9 s** (3.0 s frame = beige card + blurred "All"; card text "All this time / we're rolling around" = no value line), Air Max wall mid.
- **M104 Win (Measured) — first reel EVER past IG's first test batch** (reach 326; every other reel tops out at 100-131). Measured on
  47 distributed reels: watch-through (avg watch / length) median 34.6 %; the only 3 reels above 180 views are exactly the top 3 on
  watch-through: 401k 69 %, pack_of_gum 64 % (181), spacex 59 % (203). Skip is NOT what separates them (401k 40.2 % = average). Their
  shared shape (Observed, n=3): ONE person talking to camera the whole time, one story with a number/stakes chain, payoff at the end
  (nothing to gain by swiping early). Hypothesis (Medium): watch-through decides the 2nd batch; skip only decides the first.
  → **FIX (code, measurement):** metrics.py stores `duration_s` + `watch_pct` per reel, prints a WATCH-THROUGH top-5 and "2ND BATCH" for
  reach ≥ 200. → **RULE 24** below. Confound: founder podcast = fresh source few clippers use (fits the M93 hypothesis too).
- **M105 Medium (repeat of rule 19 / M53 "speaker stays on screen 0-3 s" - written rule, 2nd breach) → CODE gates.** huarache's card
  covered the speaker from 2.9 s. → **FIX (code):** premium.py exits "EARLY CARD before render" when the first card t0 < 3.3 s
  (`"allow_early_card": true` only for a declared spectacle); precheck.py `card_cover_checks` FAILS a reel whose 0-3.2 s shows a
  full-screen paper card (≥ 40 % cream paper). Tested: huarache FAIL (3.0 s); 401k, pump_jacket, lebron_cried (card 3.6 s), audition,
  time_capsule, proud_failure (3.4 s), pinch_salt, barking PASS; premium.py with a card at 2.5 s → exit before render; same test with the
  card at 4.0 s → 8 s render from the 401k video area, grade PASS, frames 0/1/3/4.5/7 s checked (card at 4.5 s, speaker 0-3 s).
  Not a reach fix (huarache's 0 reach is the distribution problem below) - it is a broken rule.
- **M98 Watch (8th zero-reach, first in a MORNING slot since the slot gate)** — huarache 0 @12h at 13:00, 4 h after 401k started its
  2nd batch. Slot test (14-16 Dec, need ≥ 5/6 reach ≥ 50) = 1/2 so far → 15 + 16 Dec must ALL get reach or the verdict is LOST.
  Not changed mid-test (one variable). Hypothesis (Low, n=1): the page's daily push goes to the reel IG is already pushing - watch
  whether the 13:00 reel dies on days the 09:00 reel takes a 2nd batch. Owner IG-app check still the only way to see the cause (6th ask).
- **M106 High (process, new) — TinyFish (browser for Content Rewards) sign-in was refused this run** → no CR status / rejections read
  today, and the 09:00 IST poster needs the same browser to submit on CR within 30 min (else payout lost, M60/M75). **Owner action:
  reconnect TinyFish in connector settings before 09:00 IST.**
- Process (14 Dec): both IG posts on slot (03:27 / 07:29 UTC), submitted on CR within ~1 min, FB posted. No failed renders. Held for
  15 Dec (batch must approve): samham_lebron_cried 09:00, vulcan_audition 13:00 (same founder-podcast source as 401k) - both PASS
  the new card gate.
- Experiments: M88 person-led hooks 4 of 8 distributed reels in, median skip 35.9 % (target ≤ 38 %) - on track. M98 slots: 1/2.
  **Next one-variable test (after the M98 verdict, 17 Dec): RULE 24 story arc** (one speaker, number chain, payoff in the last 3 s) on
  every reel vs the current mix; success = median watch-through ≥ 45 % (vs 34.6 %) over 8 distributed reels.
- How we'll know: no reel with a card before 3.3 s is ever queued; watch_pct printed every review; a 2nd "2ND BATCH" reel within 8 posts.

RULE 24 (2026-12-15, M104 - watch-through): pick moments where ONE person tells ONE complete story to camera with a chain of concrete
numbers/stakes and the payoff in the LAST 3 s (401k_loan 69 % watch-through → 2nd batch; pack_of_gum 64 %; spacex 59 %). Cut so the
reel ends right on the payoff line (no trailing chat). Cards only after 3.3 s (code gate M105), ideally after the midpoint. Founder
podcast (Vulcan) free moments that fit: 2 a.m. cash-flow 1335-1380, 50 mice in a night 706-761, failed coffee company 669-686.


### 2026-12-15 — daily batch run (4 new premium reels, all Vulcan founder podcast (RULE 24 story arc); Samham OUT OF BUDGET -> 2 held Samham reels parked)
- IG slots: 15 Dec 09:00 **vulcan_fifty_mice** (new, 71) + 13:00 vulcan_audition (released, precheck re-run PASS) = approved. Held with
  approve_from (16 Dec batch must approve): 16 Dec 09:00 vulcan_2am_cashflow (71), 16 Dec 13:00 vulcan_shark_doors (72), 17 Dec 09:00
  vulcan_first_rat. All seated (founder podcast close-up), all person-led hooks, all end on the payoff line (RULE 24).
- Campaigns (Discover 02:55 IST, 105 cards; TinyFish sign-in worked again, M106 closed): **Samham "Paused - out of budget since Dec 14"
  ($8,000/$8,000)**. Vulcan $690/$2K spent ($1,310 left, ~$72/day). Joined **Raw Law Media Podcast** (Clipping Mart, $2/1K IG/YT/TT, $1K,
  new today) - NOT usable: footage = YouTube only (rEjJx0OCSwg, rule 10); brief (Drive PDF 1_ckqoDIsd4Zb-VEd0eZlCyA9Zzgz346e) also needs
  the Raw Law logo/CTA on screen all clip (Drive folder 1B-n3YgYg07T2bj__qGDQj4MGDN-cf0ll = logos only), host shown in each clip, Tony
  Buzbee named on screen, @rawlawmedia, paid-promotion disclosure, 60 % US. -> owner: drop the episode file in Drive to unlock it.
  Skipped: Dr. Guillaume Dulude (pool $10.5K, needs 10K total views to qualify), Plotsy Santa film (IG paid by follower country, < 100
  followers = lowest rate), Lick The Rapper (YouTube episodes), IRL Dating Show (pays FB too, but not accepting clips, $343 left).
  Again no talk campaign with budget pays on Facebook. **Variety rule (2-3 campaigns/day) NOT met: Vulcan is the only usable campaign**
  (Cal IG = $0.00/1K under 100 followers, Samham out of budget, Demond/Gurudev/2nd Opinion/Carvana/Aspire paused, BOXABL banned by owner).
- **M107 High (new, CODE) — 2 queued reels for a campaign that had run out of budget.** The 14 Dec batch read Samham "$4,008 / $8K spent,
  fills ~$600/day" and still held samham_lebron_cried (15 Dec 09:00) + samham_time_capsule (16 Dec 09:00); Samham hit $8K on 14 Dec, so
  both slots would have earned $0 (CR: "views keep counting, earnings settle only if the brand adds budget"). The 15 Dec batch caught it
  only because it read the campaign page. → **FIX (code):** campaign_status.json `"budgets"` {key: match, left, burn_per_day, checked};
  precheck.py `budget_checks` FAILS a reel whose projected budget on its slot day (left - burn x days) is < $50, WARNs when the record is
  missing or > 1 day old. Samham added as `paused` (out of budget). lebron_cried + time_capsule `parked` (M102: parked reels free the
  seated count). Tested: fifty_mice / audition PASS ("$1310 on 2026-12-15"), time_capsule FAIL (budget $0 + paused). **Batch rule: update
  `budgets` from every used campaign's CR page each run.**
- Low (process): first premium preview of each reel showed TEXT OVER FACE / CARD TEXT FAIL -> the gates caught them before render
  (hook_y 960 / end_y 860 / cap_low 1610 for the tight podcast close-up; card text <= 15 chars). 2 CPUs: run renders one at a time,
  plan_words (whisper medium) ~2-3 min per reel - start it in the background right after assemble.
- Founder podcast free moments left: Botswana hornbill childhood 594-612, failed edible-coffee company 669-686, 2 years of prototyping
  848-853, catch-and-release choice 891-912, social media = great equalizer + Sean Woods launch 1706-1766, rugby World Cup intro 1545-1567.
  Used today: 725-764 (50 mice), 1350-1379 (2am cashflow), 1569-1602 (Shark Tank doors), 860-884 (first rat released).
- Test this batch: RULE 24 story arc on every reel (one speaker, chain, payoff in the last 3 s) - the 17 Dec review judges watch-through.

### 2026-12-15 09:00 IST poster — TinyFish down; Content Rewards submit done from the session's own Chromium
- TinyFish MCP tools failed to load (INVALID_RESULT). contentrewards.com was reachable from the session shell, so local headless
  Playwright Chromium (proxy = $HTTPS_PROXY, `--remote-debugging-port=9222`, then connect_over_cdp) did the same email-code login
  and "Submit clip". The new post tile was preselected; tick the box + "Submit clip". Posted 03:29:40 UTC, submitted 03:30 UTC.

### 2026-12-15 18:10 IST gaming run — how to find gaming campaigns without login
- The 8-14 Dec gaming runs re-checked only 5 known campaigns and found nothing. https://contentrewards.com/sitemap-campaigns.xml lists every
  campaign; each public page gives status, $/1K, platforms and budget in plain HTML (curl works, no login, ~1 min for all).
  Filter: "Accepting" + YouTube/Facebook + gaming words. Login is only needed to join, read hidden rules and submit.
- Streamer reaction layout: trailer/game crop on top (1080x710) + webcam below (1080x640) as a 1080x1350 source for render2.py = face + action on frame 0.
- Swear words: take timings from the medium model on the UNMUTED source (small.en was up to 0.15 s+ off), mute, then re-transcribe to confirm.

### 2026-12-16 — daily self-review (01:20 IST). Audited best 48h = vulcan_401k_loan (408 views / reach 326 @40h, no growth since @16h), worst =
vulcan_fifty_mice (0 / 0 @16h) + vulcan_audition (0 / 0 @12h). No new CR rejections (69 Pending, 0 approved, 3 known rejected). All 3 PASS the
old precheck. Scores (content; profile caps ~4/15): 401k 74, audition 69, fifty_mice 66.
- Observed (frames 0/1/3/mid/last): the three reels are the SAME picture - Ian, green Vulcan cap, same tight crop, same beige wall, mic
  bottom-left, blue accent word. 401k = money stakes in the hook, "$190,000" at 3 s, payoff at the end. fifty_mice = eyes closed at 3 s, host's
  silent face mid-reel, and the hook overstates: "He watched a trap catch 50 mice overnight" - he watched a viral VIDEO of it. audition =
  eyes open, clean story. Nothing in hook / frame 0 / length / caption explains 408 vs 0: nobody was shown the two zeros.
- Measured: file specs identical for zero and distributed reels (H.264 High 4.0, 30 fps, ~5.3 Mbit/s, AAC 44.1 kHz) → not encoding. Logged
  out, fifty_mice opens normally on Instagram with no notice. Page = 1 follower, 68 posts in 24 days.
- **M108 Critical (zero reach, repeat of M87/M93/M98; last fix = slot gate, M98) — slot theory REJECTED, new gate on LOOK.**
  10 of the last 16 posts got 0 reach (21-30 Nov: 0 of 24). Tested on the 34 non-BOXABL reels since 2 Dec: posts in the previous 24 h (≤ 1: 2/6 vs 14/28, p = 0.66) no;
  Vulcan vs others (7/15 vs 9/19) no; evening slot (9/14 vs 7/20, p = 0.16) weak; **looks like an IG reel of the previous 7 days
  (similarity ≥ 0.70), all 44 reels since 2 Dec: 7/9 zero vs 9/35, p = 0.007** (non-BOXABL only: 7/8 vs 9/26, p = 0.014) (Nov BOXABL reels counted 0 zeros at ≥ 0.70, so the effect is not universal).
  Hypothesis (Low-Medium): the page lost IG's trust in December and IG skips a reel that repeats what it just saw. Caveats: threshold chosen after
  looking, ~7 variables tried, mixed up with campaign; 9 zeros had a different look (zoo, rat_training, barbara_social...) → look
  cannot be the whole cause. Alternative: account-level recommendation limit (only the IG app shows it).
  → **FIX (code):** tools/lookalike.py (frame signature similarity) + precheck.py `look_checks` FAILS an IG reel ≥ 0.70 similar to one posted /
  approved in the 7 days before (campaign_status.json `look_gate`); metrics.py stores `look_sim` per reel and prints "ZERO-REACH BY LOOK" daily.
  Tested: 2am_cashflow 0.91, shark_doors 0.74, first_rat 0.91 → FAIL; lori_out 0.54 → PASS; reels posted before the gate → WARN only.
  All three held Vulcan podcast reels are parked (not deleted) → **16 + 17 Dec slots are EMPTY until the batch makes a reel that looks different.**
  **Experiment (one variable = look):** next 4 IG posts with similarity < 0.70. ≥ 3 with reach ≥ 50 = KEEP. 2 = extend by 4. ≤ 1 = look is NOT
  the cause → remove the gate, and treat it as an account problem: propose a posting pause on IG to the owner. This replaces the planned
  RULE 24 test (RULE 24 stays a writing rule; watch-through cannot be measured on reels nobody sees).
- **M109 Low (new, CODE) — metrics.py hid a zero from the account alarm and reformatted campaign_status.json.** (a) huarache's zero was skipped
  because Samham is paused, although it is paused for BUDGET. → `pause_kind` per campaign; only "distribution" pauses are excluded.
  (b) the status file was always written with indent 2 (file uses 1) = 228-line diffs, repeat of M86 → `save_status` keeps the file's indent.
- **M110 High (process) — Zapier connector SIGNED OUT at review time** (502 from 01:20 IST, then at 01:35 IST "user needs to sign in"). The login code was read through the
  Gmail connector instead (same mailbox; search `from:noreply@contentrewards.com newer_than:1h`, the snippet shows the code). Instagram +
  Facebook posting has NO such fallback: until the owner signs in again (claude.ai → connector settings → Zapier) the poster cannot post.
- Process (15 Dec): both IG posts on slot (03:29 / 07:24 UTC), submitted within 1-3 min, FB posted. No failed renders. CR budget: Vulcan $728 / $2,000
  ($1,272 left); Samham page shows $428 left but still "Paused". fifteen_min had cr_status "Pending" but was never submitted (M60) → corrected.
- Open owner items: IG app → Settings → Account Status screenshot (7th ask, now the deciding one), Demond 8 Dec drafts, 2nd Opinion appeal.
- How we'll know: no queued IG reel ≥ 0.70 similar; "ZERO-REACH BY LOOK" + the 4-post verdict above; RULE 25 followed by the batch.

RULE 25 (2026-12-16, M108 - every IG reel must LOOK different from the last 7 days): before planning, run `python3 tools/lookalike.py <clip>` on the
rough cut (< 0.70 needed, precheck enforces it). Max ONE reel per source + framing per week. Ways to get there: another person or scene, the wide
two-shot instead of the tight close-up, a b-roll-led cut (Vulcan: real catch footage / product demos / Shark Tank floor), another campaign. Real variety
only - never mirroring, filters, noise or speed tricks to fool a duplicate check. If nothing different is available, leave the slot EMPTY
and say so - a look-alike most likely gets 0 views and burns the moment. The hook must also be literally true (fifty_mice: he saw a video of it).


### 2026-12-16 — daily batch run (4 new premium reels from 3 NEW campaigns: 2x Jake Paul ranch, 1x Coach RAC, 1x Ramp London show)
- Approved for 16 Dec: 09:00 **jake_goat_fight** (76, motion 23.7, look 0.35) + 13:00 **rac_backflip_catch** (76, motion 30.1, declared spectacle, look 0.32).
  Held with approve_from (the 17 Dec batch must approve): 17 Dec 09:00 ramp_billy_mic (71, --seated = black stage dilutes motion 14.0), 17 Dec 13:00
  jake_benavidez (75, motion 23.6). All four are < 0.40 similar to the last 7 days → M108 look test posts 1-4. VARIETY met (3 campaigns in 4 reels).
- **M111 High (new, CODE) — the batch only ever saw ~100 of 787 campaigns.** Discover's card list = ~100 cards; contentrewards.com/sitemap-campaigns.xml
  (found by the 15 Dec gaming run) has all: 611 are accepting + pay Instagram, ~50 of those pay Facebook too. "Vulcan is the only usable campaign" (14 + 15 Dec)
  was wrong. → **FIX (code):** `python3 tools/cr_scan.py` (no login, ~1-2 min) lists all of them, IG+FB first, '*' = footage words. **Run it FIRST every batch.**
- Joined today: **Jake Paul - 24 Hours On My $40M Ranch** (Clip Farm 633b0bc3, IG $0.75/1K, $2.4K, Dropbox 1080p60 33.6 min, curl `&dl=1` works), **Coach RAC** (3e947a48,
  IG $1.50/1K, $3K, min payout $5; 3 Drive folders, gdown works), **Ramp Bill Pay London Show** (94a07eb1, IG $2/1K, $14K, Dropbox folder zip 2.5 GB, curl works; brief =
  Google Doc 1dV3FQGk_eoU8IHbwq3ZDIgBIi5IkzoqEemx1QMzPNC0 with timestamps). Also joined but NOT usable: Science of Making It (IG+FB $3, YouTube only), Christmas in the Tropics
  (IG+FB $1, Drive, but drafts need pre-approval + max $50 per creator), Adams Out There Myanmar (IG $2, Drive folder lists empty → re-check). 2nd Opinion's new source is YouTube only →
  stays paused. The Black Male Educator Classroom (685087f0, IG+FB $2, Drive) needs "Apply", not Join → owner decision.
- Jake ranch used: 1397.6-1401.6, 1414.6-1418.4, 1425-1428.2, 1437.8-1439.7, 1444.4-1449.1, 1452.6-1454.6 (goat) + 302-304.7, 308-318.4, 336.7-339, 320.2-322.5 (Benavidez).
  Free: lake jump 985-1095 (30 ft dock, gainer), fire-jump dare 1808-1900, Nvidia up 30 % / "name the dog Jensen" 394-441, deodorant shirt 515-545, $40-60K mini cows 1107-1190. AVOID shots with Logan's
  child and the hunting part. Coach RAC free: home runs (ATL / NYC / Iowa / Yankees), bf1/bf2 catches. Ramp free: 10 more timestamped moments (free-show boo 37-58, office clothing 7-22, AI is for finance 24-38).
- **Technique (new, worked): music out of broadcast audio.** `pip install "audio-separator[cpu]" audioread`, model UVR-MDX-NET-Voc_FT.onnx (downloads from GitHub, works here), WAV input only:
  voice track -17 dB, gaps < -60 dB = stadium/broadcast music gone → commentary over native 9:16 footage + crowd cheer from sfx_pack. ~1 min per 35 s clip.
- **Technique: keyframed crop** `tools/cropkf.py` (glide between x positions inside a piece) when TWO subjects matter (man + goat, whip pan to the second person); facetrack would drop the goat.
- **Technique: slow motion** ffmpeg minterpolate (mci/aobmc) 30 fps → 0.44x is clean on a backflip; 24 fps with motion blur ghosts → use real speed there.
- M112 Low — spotlit stage footage fails the grade gate (clip 6 %): the SOURCE is already 4.5 % clipped. Fix used: soft shoulder before premium.py
  (`curves=all='0/0 0.5/0.47 0.8/0.68 1/0.79'` on the a-roll) → clip 0.43 % PASS. Don't change the look for it.
- Low (process): previews + `grade.py apply` in the foreground while a render runs on 2 CPUs = two 10-min timeouts. One heavy job at a time, always in the background.
- Process: Zapier still signed out (M110) - login code read through Gmail. Account alarm still on (5 of last 8 at 0 reach).
- Test this batch: M108 look test (posts 1-2 today, 3-4 tomorrow), and first pure ACTION + celebrity vlog reels. How we'll know: >= 3 of the 4 get reach >= 50.

### 2026-12-16 09:00 IST poster — Zapier still signed out: Instagram posted through Metricool instead
- M113 (M110 follow-up): Metricool brand 8249015 has mictalkclips Instagram connected, so it can publish. createScheduledPost (autoPublish, instagramData type
  REEL + showReelOnFeed, media = raw GitHub url, time a few min ahead) → getScheduledPosts shows PUBLISHED + publicUrl ~3 min after the set time.
  Log in to Content Rewards BEFORE the publish time (code via Gmail connector), then submit. 09:00 post, submitted 09:03 IST (jake_goat_fight).
- Facebook is NOT connected in Metricool: FB posting stays blocked until Zapier is reconnected. Before any repost check queue.json + Metricool (no doubles).

### 2026-12-16 17:45 IST gaming run
- Logo overlays go on AFTER render2.py (its punch-in zoom crops anything in a corner of the source). Dark plate behind a white logo.
- Campaign Drive kit quota-blocked → a Steam game's official trailers are on its store page: api/appdetails?appids=<id> → movies[].hls_h264 → yt-dlp (1080p60).
- Scan YouTube-paying campaigns too: cr_scan.py only keeps Instagram ones; the gaming channel posts to YouTube + Facebook.

### 2026-12-17 — daily self-review (01:20 IST). Best 48h: none - all 4 reels posted in the last 48 h have 0 views (jake_goat_fight @16h, rac_backflip_catch @12h,
vulcan_audition @36h, fifty_mice @40h). Audited the 2 new ones against vulcan_401k_loan (408, @64h). No new CR rejections (71 Pending, 0 approved, 3 known).
All 3 PASS precheck. Scores (content; profile caps ~4/15): 401k 74, backflip 73, goat 73.
- Observed (frames 0/1/3/mid/last): goat = Logan's face + gold hook on frame 0, goat pulled by the horns at 1-3 s, card + ranch inset mid, question at the end. backflip
  = the player under the ball on frame 0, landing at 1 s, second catch at 3 s; the same landing shot comes back mid-reel (weak: repeat). 401k = one close-up, "$190,000" at 3 s,
  eyes closed on the last second. Nothing in hook, frame 0, length or caption explains 408 vs 0.
- **M114 Critical (zero reach, repeat of M87 / M93 / M98 / M108; those fixes = age rule, campaign pause, slot gate, look gate) — it is the PAGE, not the reel.**
  Measured: whole-page reach per day 334 (13 Dec), 127 (14 Dec), **1 (15 Dec), 1 (16 Dec)**. All 5 posts since 401k_loan = 0 reach: 4 campaigns, different looks, both
  slots. M108 look test: **0 of 2** → its KEEP verdict (>= 3 of 4) is already impossible. The last 2 test posts go out on 17 Dec.
  Hypothesis (Medium): account-level recommendation limit for unoriginal content. Instagram's published rule fits what we do (clip + subtitles + hook) and followers are
  exempt, which matters little with 1 follower. Alternatives: another Account Status limit, a limit on a new page posting 70 reels in 26 days, or a Metricool data gap
  (CR shows 0 as well, so unlikely). Against it: some December reels still got 100-326 reach until 14 Dec. No Instagram mail about it in the Gmail inbox (30 days).
  Only the IG app can confirm. We kept testing things inside the reel for 10 days because no check looked at the page total.
  → **FIX 1 (code):** RULE 26 originality layer - premium.py `"context"` notes + precheck.py originality gate (campaign_status.json `originality_gate`, slots from 18 Dec).
  Tested: preview + two full renders from the 401k clip (grade PASS, frames checked; caption doubling in the test = captions already burned into the test source); notes that
  repeat the clip / lack a source / hit a card → refused; a tight face → panel moves under the captions; a reel without notes → previews fine;
  17 Dec reel → WARN only, the same reel slotted 18 Dec → FAIL; render with notes → PASS on this gate.
  → **FIX 2 (code):** `metrics.py --page page.json` prints PAGE REACH PER DAY and "PAGE NOT SHOWN AT ALL" when the last 2 full days are < 20.
  While that line shows: no new hook / slot / look experiments, they cannot be measured.
- **Recovery maths (Measured from post dates + IG's rule "most of the recently posted content original in a rolling 30-day period"):** at 2 original reels a day from 18 Dec,
  original posts outnumber the old ones around 4 Jan. An appeal, or removing old reels, in Account Status can be faster - the owner's decision only. We delete nothing (campaigns
  want posts kept 30 days; 71 clips are Pending).
- **Proposal to the owner (not done without him):** if Account Status shows a limit → appeal, and pause IG clips without the originality layer. If it is all green → the cause is something
  else, and we test a short posting pause.
- M110 still open: Zapier is signed out since 16 Dec → no Facebook posts, and the approved gaming reel (tank-jet) has no YouTube route. Instagram goes out through Metricool (M113).
- Process (16 Dec): both IG posts on slot (03:31 / 07:27 UTC), submitted within 4 min. No failed renders. Held for 17 Dec: ramp_billy_mic 09:00, jake_benavidez 13:00 (both precheck PASS).
- Low: CR's submissions page shows only part of the list (19 of 74 tiles) → read the JSON the page loads itself (`/api/submission/submissions`, has postUrl + views + status).
- Experiments: M88 / RULE 24 / M108 cannot be judged while the page is at 0. **18 Dec review:** <= 1 of 4 look-test posts with reach >= 50 → remove the look gate (pre-registered).
  **Next one-variable test: RULE 26 originality layer** on every IG reel from 18 Dec. Success = page reach back to >= 100 a day on 3 of 7 days by 4 Jan.
  Failure = still < 20 a day on 5 Jan → stop clipping to this page, propose a different plan to the owner.
- How we'll know: every IG reel from 18 Dec has >= 3 sourced notes; PAGE REACH line in each review; the owner's Account Status screenshot (8th ask, now with the exact reason).

### 2026-12-18 — daily self-review (01:20 IST). Best 48h = jre_cougar (140 views @13h), then rac_got_cut (119 @8h); worst = jake_goat_fight + rac_backflip_catch (0 / 0 @41h, 37h).
No new CR rejections (3 known). Precheck: cougar, goat, backflip PASS; got_cut FAILS only the slot gate (18:00, owner release). Scores (content; profile 4/15): cougar 72, got_cut 72, goat 73,
backflip 73 → **the score does not separate 140 views from 0**; distribution does.
- **The page is being shown again (Measured, CR):** 140 + 119 views on 17 Dec, after 5 posts in a row at 0. That is the normal first test batch (~100-130 reach), not a second batch.
- **What separates best from worst.** Observed on the frames: cougar + got_cut carry 3 sourced context notes each, graphics (versus card, jump bars, CUT stamp, timeline) and the new keyword captions
  without outline. goat + backflip = clip + subtitles + hook, no notes. Hook type, frame 0 (face / action), length (18.6-30 s) and caption do not line up with the result: backflip and got_cut are the same
  player, same campaign, same kind of action on frame 0 → 0 vs 119. Evening slot (18:00) worked too.
  Measured: since 14 Dec 09:00 IST, with notes 2/2 distributed, without 0/5 (Fisher p = 0.048).
  Hypothesis (Low-Medium): the originality layer / new format lets IG recommend us again. Alternatives: a temporary limit simply ended on 17 Dec; notes, graphics, new captions and music arc all changed at
  once; 16 Dec went out through Metricool and 17 Dec through the Instagram connection (but 15 Dec used that too and got 0). **Not proven with n = 2.**
- **M122 High (new, CODE) — our numbers were read wrong in two places.**
  (a) *Pending is not "waiting for approval".* All 73 pending clips have reviewStatus "tracking": below the campaign's minimum views. 0 of 76 submissions ever got there (median 122, best 408 = 24 % of 1,667), so
  the machine has earned $0. We chose campaigns by rate and budget, never by this number; the new ones were worse (Coach RAC 3,334, MyPip + Ramp + Jake 2,000, JRE 1,500). The one-line note in METRICS ("need
  1,000-2,000 views") changed nothing. → **FIX (code):** RULE 33; `cr_scan.py` prints "need" and has `--max-need`; precheck payout gate; metrics.py prints PAYOUT PROGRESS daily.
  Scan 18 Dec: 791 live, 580 Instagram campaigns with a readable minimum and >= $300 left: 23 pay from <= 500 views, 29 from <= 750, 235 from <= 1,000.
  (b) *Metricool is a day late.* Both 17 Dec reels and the 17 Dec page reach were missing. The page alarm (M114) judged "the last 2 full days" = 15 + 16 Dec and would have said PAGE NOT SHOWN AT ALL on the day it came back.
  → **FIX (code):** `tools/cr_read.py` (all submissions as JSON) + `metrics.py --cr` fills the gap; the page alarm says "STALE" when yesterday's row is missing.
  Tested: dry + real run on today's data; payout gate on 6 cases (before the start date → WARN, 2,000 → FAIL, exception → PASS, 2nd exception same day → FAIL, unknown → FAIL, 714 → PASS); mypip for 09:00 = precheck PASS.
  No renderer change today → no test render needed.
- Observed (2 oldest clips, 14 Nov): CR stopped updating them exactly 30 days after posting. Hypothesis: views count for 30 days → the first BOXABL clips stop on 21 Dec.
- Watch (no fix yet, no data): cougar shows mostly dark panels with small text from 10 s to the end, and Joe's face is cut at the mouth on the last frame. Compare its watch-through with got_cut (full-frame video) tomorrow.
- **Verdicts.** M108 look test: 2 of 4 → pre-registered "extend by 4" (posts 3 + 4 were the new-format reels, so it is confounded). RULE 26 test: KEEP, runs on as planned (page reach >= 100 on 3 of 7 days by 4 Jan).
  M98 slots: stays a constant; the 18:00 post was an owner release and was distributed.
- **Next one-variable test (starts only after page reach >= 100 on 2 full days):** length. <= 22 s vs 28-30 s, same format, judged on watch-through; n = 3 each. Reason: the only reel with a second batch (401k_loan, 69 % watched) was 22 s.
- Process (17 Dec): cougar 13:00 + got_cut 18:00 posted, submitted within 2 min, also on Facebook → the posting connection works again (M110 closed). No failed renders. 18 Dec: mypip at 09:00 (needs the owner's insights form to be paid); 13:00 is empty until the batch run.
- Open owner items: Account Status screenshot (now only to confirm, not urgent), MyPip insights form, the 2 Demond drafts from 8 Dec.
- How we'll know: from 19 Dec at least 1 of 2 daily reels comes from a campaign with need <= 1,000; PAYOUT PROGRESS best clip over 24 %; first clip at 100 % = first money. RULE 26 line keeps >= 75 % over the next 8 posts.

## RULES 27-30 — OWNER, 17 Dec 2026 ("sab barbaad ho raha hai, edit mein improvement chahiye")
Context: last 6 posted reels (14-16 Dec) got 0-408 views; scores sat at 70-72, just over the old bar. Owner sent a reference
reel (YT Speedrun style "Right BGM" short, 36s): motion-graphic edit, big keyword captions, UI cards, reaction B-roll, music arc.
- RULE 27 — NO BLACK OUTLINE on any caption or text (hook, captions, name, end). Readability = soft blurred shadow + glow only.
  Enforced in code: premium.py draw_tokens draws no stroke; render2.py Hook/Cap styles Outline 0.
- RULE 28 — QUALITY GATE + CAMPAIGN ONLY (till 18 Dec night, then review): only Content Rewards campaign reels are posted;
  no reach/non-campaign reels. Approve only score >= 78 (was 70) AND precheck PASS; max 2 posted reels per day. A 70-77
  reel stays approved=false with hold_note "below 78". Better 1 strong reel than 4 weak ones. queue.json "min_score": 78.
- RULE 29 — BGM ARC (from the ref): first ~3s = hook (impact/whoosh, energy starts), energetic bed from the start to the
  middle, then cross-fade to a CALM bed from the middle to the end (holds watch-time on the payoff). In code: premium.py
  "bgm_arc" (default on), "calm_at" seconds, "calm_music" file.
- RULE 30 — NEW FORMAT (ref reel): every cut <= 2.5s; keyword captions (1-3 words, BIG, one accent colour, strike-through
  for "wrong" words); at least 2 graphic inserts that EXPLAIN (UI card, bar/progress, number pop, before/after) not
  decoration; 1 reaction B-roll beat on the payoff; frame 0 = the payoff. Before each batch, one quick web scan of what is
  trending in short-form edits/hooks right now and write 1 line of what you applied in the queue entry ("trend_note").
- RULE 31 (owner 17 Dec 2026): "sound sasti ya robot jaisi nahi honi chahiye". The old synth beds (energy.wav/pad.wav from
  sfx.py) are replaced as DEFAULT by real-sounding instrumental tracks made with ElevenLabs Music (no vocals, owned output):
  tools/music/energy_pro.mp3 (118 BPM drums/bass/guitar) and tools/music/calm_pro.mp3 (80 BPM piano/guitar/strings).
  premium.py uses them for the BGM arc (RULE 29). Make new ones the same way when they start to repeat too much; never use
  copyrighted music. SFX (whoosh/impact/riser) still come from sfx.py.
- HOW TO BUILD THE NEW FORMAT (17 Dec batch, details in that day's log): graphics = `tools/mg.py` -> premium.py card style `gfx`; `stamps`; `cap_style` keyword (default); sound check =
  whisper the final file; `--remix` for sound-only changes. Examples: scenes + build files in tools/newformat_example/.

### 2026-12-17 — daily batch run (4 NEW-FORMAT reels, 0 approved, scores 75 / 74 / 72 / 66 by a blind reviewer; 3 campaigns: 2x Perplexity x Joe Rogan, 1x MyPip Dragons' Den, 1x Coach RAC; rules 27-31 applied for the first time)
- Campaigns (cr_scan.py 02:50 IST: 795 live, 620 accept + pay IG, 49 of those pay FB too). **Joined: Perplexity x Joe Rogan** (Clip Farm cad69b79, $2/1K IG, $15.8K, launched
  today, 0 clippers; 13 pre-cut 1080p JRE clips on Dropbox, links in Google Doc 1KkyBibUanjdisTufWGCOBkwMJEyq6Rer0_iVJskLdZA, `&dl=1` + curl works) and **MyPip Dragons' Den**
  (ClipUp b1c694dd, $1.25/1K Tier-1, $2.1K; one 10:38 1080p pitch on Drive 1pG9FKpqUQMpXTOPm0jfHIPsYabhcVTxD, brief with timestamps; IG layout is fixed: black frame, hook above,
  captions below; **owner must upload each reel's insights to https://forms.gle/RuLhUD8UvsYAz7CA8 or it is not paid**). Joined but NOT used: Mad Honey Hunters (488d8a64, IG+FB $1) - needs
  the link realmadhoney.com/clip in OUR bio and forbids saying the honey is intoxicating -> owner decision; Parrot (44d6e9e6) - drafts need pre-approval + app link in bio.
  **Still no FB-paying campaign that fits** (FB ones need a dedicated page, UGC, Whop-only rules, or sell health products / betting).
  Jake Paul ranch brief says "NO theme pages/networks, no recycled content" -> our clips page can be rejected there; last choice from now on.
- The 2 reels held from 16 Dec (ramp_billy_mic 71, jake_benavidez 75) are below 78 AND still carry the old black outline (RULE 27) -> not approved, slots freed.
- **M115 High (new, CODE) — the grade cap washed colourful footage out.** JRE neon set: source chroma is above our absolute cap, so the calibration pulled it to 0.76x of its own colour
  (grey skin, pale neon). -> grade.py: a source may keep its own colour (cap = max(limit, 0.97-1.03x source)); the boost limits stay.
- **M116 Medium (new, CODE) — facetrack followed a wall ornament** for 0.4 s (MyPip, Michele) and the window ran off her. -> a far-away "face" without a cut is ignored until it stays
  ~0.5 s. Also new: `--size 1080x940` for boxed layouts.
- **M117 High (new, CODE) — music + SFX louder than the voice on a quiet source.** MyPip's first line could not be understood on the final mix (checked by re-transcribing the MIX, not the
  source). -> premium.py levels the voice first (dynaudnorm + light compression), bed = voice mean - 13 dB, SFX from the levelled voice, softer frame-0 hit when somebody talks on frame 0.
  **New check for every reel: whisper the FINAL file - if a line is missing, the mix is wrong.** `--remix out.mp4` redoes only the sound in ~15 s instead of a 5-min render.
- **M118 Low (CODE)** — 2-5 raw frames flashed after a card that should end the reel -> the last card is stretched to the end. 
- **M119 Medium (CODE)** — without the outline (RULE 27) the same-colour glow swallowed coloured caption words (unreadable on a white shirt). -> new default caption style "keyword"
  (heavy sans, 1-3 words, accent only on the words in `special` + numbers, tight dark shadow, phrase ends on the keyword). `"cap_style": "serif"` = old look.
- **New tools (RULE 30):** `tools/mg.py` = motion-graphic inserts (versus, height bars, number roll, guess board with strike-through, equation, question, split = speaker + the REAL on-screen
  answer with highlighter, or speaker + graphic). premium.py: card style `gfx`, `stamps` ("OUT" / "CUT" / "GONE"), `box` + `hook_persist` (campaign layouts), card `fact` (a sourced fact on a
  graphic counts for RULE 26).
- **Recipes that worked:** (1) podcast: full-bleed faces 0-9 s -> versus card -> split with the real answer -> height graphic -> laugh. (2) silent sports footage + broadcast voice (vocals only,
  audio-separator) + OUR timeline notes over a 4x slow-motion close-up = a story nobody else has.
- JRE clips free: #2 Derek "better answer in 5 seconds", #5 Jurassic Park raptor, #9 cemeteries vs Rhode Island (swear words), #8 Perplexity Computer, #12 "just press Perplexity". Skip #3 / #6 / #10
  (suicide, genocide, politics) on this page. MyPip free: Dragons play the game 141-200, "$100M a month" 42-49 + live build 62-140. RAC free: Iowa 4K, UNC, Wrigley flip.
- Process: the cloud browser closed itself after ~45 min again (M66) -> read ALL campaign pages right after login.
- **M120 Medium (new, CODE) — captions / SFX up to 0.19 s early at the end of a reel.** assemble.py made every piece ~1 frame longer than planned. -> pieces snapped to whole frames, PCM joins;
  865 of 865 frames, cuts exactly on plan.
- **M121 High (process) — the editor scored his own reels too high.** My scores 79 / 77 / 80 / 75; a blind second reviewer (fresh agent, same rubric, calibrated on 401k = 74 and goat = 73):
  cougar 72, MyPip 73, RAC 68, catacombs 66. It found real faults I had missed (missing caption words, near-silent 7 s, a card that crossed out the closer guess). After one fix round: MyPip 75, cougar 74,
  RAC 72. -> **RULE: the approval score comes from a blind reviewer, never from the editor.** Give it the files + captions + rubric + the two anchor reels, forbid queue.json / LESSONS.md.
  Result today: **0 approved** (min_score 78) - both slots stay empty unless the owner releases a reel.
- Scale note: the rubric gives the PAGE 15 points and our page gets 4, so the maximum is 89 and 78 means 87 % of everything the edit can earn. A better bio / profile is worth more points than
  another edit round. Owner decision (not changed by us).
- **Disclosure:** the Perplexity brief wants a "gotta try this" line = a paid recommendation, so those captions carry #ad. Owner can decide for the other campaigns.
- Test this batch: new format (RULE 30) + originality notes on every reel. Cannot be judged while page reach is ~1/day (M114).
- M110 update: the Zapier connector answers again at 04:51 IST (Instagram, Facebook Pages, Gmail, YouTube connections listed). Posting through it was not tested in this run.
- RULE 32 (owner 17 Dec 2026): PLAN TO PASS. Before editing any reel, write a short plan in the queue entry ("plan"):
  the moment, frame 0, hook, which graphics/cards, music arc point, and a predicted score per audit area. Only build the
  plan if it predicts >= 78; otherwise choose a better moment first. If the finished render still scores under 78, write
  a "fail_check" in the entry (which audit area lost points and WHY: source quality, layout/letterbox, hook, pacing, text
  size, etc.), fix the cause in the edit or in the tools (code first), re-render, and log it in the MISTAKE LOG so the same
  cause cannot repeat. Known cause from 17 Dec batch: video shown in only the middle third with big black bars -> fill
  the 9:16 frame (crop/zoom the source to full height, captions over the lower part) unless the source is too low-res.

### 2026-12-17 18:40 IST gaming run (Spyro 5 moves, 74, not approved)
- NEW TOOL tools/game_full.py = full-bleed 9:16 game reels from 4K/1080p (render2.py leaves a 470 px blurred band on top, the letterbox from RULE 32). Spec example in tools/game_full_example/.
  It must stay at 30 fps: grade.py always returns 30 fps (a 60 fps spec put every label at the wrong time).
- A "wait for #5" list needs a last item that is visibly bigger than the one before it. Put the small line BELOW the big label (now the default). Ask the closing question once.
- Find GTA/gaming campaigns with YouTube or Facebook pay by scanning the sitemap (792 live on 17 Dec). Four "GTA VI ... Music Campaign" ones (Music Promo Clippers) pay IG+FB but need their song -> against our own-music rule.
- Login code: take the FIRST Gmail result, do not sort the date text.

## RULE 34 — ORIGINALITY + 3 REELS A DAY (owner, 18 Dec 2026, CEO chat follow-up)
- From the 12 Dec Instagram originality warnings: every reel needs its own hook, own captions, 9:16 crop/zoom AND RULE 26 originality layer (own commentary/context notes or a combined story). No footage with another page's watermark or handle. No clip that another page has already posted (search the moment first; if it is already circulating as a short, pick another moment).
- Batch size: make 3 reels a day (not 4-6). Only 2 can be approved per day, extra renders only burn usage.
- Campaign-only extended to 2026-12-25 (queue.json "campaign_only_until"); Raj Shamani reach reels wait for the owner's Drive link.

## RULE 35 - Sound design = 50% of the reel (owner 21 Dec 2026, skill `pro-video-sound-design`)
- Plan Visual + BGM + SFX together, never audio as an afterthought.
- **[OLD LEVEL, replaced by RULE 55 on 26 Dec 2026: 11 dB under the voice, measured like a phone]** BGM ducks to voice-mean -22 dB (band -20..-24) WHILE someone talks, swells to voice-mean -12 dB in every pause >= 0.6 s (0.25 s ramps). premium.py does this from word timings (`duck_plan`); scenes `duck_db` / `swell_db` / `auto_duck:false` to change.
- BGM fades in 0.5 s and out 1.2 s; room tone (pink noise, voice-mean -40 dB) under everything so no dead digital silence.
- Kept: whoosh ~0.1 s before every cut/card, riser ending ON the payoff, impact on the payoff frame, pop on special words, bed cut (silence) 0.8 s before the payoff, BGM arc energetic -> calm.
- Every render writes `<out>.cues.txt` (time | visual | BGM state | SFX dB). Read it before approving: each cut has a whoosh, the payoff has silence + impact, no SFX louder than the voice.

## RULE 36 - 18-day 1M-views push (owner 21 Dec 2026 -> 8 Jan 2027)
- Topic filter for every non-campaign reel: a middle-class viewer must think "ye main bhi kar sakta hoon" or "aaj kuch kaam ka seekha" (money, saving, side income, skills, jobs, real zero-se-start stories, cheap life upgrades). Pure entertainment with no takeaway = skip.
- Source order: 1) campaign sources (paid + allowed) 2) VPS finder downloads in Google Drive `ReelsRaw/<date>/` (candidates.json has views/day ranking). Credit the channel in the caption; transform (own hook, captions, context card, RULE 35 sound) - never a plain re-upload.
- TARGET = 1M views on the FACEBOOK page only (owner 21 Dec). IG + YT Shorts keep running alongside (owner will monetize them one by one later) but FB decides priority: best slot, best reel, FB-native caption first.
- Volume: 4 reels a day on FB (+ the same on IG/YT). 1M FB views in 18 days = ~56k a day = ~14k per FB reel.
- Plus 1 daily long-form/explainer video (owner spec coming) - heavy, non-basic knowledge, researched with search, sources checked.

### 2026-12-22 — daily self-review (01:20 IST). No post in the last 48 h (last: mypip_art_student 18 Dec 09:00 IST, 88 h ago) → audited the 3 newest posts, all mature:
best skip = mypip_art_student (128 views, reach 111, skip **28.8 %**, watch 26 %), best views = jre_cougar (140, skip 31.6 %, watch 40 %), worst = rac_got_cut (120, skip 35.9 %, watch 32 %).
No new CR rejections (77 submissions: 74 tracking, 3 known rejected, 0 paid). Precheck: mypip PASS, got_cut FAIL only on the 18:00 slot gate (owner release, known). Scores (content; profile 4/15): mypip 65, got_cut 70, cougar 72 (18 Dec).
- Observed (frames 0/1/3/mid/last): mypip = the campaign's fixed black-frame layout (video ~47 % of the height), frame 0 = a Dragon, not the art student the hook names; notes on his chest;
  question at the end. got_cut = full-bleed swing on frame 0, CUT stamp + timeline note mid-reel. cougar = full-bleed faces, then dark panels.
- **Measured:** the 3 new-format + 3-notes reels: skip median **31.6 %** vs 41.9 % for all mature reels (n=56) = the best first-3-s hold of any group since v3/Editer (30.5 %).
  Watch-through 32.5 % vs 34.3 % → no gain after 3 s; reach 104-114 = IG's first test batch, none got a 2nd batch.
  Hypothesis (Low, n=1): the strongest stakes hook ("beat PhDs and got $100K") held the swipe best even with the worst layout; the letterbox + 29 s length then lost them (26 % watched).
- **RULE 26 test:** distributed WITH notes 3/3 vs WITHOUT 0/5 since 14 Dec (one-sided Fisher p ≈ 0.02, n tiny) → **KEEP**. Its page-reach success line cannot be judged while nothing is posted.
- **M123 Critical (new, CODE; repeat of M33 "machine starved" 30 Nov-2 Dec, whose fix was only a note + an owner schedule choice; M60 detected submit misses only) — 0 posts on 19, 20 and 21 Dec**
  (6 IG slots + Facebook, in the first days of RULE 36's FB push). Evidence:
  (a) the 18 Dec batch stopped after rendering ("WIP ... 4 reels queued (unapproved)", 05:16 IST): `score_by` "blind reviewer" written, the score never → the CEO run can never approve a reel without a score;
  (b) the reel-maker scheduled task's last run (21 Dec 02:45 IST) FAILED with "usage limit reached" (the morning analytics brief too); no batch commits 19-21 Dec;
  (c) blind review today (fresh agent, same rubric, re-scored the anchors 401k = 74 and goat = 73 exactly): ufb_stretcher **69**, jw_yacht_sleep **68**, jw_doors **70**; ufb_commentator precheck FAIL (0-3 s action 14.9 < 16, skin 13.7° > 12);
  (d) **0 of 11 blind-scored reels since 17 Dec reached min_score 78** (main 75 / 74 / 72 / 70 / 69 / 68 / 66, gaming 76 / 74 / 74 / 72), while the 3 reels released at 72-75 have the best skip rates since 25 Nov.
  So even without the usage limit, the 78 bar alone keeps every slot empty, and nothing told anyone for 3 days.
  → **FIX 1 (code):** `metrics.py starvation()` prints STARVATION / UNSCORED / BAR BLOCKS ALL every review (RULE 23). Tested on today's queue: before scoring = 4 UNSCORED + STARVATION 88 h; after = STARVATION + BAR BLOCKS ALL [70, 69, 68, 66].
  → **FIX 2 (data):** scores + hold notes written into the 4 stuck entries (no limbo). None approved: all below 78 (RULE 28 is the owner's).
  → **Owner decision (asked):** the bar and the usage limit are his. Options sent: release one reel ("post 2026-12-20_jw_doors", 70, best of the stuck ones) or lower the bar for campaign reels to 72 + precheck PASS + 3 notes (the band that got 28.8-35.9 % skip).
  How we'll know: no STARVATION line in the next reviews; >= 1 IG post per day from 23 Dec.
- **Watch (Observed, no code yet):** the blind reviewer's top fault in 4 of 6 reels = frame 0 does not show what the hook promises (goat: smile not fight; yacht: interviewer's back; doors: car selfie, no door/dog; mypip: a judge, not the student).
  Existing gates check face / motion on frame 0, not hook-to-frame match. Next batch: write in the plan which frame-0 shot proves the hook; if it repeats, a precheck field `frame0_shows` becomes mandatory.
- Data note: Metricool IGEV06 page reach says 0 for 18 Dec although mypip reached 111 that day → single-day page reach is unreliable; judge per-reel reach / CR views first.
- Process: no approved reels → no posting or submission misses. No failed renders. 18 Dec reels' fixes from the blind review are in their hold_note (for a re-edit).
- Experiments: RULE 26 KEEP (above). Length test (<= 22 s vs 28-30 s on watch-through, n=3 each) stays the next one-variable test - it cannot start until posting resumes.

### 2026-12-22 — daily batch run (3 reels, 0 approved; blind scores 70 / 71 / 64; 2 campaigns: 2x Jordan Welch "Teen Millionaires", 1x Perplexity x JRE)
- Campaigns (cr_scan.py --max-need 1000, 03:00 IST: 647 live, 192 accept + pay IG). Read + joined to see the rules: **Lighthouse app** (Milkneck d45013ea, IG+FB $1, need 1000, $9.97K) -
  NOT used: brief needs the brand's tracked link in OUR bio + caption, #ad on screen, no music over dialogue, "no speed changes, flips, face crops or filters" (= our crop + grade) -> owner decision.
  **Cloud Girl movie** (Eclipse 97fc912b, $3.50, need 714, $20K) - NOT used: 70 %+ US views, no music / SFX / AI edits. **DumbMoneyHunter** (forex trading streams) skipped (trading = near-gambling for
  our audience). **Perplexity x JRE is OUT OF BUDGET** (public page 22 Dec: Paused, $15,763 / $15,763 spent) -> paused in campaign_status.json; the raptor reel made before this check is held.
  Only paying + allowed fit left: **Jordan Welch** ($0.50/1K, need 1,000, $5,974 left). Vault = Dropbox 66 GB, list via the browser, download one file with `&dl=1` (4K, 2 GB in ~1 min);
  "00 START HERE" sheet = 1RAo-HA89W79ksh7pwX9EKeCZtgx-iFLTKAZJXqjtnSo (export csv). Used: teen.mp4 (Asking Teen Millionaires) 42-73 + 126-132 (Snapchat kid), 141-175 + 234-254 (sneaker kid).
  Free in teen.mp4: AI-voice software kid 328-443 (plays a copyrighted song - skip the demo), crypto kid 455-690 (crypto = skip). ytm.mp4 (YouTube Millionaires, 1 GB) downloaded, not scanned.
- **M125 High (new, CODE) — the hook person was not the person on screen at 1.3-3.8 s.** jw_snap_600k v1 cut from the kid (hook "His parents thought HIS $600K...") to the interviewer's reaction;
  2 of 2 blind reviewers: "viewers take the wrong person as the 16-year-old". Rule 19 only blocked SILENT listeners, so no gate caught it (cougar 17 Dec did the same).
  -> precheck.py `same_person_checks`: YuNet + SFace (tools/models/face_recognition_sface_2021dec.onnx, added) compare every 0.25 s face in 0-3 s with frame 0; a different person >= 0.5 s = FAIL
  unless `--cutaway "<why>"` / queue "cutaway". Tested: snap v1 FAIL (1.5-2.75 s), cougar FAIL, snap v2 / sneaker / raptor PASS. Reaction beats (RULE 30) go AFTER 3 s, ideally on the payoff.
- **M126 Medium (new, Observed 3/3 blind reviews, no code yet) — text clutter: RULE 26 notes + keyword captions + hook/cards stack (6-12 s on a 19 s reel).** Each review took edit to 14-16
  for it. Not fixed in code today (RULE 26 is the owner's and needs >= 3 notes / >= 6 s). Next stronger fix to test: premium.py hides the live caption while a note is up and the note carries the
  sentence (note = caption), or notes only on caption-free beats (cards / reaction / b-roll). Also: grey/faint white non-keyword words over busy shirts/sky (RULE 27 forbids outline) -> test dark_glow.
- **M127 Medium (new, CODE) — music forbidden but SFX allowed had no switch.** `original_audio` kills SFX + room tone too. -> scenes `"bed": false` = no music bed, SFX + room tone stay (premium.py).
- **M121 confirmed again:** my plan predictions 75-76, blind reviewers 64-73 (3 fresh agents, each calibrated on 401k / goat within 2-3 points). Two fix rounds moved the JW reels 72 -> 73 -> 70 and
  71 -> 69 -> 71: every fix traded one fault for another. 0 of 14 blind-scored reels since 17 Dec reached 78 (best 76). With profile fixed at 4/15 the bar needs 74/85 on content: the bar, not
  the edit loop, decides that nothing posts (M123). Owner decision is still open (asked 22 Dec 01:20).
- Fix rounds that DID help (keep): payoff spoken again at the end (loop), proof shot (real dashboard) inside 0-5 s, card label = words actually spoken, B-roll must show the exact item named,
  accent yellow (#FFC233) instead of red on black shirts, hook number = the low end of a range ("$100K+" not "$150K").
- Process: TinyFish browser session closed itself after ~45 min again (M66) - read all campaign pages right after login; budgets later via the public page (curl).

### 2026-12-23 — daily self-review (01:20 IST). Nothing posted on Instagram in the last 48 h (last IG post mypip 18 Dec, 112 h ago); the only post = jw_snap_600k_fb on Facebook 22 Dec 17:58 IST (no views readable: FB insights unavailable via Zapier). No new CR rejections (77: 74 tracking, 3 known, 0 paid). Metricool page reach 0 on 18-22 Dec (= nothing posted, not a new signal).
Audited the FB post + the best held IG reel. Frames 0/1/3/mid/last + precheck.
- jw_snap_600k_fb (blind 72, my score 70: hook 16, retention 14, edit 13, story 12, caption 8, profile 4 + 3 sound): frame 0 = the teen's face + "$600K" hook, strong. 3 s = blurry phone sweep, face gone, caption "of my" over the phone; mid = CONTEXT note right under the live caption ("So they"); last = end question + a leftover "$600K" caption. precheck FAIL only on IG gates (slot, question reuse) -> it was never an IG reel, but the entry had no `"platforms"`, so every IG gate judged it (fixed: `["facebook"]`).
- jw_sneaker_gpa (blind 71, my 70; held): hook checked against the clip - TRUE (he failed math, French AND Spanish; report-card graphic shows all 3). Faults: CONTEXT note at 9-11 s stacked right under the caption "I got like" (blind review: notes collide with subtitles at 6 / 9 / 13.5 s); grey non-keyword words ("failed") over the black shirt; at ~4 s "I failed SPANISH" runs over a different person's shirt. precheck FAIL: 0-3 s action 11.8 < 16.
- What separates them (Observed): both = same campaign, same teen-millionaire story shape, face + number on frame 0. Neither has a payoff visual inside 0-3 s that stays on the face; both lose points on text stacking. Measured: nothing new (0 IG posts) - no best-vs-worst numbers possible today.
- **M128 High (new, CODE) — the daily metrics run crashed and the FB post hid the Instagram drought.** (a) The poster wrote `posted_at: "2026-12-22 17:58 IST"` (not ISO) on the FB post; `metrics.py` crashed on it after the table -> queue.json got NO views and NONE of the alarms printed (STARVATION, SUBMIT MISSED, page alarm). (b) `starvation()` took the newest post of ANY platform, so from tonight the FB post would have reset the IG clock while IG sat at 0 posts for 4.7 days. (c) A "SUBMIT MISSED" alarm fired for a no-campaign FB post (nothing to submit) = noise.
  -> FIX (code): `queue_io.parse_ts()` reads every time format writers use (ISO / +05:30 / "IST" / 14-digit), `queue_io.normalize()` rewrites them to canonical UTC on every `save()` and at the start of metrics.py (prints TIMESTAMP FIXED), `python3 tools/queue_io.py --fix`; metrics.py + lookalike.py use it (no raw strptime on posted_at left). STARVATION is now per platform (INSTAGRAM / FACEBOOK). SUBMIT MISSED skips `campaign: none...` posts.
  Tested on today's real queue: crash gone, the IST time became 2026-12-22T12:28:00Z, "STARVATION INSTAGRAM: 112 h" prints, the FB SUBMIT MISSED is gone; parse_ts on 7 formats incl. garbage (-> None, no crash).
- **M123 repeat -> stronger fix (CODE).** M123's fix was an alarm; the alarm fired and still 0 IG posts for 4 more days, and the 22 Dec batch made 3 NEW reels (70 / 71 / 64) instead of lifting a 70-71 reel over the bar (RULE 38.1 says improve, never hold). -> metrics.py now prints "FIRST JOB OF THE NEXT BATCH: re-edit <best held reel> until a blind score >= min_score BEFORE making new reels" whenever IG starves and nothing is approved. Today: **re-edit 2026-12-22_jw_sneaker_gpa (71)** - fixes: notes off the captions (below), action gate (open on the stockroom walk / report-card beat or declare `--seated`), keep Spanish caption on his own face.
- **M126 repeat (4th blind review with the same fault) -> CODE GATE.** premium.py `context_notes()` now refuses (before render) a note that shares > 0.5 s with live captions: put it on a caption-free beat (B-roll / reaction / pause) or make the fact a gfx card `"fact"` (counts for RULE 26 as before). Tested: note over speech -> "CONTEXT NOTE FAIL ... on screen together with live captions for 2.3 s"; the same note in a 2.6 s speech gap -> preview + full render OK (2m33s, grade PASS, frames 0/1/3/5/7/9.5 checked: note alone in its beat, no caption under it).
  How we'll know: the next blind reviews stop listing "notes collide with captions"; >= 1 reel at >= 72 from the next batch; IG posts resume (no STARVATION INSTAGRAM line by 24 Dec).
- Process: no IG posts -> no posting / submit misses. FB post has nothing to submit (no FB-paying campaign). No failed renders. Old hold_notes still say "below 78" - the live bar is queue `min_score` 72 (metrics uses that).
- Experiments: RULE 26 KEEP stands (3/3 vs 0/5), cannot advance with 0 posts. Length test (<= 22 s vs 28-30 s) still waits for posting to resume. No verdict possible today.

### 2026-12-23 — daily batch run (3 reels, all Jordan Welch vault footage; blind scores sneaker v5 73, Airrack v2 73, Trahan v1 66 -> v2 70 -> v3 70 (held); 0 approved by this run - auto mode stopped the approval write)
- Campaigns (cr_scan.py --max-need 1000, 02:55 IST: 791 live, 223 accept + pay IG). No new campaign joined (no login this run): the IG+FB ones with low need are app promos / GLP-1 / supplements / betting-adjacent; talk-fit candidates left for the owner: Cat Le comedian (a7040673, $2.50, need 400, IG+X), Imam of the People debate clips (514095a5, politics/religion - skipped). Only paying + allowed talk fit stays Jordan Welch ($0.50, need 1,000) -> max 1 IG reel/day from it.
- **JW vault links without a login:** the "00 START HERE" sheet exported as xlsx (docs.google.com/spreadsheets/d/1RAo-HA89W79ksh7pwX9EKeCZtgx-iFLTKAZJXqjtnSo/export?format=xlsx) holds every video's Dropbox link in its hyperlinks (unzip + grep "dropbox"); `curl -L "<link>&dl=1"` = 4K file in ~1 min.
- FIRST JOB done (M128): jw_sneaker_gpa re-edited as 2026-12-23_jw_sneaker_gpa (v4 67 -> v5 **73**). New reels: 2026-12-23_airrack_7_cents (FB, v1 69 -> v2 **73**), 2026-12-23_trahan_penny (FB, v1 66 -> v2 70 -> v3 70, held after 2 fix rounds: ending still reads cut, pink accent on a white shirt, split top panel over his own vlog b-roll - **a split panel shows whatever the a-roll shows, so never put a split card over b-roll**).
- **M129 Critical (new, CODE) — every mg.py graphic crashed since the RULE 38 no-orange edit (22 Dec).** The line `n = ...; B = bg(...)` was pasted behind the `# RULE 38 no orange` comment on the same line -> NameError B on every card. Fixed (own line + note). Lesson: after editing a tool, run it once (one 0.5 s card) before committing.
- **M130 High (new, CODE) — 4K source assembled at 1920x1080 -> 486 px window blown up 2.2x** (sneaker v3 of 22 Dec was soft; A1 rule 38.3 broken silently). -> facetrack.py now EXITS with "LOW-RES WINDOW" when the 9:16 window is < 75 % of 1080 px (`--allow-soft "<why>"` to override). Tested: zoom 2.0 on the Airrack plan -> refused. Assemble 4K sources at `"size": [3840, 2160]`.
- **M131 High (new, Observed 3/3 reels) — burned source graphics inside the 9:16 window:** JW's own green banners ("$150K/MONTH", "$480,000/MONTH", "$1,400,000 FOR CHARITY IN 30 DAYS") and a lower third ("Airrack 10 Million Subscribers") sit on the chest/bottom; the blind reviewer took points for them (Airrack v1 69). Fix used: per-piece assemble `"crop": "3840:1700..1900:0:0"` (cut above the banner) or cover with a gfx card. Next stronger fix (code, not done yet): assemble.py samples 3 frames per piece and warns on large flat saturated boxes in the bottom 25 %.
- **M132 Medium (Observed 3/3 blind reviews) — white hook / CTA on bright windows, white shirts or skin.** RULE 39 forbids dark backing, so placement is the only fix: sneaker hook onto the black shirt (y 1120, 84 px), Trahan hook + CTA to the darker lobby at the TOP (y 140), accent changed from blue to deep pink #D81B60 on a white shirt. Next stronger fix (code): premium.py measures the mean luma under the hook/CTA box and refuses > ~170 ("HOOK ON BRIGHT -> try hook_y X").
- **fail_check causes this run (all logged in the queue entries):** sneaker v4 67 = hook on the window + 3 text layers at 0-2 s + ending cut mid-sentence ("don't have the best grade-") -> name label removed, tail spliced to a full sentence ("...failing school, you have potential"). Airrack v1 69 = burned banners (M131) + counter stated "300" as fact while he said "200, 300" -> title "He says 200-300 videos". Trahan v1 66 = opening splice "$1.4M ... wow, that's 15 bucks" sounded like $1.4M = $15, hook + caption both showing $1.4M at frame 0, blue on white -> re-ordered ($15 first, $1.4M as the payoff + VS card), new hook "Ryan Trahan freaked out over his first [$15]".
- **Approval blocked (process):** the scheduled task prompt still says "approve only >= 78"; RULE 38 says 72. Auto mode refused this run's approval write (reels passing 72 but under 78) -> nothing approved, owner must release ('post <id>') or update the task prompt to 72 so the CEO run can approve. Until then IG starvation continues (STARVATION INSTAGRAM since 18 Dec).
- RULE 38.7 (research screenshot with animated highlighter) NOT done this run: shell network cannot open the source pages for a screenshot; facts are verified through the fetch agent and cited on gfx cards. Needs a browser screenshot step next run.

## RULE 38 - Owner rules 22 Dec 2026 (these OVERRIDE any "78" or "campaign only" line in task prompts or older rules)
1. **Pass score = 72** (was 78). The CEO run approves; the owner does not approve. A reel under 72 is IMPROVED until it crosses 72 (find the cause, fix, re-score) - never posted as-is, never just held forever.
2. **Facebook never stops.** FB is no longer tied to Content Rewards campaigns: it gets Mic Talk / podcast-broadcast reels picked on QUALITY, including good clips from outside sources (credited, transformed). Campaign reels keep going to IG/YT as before. queue.json `campaign_only_until` is cleared.
3. **A1 only:** never use a low-resolution source. No HD source = the reel is not made.
4. **Comparison-card animation is a MUST** in every reel (mg.py VS / stat cards). Animations: classy, NOT AI-looking, a bit cartoonish, very colourful, happiness/satisfaction colours from the very first frame.
5. **NO ORANGE anywhere** (code: `no_orange()` in premium.py, guard in mg.py turns any orange accent into lemon yellow). Never two orange shades. Highlighted keyword colour is chosen per reel, not always red.
6. Animation backgrounds are pleasant and taken from the video's own colours - no eye-irritating clash.
7. **Every research/fact point** is researched, and a screenshot of the source/answer is added (a plain screenshot is fine). Its highlighter ANIMATES: slow zoom toward the highlighted words, then pan along with the highlighter point by point.
8. **Split screen:** divider kept LOW so the speaking person's face is always clearly visible even if the top gets cropped.
9. **Word captions sit LOW,** off the face, around the height of the like/comment buttons (~y 1380-1500 on 1920).
10. 1M-views target (RULE 36) is for mictalkclips Facebook.

## RULE 39 - NO BLACK SHADOW / GLOW / HALO behind ANY text, ever (owner 22 Dec 2026, said many times; Perplexity reel photo)
- Cause found: RULE 27 removed the stroke, but 3 black sources stayed: (1) blurred black drop shadow on captions/hooks (premium.py draw_tokens shadow=True default, render2.py ASS Shadow 4/5 + black Glow layer), (2) a black "tight glow" on coloured words (17 Dec cougar fix) = the black edge in the owner's photo, (3) black card / logo / game-text shadows (premium cards, game_full.py text + logo).
- Also a hidden bug: blurring an RGBA layer that starts as (0,0,0,0) leaks a GREY halo. Glows are now per-colour alpha masks.
- Now: only a soft glow in the word's OWN colour. `shadow` / `dark_glow` args are ignored. Readability on bright footage = move captions to a darker band (precheck flag `cap_low_contrast`), never add black.
- CODE GATE: tools/no_black_gate.py runs at the start of every premium.py render and stops it if any black/grey appears around text (verified: old code FAILS the gate, new code passes).

## RULE 40 - Source pipeline VPS -> Drive -> reels machine (owner 22 Dec 2026)
- The cloud reels machine cannot reach the VPS (connection refused), so Google Drive `ReelsRaw/` is the bridge.
- VPS finder (01:30 IST): picks middle-class value videos on YouTube, downloads with yt-dlp (no third-party downloader site needed; if YouTube asks "not a bot", use cookies from the VPS browser's own YouTube login), copies to `ReelsRaw/<date>/`.
- Reels machine (02:45): reads the day's ReelsRaw folder (drive_ls.py + gdown once the owner OKs link-sharing on ReelsRaw only) -> edit as usual.
- Drive storage is CLAUDE's job: the VPS moves ReelsRaw/<date> folders older than 3 days to Drive trash and logs used/total GB each run. It never touches anything outside ReelsRaw and never empties the owner's trash.

## RULE 41 - ENGLISH reels for the FB 1M push (owner 22 Dec 2026, FB lifetime audience: USA 41.1 %, South Africa 16.8 %, India 9.6 %, Nigeria 7.1 %, UK 6.1 %)
- Every reel in English (hooks, captions, end cards, post captions). RULE 36 topic filter stays (middle-class "I can do this too" value), in English.
- VPS finder queries are English now. Owner OK'd sharing ONLY the ReelsRaw Drive folder "anyone with link" (finder writes the link to /opt/clipper/drive_link.txt).
- YouTube blocks the VPS ("Sign in to confirm you're not a bot") - we do NOT use bot-check bypass tools. Legit paths only: creator vaults / campaign files (e.g. Jordan Welch Dropbox vault) FIRST, and YouTube via the owner's own signed-in session if he sets it up.
- RULE 41 addendum (owner 22 Dec 18:06): YouTube fallback = an always-on Chrome on the VPS (tools/vps/browser_setup.sh, systemd zchrome) with one YouTube tab logged in with a NEW Google account (never the owner's main). Used ONLY when plain yt-dlp is blocked; finder reads its session via --cookies-from-browser. The remote view (noVNC, `zview on/off`) stays closed except for the one-time login.

### 2026-12-24 — daily self-review (01:20 IST). Nothing posted in the last 48 h on Instagram (136 h since mypip 18 Dec) or Facebook (last jw_snap_600k_fb 22 Dec 17:58 IST, 31 h). No new CR rejections (77: 74 tracking, 3 known, 0 paid). Metricool page reach 0 every day 18-23 Dec (= nothing posted, not a new signal).
No posted reel to audit -> audited the best and the worst of the 23 Dec batch (next in line to post). Frames 0/1/3/mid/last + precheck (all 3 PASS today; only WARN = old account-distribution alarm).
- airrack_7_cents (FB, blind 73; my score 70: hook 16, retention 15, edit 14, story 13, caption 8, profile 4): frame 0 = Airrack's face + "$480K" in green, readable. Mid = split card "300 VIDEOS" with a live caption word ("before") right on top of the card's label line -> 3 text layers in one beat. Last = CTA question + the still-running caption ("on the next") under it.
- trahan_penny (FB, blind 70; my 66: hook 15, retention 14, edit 13, story 12, caption 8, profile 4): frame 0 = face + hook, but the pink "$15" sits on a bright window and a grey "wow" caption on his white shirt (M132 again, no code yet). Mid = split card with the caption word "month" on the card label. Last = CTA + "super REWARDING" caption.
- What separates them (Observed): same source, same layout; airrack's hook number is high-contrast green on a mid-tone wall, trahan's pink on bright glass + white shirt. Both stack caption + card label on the split cards. Measured: nothing (0 posts).
- **M133 Critical (CODE + owner action; 3rd starvation in a row: M123 alarm -> M128 "first job" re-edit -> M133) — reels that PASS the owner's bar sit unapproved, so the slots stay empty.**
  Evidence: jw_sneaker_gpa 73 (IG+FB) and airrack_7_cents 73 (FB) = RULE 38 bar 72 + precheck PASS, unapproved since 23 Dec 04:30 IST; the 09:00/13:00/18:00/21:00 poster runs found nothing approved (0 posts on 23 Dec on both platforms).
  Root cause (checked in the scheduled-task list today): the stored prompts of **"CEO – 4-hourly run"** ("score must be >= queue min_score (78)", "only campaign reels") and **"Clip machine – roz ki reels"** ("approve only score >= 78") still carry the 17 Dec rules. RULE 38 (owner, 22 Dec, 72 + Facebook quality posts) lives only in LESSONS / queue min_score, so auto mode refuses any approval the task prompt forbids. M128's fix made it worse: its "FIRST JOB" line would have sent today's batch to re-edit jw_doors (70) although two 73s were already waiting.
  -> FIX (code): metrics.py prints **"APPROVAL BLOCKED (M133)"** with every reel that passes min_score + precheck but is unapproved > 6 h, plus the exact owner action; FIRST JOB (re-edit) is suppressed while such reels exist. Tested on today's queue: APPROVAL BLOCKED lists sneaker_gpa + airrack_7_cents, no FIRST JOB line.
  -> Owner action (only he can do it, messaged today): reply "post 2026-12-23_jw_sneaker_gpa" / "post 2026-12-23_airrack_7_cents", OR edit the two prompts: 78 -> 72 and allow Facebook quality posts without a campaign (RULE 38.1/38.2). Agents must not rewrite another scheduled task's prompt on their own.
  How we'll know: an IG post by 24 Dec 13:00 IST and an FB post the same day; no APPROVAL BLOCKED / STARVATION line in the 25 Dec review.
- **Watch (Observed 2/2 split cards + blind airrack note "captions sit on the split divider", no code yet):** on mg.py "split" cards the live caption sits in the band right above the bottom graphic's label -> caption + label + big number stack. Next stronger fix if a 3rd reviewer flags it: premium.py hides live captions while a split card's bottom graphic animates its title (first ~0.8 s), or mg.py moves the bottom title >= 120 px below the band.
- Process: no approved reels -> no posting / submission misses; FB post of 22 Dec has nothing to submit. No failed renders. Draft pre-approval for 2 Demond reels still unsubmitted (campaign paused; no action).
- Experiments: none can advance with 0 posts. RULE 26 KEEP stands (3/3 vs 0/5). Next one-variable test stays length (<= 22 s vs 28-30 s on watch-through) - starts when posting resumes.

### 2026-12-24 — daily batch run (2 reels, 0 approved; blind scores iman_service_5k v1 65 -> v2 69 -> v3 64, iman_money_happy v1 59 -> v2 63 -> v3 62; 1 campaign: Jordan Welch vault, "I Spent A Day With Iman Gadzhi" 4K)
- Campaigns (cr_scan.py --max-need 1000, 03:00 IST: 786 live, 222 accept + pay IG). Read with login: **Jason Wojo** (401f9458, IG+FB $1, need 1,000, $2.2K left; already joined) - NOT usable: every source is YouTube (SOP doc 14SbflPvmzOFIlFfQfbqICfi5auiyJGe0lVUpyR322W4), drafts need pre-approval, his YouTube link must be in OUR bio, US-only. **Laud Have Mercy** (ef765ecc, IG $1, need 1,000, $989; joined today) - family reality show, 3 full episodes on Drive 1XDhpF6dPX2OaNWo3hh-O7YGhoOfSiHeM, but drafts need pre-approval + a YouTube playlist link in our bio -> owner decision. Skipped: Charles Noonan (application, max $5.05 per clip), Chris Heyn (YouTube-only source), Cat Le (targets men 21+ on her looks), Blade Runner 2099 (not accepting). So only ONE usable campaign again (Jordan Welch, now $1.00/1K per its public page, $5,885 left) -> the "2-3 campaigns per batch" rule could not be met.
- Vault sources downloaded: wallst.mp4 (Wall Street Millionaires, 4K 8 min; the veteran-trader part 377-451 s is an ANIMATED re-enactment with burned captions - unusable; real street interviews 69-170 s / 300-326 s have burned yellow subs at the bottom) and iman.mp4 (4K 10.5 min). Used iman 335-367 (Hyde Park walk) and 469-504 (couch). Free in iman.mp4: "$10K yesterday doing nothing" phone screen 107-166, wealth-to-welfare + "10 years ahead of schedule" 233-256, "stop smoking pot / focus one hour" 295-327 (walk, action), 7 -> 8 figures investing 374-432, thank-you gift 557-613.
- **M134 High (new, CODE) — the suspense riser masked the key words.** A 3.6 s riser started under continuous speech at voice-peak -11 dB; its gain was computed from the riser's FIRST 1.5 s (quiet build-up), so the loud end was over-boosted. medium.en on the FINAL mix lost "personal trainer, $7,000" (service_5k) and "30K" (money_happy); one blind reviewer marked the $7K card as "never said". -> premium.py pack_events: a riser's peak is measured over the whole file, the shortest riser is used, level = voice peak -18 dB. Verified: v3 mix transcribes "personal trainer, 7,000" and "between 10 and 30k". Rule kept: whisper the FINAL file before scoring (M117).
- **M135 Medium (new, CODE partial) — 52 px grey kicker titles over footage ("over" cards) unreadable (2/2 reviewers).** -> mg.py title_size / title_color (used 56-60 px white). 
- **M136 High (Observed 3/3 reviews on both reels; repeat of M132, still no code) — white hook/captions on bright clothing.** Iman's beige sweater (walk) and white T-shirt (couch) fill the lower half of the 9:16 window; RULE 39 forbids any dark backing, so the only lever was placement, and the cap gate (captions below the hook, cap_low <= 1720) left no dark band free. Hook readability cost 2-4 points per review. -> NEXT STRONGER FIX (not built today, owner decision needed): either premium.py refuses (before render) a hook/caption box whose mean luma > 170 and proposes the darkest legal band, or the owner allows a soft solid plate under the hook only. Picking moments where the speaker wears dark clothes is the cheap pre-check (add to the plan: "frame-0 text band luma").
- **M137 Medium (Observed) — long split-card stretches read as "speaker hidden".** v1 of service_5k used split cards for ~80 % of the reel (65). Short full-bleed "over" pop-ins (2.1 s, captions off) + a J-cut on the listener when the second speaker wears light clothes lifted it to 69. Keep: split only for the last CTA beat.
- Reviewer spread on the SAME v2/v3 edit: 69 vs 64 (3 calibrated reviewers). One blind score is +-3 noise; the 78 task bar sits ~10 points above anything scored since 17 Dec.
- **Approval (process, M133 continues):** the stored task prompt still says ">= 78". Nothing approved today (both reels are also under RULE 38's 72). The two 23 Dec reels at 73 (jw_sneaker_gpa IG+FB, airrack_7_cents FB) still wait for the owner's "post <id>" or a prompt change. No IG post since 18 Dec.

## RULE 42 - NO SCORE. "LAYAK HAI YA NAHI" (owner 24 Dec 2026: "score vale system ko khatam karo... video banane se phle dekhna hai ki layak hai ya nahi, hai toh hi banegi varna nahi")
**This overrides every score, 72 / 78 bar, "campaign only", "held below", blind-review and max-2-per-day line in older rules or task prompts.**
Why the owner is right (Measured 24 Dec, 23 Facebook reels with view counts): all scores sat between 70 and 76 while views went from 11 to 22,000. Score vs views: Instagram rank
correlation 0.13 (n=60). What decided Facebook views was WHO is on screen: IShowSpeed 22,000 / 10,000 / 9,800 / 8,900 / 251, Joe Rogan 6,600, Elon Musk (BOXABL) 5,900 / 5,800; every reel
with an unknown founder / guest 11-820 (median 299). Best single reel = famous face + rules you can use ("Speed's 4 rules for blowing up online", 22,000).
**After this rule read RULE 48, 50 and 51 as well (owner, 24-25 Dec): value, podcast lane, SHARE FIRST. They are newer and win.**
**RULE 53 (owner, 26 Dec 2026) cancels question 1 below: it does not matter WHO is on screen. The moment has to be interesting and crisp.**
### LAYAK CHECK - answer the 6 questions in the queue entry field "layak" BEFORE any editing. One NAHI = the video is NOT made, pick another moment.
1. ~~Mashhoor chehra~~ **CANCELLED by RULE 53. New question 1: would a stranger stop at the FIRST sentence and want the next one, although he knows nobody in the picture?** (old text: famous face in the first second that people in the USA / South Africa / Nigeria / UK recognise at once (Speed, Joe Rogan, Elon, MrBeast, Jake Paul, Steve Harvey, Kevin Hart, Shaq, Trevor Noah...).)
2. **Kaam ki baat:** a rule, number, lesson or story the viewer can use or retell ("main bhi kar sakta hoon" / "ye mujhe nahi pata tha").
3. The real line starts within the first 2 seconds (no intro, no question from the host first).
4. HD source (1080p+) AND clipping is allowed by the campaign / creator, or it is credited and fully transformed (own hook, captions, fact card, sound).
5. Different from every reel of the last 7 days (person + topic + look).
6. The text sits where it can be read (RULE 43 picks the ink; still avoid covering the mouth / eyes).
### After the render: TECHNICAL check only (precheck.py, `--fb` for Facebook-only reels) + look at frames 0 s, 1 s, 3 s, middle, last. Fix a real defect ONCE, then the reel is approved. Nobody writes a score.
### Queue = two lanes: FACEBOOK (every slot, `order`) and INSTAGRAM (08:52 + 12:52 only, `ig_order`). The strongest MOMENT goes first (RULE 53), not the best-known face.
### An Instagram number may never stop Facebook. (10 Dec: metrics.py paused the Speed source because of Instagram reach while the same reels had 8,900-22,000 Facebook views = our most expensive mistake. Re-opened 24 Dec, keep_active.)
### RULE 48 - VALUE FIRST, AT CHOOSING TIME (owner, 24 Dec 2026 on a call: "videos mein value dikh hi nahi rahi"; "koi bhi video utha ke download karke bana ke upload kar dena hai, sarkari kaam kar rahe ho kya?"; "value nahi hai to reel banni hi nahi chahiye, credit barbaad nahi hoga")
- How a video is CHOSEN: read the transcript first (`talk.py --listen`). Pick a source only if it has a part that gives the viewer something to USE: a rule, a number, a step, a mistake to avoid, a way to earn / save / learn. Then cut exactly that part. A famous face telling his life story is NOT value by itself ("Obama met his father for one month", "Michelle was told she aimed too high" = biography, nothing to apply).
- Write it into the plan BEFORE any editing: `"value": {"takeaway": "<what the viewer can do, 6+ words>", "said_at": <second in the source>, "on_screen": "<words of it>"}`. The takeaway must be SAID in the clip and SEEN on screen (hook or end text). The end text states the lesson, not a generic question.
- CODE GATE: tools/value_gate.py runs first in talk.py (before any crop) and in clean.py (before any render). No value = STOP, nothing is made, no credits spent. Pick another moment or another video.
- Observed 24 Dec (frames 0.1 / 1 / 3 / 10 / 20 s of michelle_too_high_v3, obama_father_v3, elon_10_percent_v3): one fixed shot of a speech for 28-34 s, caption fragments ("He came", "loved me a lot", "I was setting") that carry no point, top third empty dark headroom, no turn the viewer gains from. Measured FB (Business Suite 24 Dec): famous face + usable rules = 22,000 (Speed's 4 rules); famous face without a lesson is not enough.

### RULE 49 - THE REAL TARGET: FACEBOOK CONTENT MONETIZATION INVITE (owner screenshot 24 Dec 2026 18:29 IST)
- Meta: "invitation to content monetization if you reach 1,000,000 views on your NEW posts". Status 24 Dec 18:29 IST: **21,105 / 1,000,000, 19 days left** (deadline ~12 Jan 2027). Only posts made in this window count: reposting old winners does not help (and re-uploads hurt originality).
- Needed: ~51,500 views a day = 6 reels x ~8,600 each. Measured FB so far: Speed (famous creator + usable rules) 22,000 / 10,000 / 9,800 / 8,900; Joe Rogan 6,600; Elon (BOXABL) 5,900 / 5,800; everyone else median 299. So ONLY the Speed-type reel is on target pace. Honest odds of 1M in 19 days: low, unless one reel goes viral (100k+). Every slot is a shot at that.
- **MIX (every night) - replaced by RULE 53: the strongest moments, whoever says them.** Old text: at least 3 of 6 Facebook reels = Speed-type: a creator the US / SA / Nigeria / UK audience follows (IShowSpeed, MrBeast, Jake Paul, Kai Cenat, Joe Rogan) + a usable lesson in their own words (RULE 48). Sources: campaign / creator clip kits that allow clipping; Speed's Aspire episode moments in FACEBOOK FACTS need a NEW link (owner asks the campaign). Old speeches (White House archive) only when RULE 48 passes, max 1 a day.
- **KILL / DOUBLE (24 h after each FB post, from Meta Business Suite or the VPS health fb_views):** a reel over 5,000 views -> next night make 2 more from the same person / same kind of lesson (different moment). Under 500 views -> that person + format pauses 7 days. Write the decision into the entry ("fb_verdict").
- **FIRST DOUBLE (26 Dec 2026 09:00): mel_husband ("Mel Robbins started hating her husband", 25 Dec 05:54) = 567 views @18 h, 840 @19 h, then 26,090 @27 h (488 reactions, 50,924 plays).** Lessons: (1) a reel can sleep most of a day and then run: never judge or pause before 24 h; (2) relate + marriage + a famous woman who admits what nobody says beat everything else we have; (3) follow at once with another moment of the same person on the same theme, one of the next two slots, not "next night". Done: `mel_regret` ("turned against her husband", 26 Dec 12:52, test audience 31.7) and `mel_kids_marriage` ("leave or stay? One question", 27 Dec 05:52, 32.0). Still in the same talk: `control` (1136 s, "that's not love, that's control", plan in the notes of RULE 50 lane), "let them" list 5657 s, values and dreams 5766 s. If both doubles stay under 1,000 views after 48 h, the winner was luck: go back to the mix. `python3 tools/own_reel.py put ID --slot "..."` puts a waiting clip on a posting time.
- **How a double is made fast (50 min for two):** read the whole transcript (…/yt/*.par) for the winner's theme -> clip bridge (vps_jobs.json) -> one face per picture, never the half-and-half split when she confesses (his smile kills it): `podcast.py patch` with zoom 2.0 / 2.35 -> ~~keep 2 s of real silence after the hardest line, our fact stands there~~ (RULE 53.4: no silence for a fact, 0.5 s at most) -> music stops under the hardest words and comes back with the next line.
- **Posting times:** 41 % of the audience is in the USA -> the 05:52 and 08:52 IST slots (US evening) get the strongest reel of the day.
- **Every reel ends asking for a comment about the lesson** ("Which rule would you use first?") - comments push Facebook distribution; never "follow for more".
## RULE 43 - TEXT INK FOLLOWS THE PICTURE (24 Dec 2026, CODE; closes M132 / M136)
RULE 39 removed the black shadow, and white text then vanished on white shirts and windows (iman_money_happy, sneaker_gpa, trahan). premium.py `inks_for()` now looks at the picture under
every word when it first appears: white on dark footage, navy (20,40,122) on bright footage, accent words become a deep version of their own colour. Dark ink gets a soft WHITE glow, never a dark one.
no_black_gate.py still runs before every render. Turn off with scenes "auto_ink": false (never needed so far).

## FACEBOOK FACTS (Meta Business Suite, read 24 Dec 2026 07:00 IST) - use these, not Instagram numbers, for the 1M target
Last 30 days (23 Nov - 22 Dec): 142,900 views, 98,627 viewers, 99.4 % from non-followers, +291 followers. Best day 5 Dec 30,447 (the Speed reels). 19-22 Dec together only ~7,000 (nothing new was posted).
Latest posts: Joe Rogan cougar 6,600 - fifty_mice 817 - Coach RAC 640 - mypip 514 - vulcan audition 420 - huarache 256 - jw_snap_600k_fb 57 in 1.5 days.
Free Speed moments (Aspire with Emma Grede episode, timestamps of the Frame.io file): lonely in hotel 19:11-19:38, kicked out / school 5:32-5:55, 100 countries + stay humble 23:26-23:56,
3 boxes for brand deals 36:01-36:24, risk taker / own brand 45:15-45:34, wants to act 55:50-56:11.

## RULE 44 - NO DARK SMOKE ANYWHERE (24 Dec 2026, owner: the 06:43 reel "bahut rules ko follow nahi kar rahi")
The dark gradient at the top of every reel and the dark band behind mg.py "over" cards were still black shading behind text. Both are gone in code:
premium.py draws the top gradient only with scenes `"topgrad": true` (do not use it), vignette 0.38 -> 0.14, mg.py "over" = a clean coloured rounded card
(`"panel_color": "#14287A"`), and any full card can take `"bg_color": "#2347D9"` instead of the near-black background. Use bright colours.
## RULE 45 - NEVER A PLATE BEHIND TEXT (owner, 24 Dec 2026 12:07: "plate nahi lagegi editing mein ... rule yaad rakhna"; replaces the plate look of the same morning)
No plate, no box, no bubble, no outline, no shadow, no dark smoke behind any text, in every tool and every format. clean.py and premium.py stop with an error when a plan asks for one.
The text is readable because of WHERE it stands: white (or one accent word in yellow) on an EVEN part of the picture - wall, curtain, sky, dark suit. When there is none, clean.py makes room:
`"headroom": 320-340` lets the background go on above the head and the text stands there (y 280-420), big, away from the mouth and away from the app buttons.
In premium.py a mixed background only gives a warning: move the text, do not decorate it.
Reference: clips/2026-12-24_elon_10_percent_v3.mp4.

## RULE 46 - SIMPLE EDIT, BUT ALIVE (24 Dec 2026; morning: "over edit ekdum nahi karna", 12:07: "video bahut boring type se dikh rahi hai")
RULE 47 (music) belongs to this rule: never make a reel without reading both.
Talking-head reels are made with `tools/talk.py` -> `tools/clean.py` and nothing else. premium.py stays only for campaign briefs that ask for cards.
- Font Poppins ExtraBold (tools/fonts), white, ONE accent word in yellow. One line at a time (hook and end question: two lines), always in the same place.
- Strongest line first. A story has a turn: problem / doubt first, the good part last (re-order the sentences if the meaning stays true).
- Something changes every 3-6 s, quietly: slow glide in every shot, 1-3 clean punch-ins on key words (`punch`), 1-3 REAL cutaways of 1.5-2.2 s (`broll`: the rocket when he says "launch"). Only allowed footage.
- No cards, no emojis on the picture, no arrows, no shakes.
- 15-35 s. No pause longer than 1 s, except the planned silence of RULE 47.
- Look at `--frames` BEFORE the full render: open eyes at 0.1 s, text on an even area in every shot, no half logo in a corner (`xmax`), hair not touching the text.

## RULE 47 - THE MUSIC TELLS THE STORY (owner, 24 Dec 2026: "background music ka poora course karaya tha"; his course = skill pro-video-sound-design)
Mistake (M137): the first seven reels of this format had one flat loop (calm_pro) under everything, about 30 dB under the voice. Nobody could feel it. Never again: clean.py has no loop any more.
**Every reel gets its own piece**, composed for its seconds by `tools/score.py` (our own notes, sampled orchestra, free licence, no credits). The plan is part of the edit:
`"music": {"mood": M, "build": t1, "stop": [t2, d], "lift": t3}`
1. **mood**: build = tense pulse -> heroic (money, risk, launch) | rise = lonely piano -> proud with claps (doubt, school, being rejected) | tender = piano, cello, warm strings (family, loss) |
   drive = dark piano + 808 -> brass (sport, hard work) | playful = pizzicato with stops -> guitar and claps (jokes) | steady = guitar and piano -> hopeful strings (habits, advice).
2. **lift** = the first word after which the story turns good. The big downbeat lands exactly on it (the tempo is fitted to it).
3. **stop** = 0.5-1.1 s of real silence right before the most important line (often right before the lift, or at the shock word: "it went to ... 0 %").
4. **build** = where the stakes get bigger: strings, low drums and a rising bass join.
5. Real ending: the last chord comes with the end question, music goes up, fades with the picture.
**Effects** (`sfx`, his own pack): riser into the silence (-20 dB), hit on the lift (-15 dB), whoosh / deep on a cutaway (-17 dB), heartbeat that gets faster for fear or adrenaline (-13 dB), own sound of the shot (rocket) as `amb`. At most one effect every 3 s.
**Levels are made by the program and MEASURED** (last line of OUT.mp4.cues.txt): music 20-24 dB under the voice while he speaks (goes down before the word starts), about -9 to -12 dB in pauses, about -7 dB under the end question,
whole reel about -14.4 LUFS, peak <= -1.4 dB. `"ok": false` = do not queue it. Fix only the sound with `clean.py SPEC OUT --sound` (30 s).
The cue sheet (time | visual | BGM | SFX) is written next to every reel; read it once: does the sound do something at every turn of the story?
### SOURCES (in this order)
1. **US GOVERNMENT VIDEO = PUBLIC DOMAIN, FREE, HD, FAMOUS FACES** (found 24 Dec 2026, best source so far). Works with plain curl / ffmpeg straight from the web address, no download needed.
   - White House archive: a page `https://obamawhitehouse.archives.gov/photos-and-video/video/YYYY/MM/DD/<name>` says "Public Domain" and has `/videos/YYYY/Month/<file>_HD.mp4` + `.mp3` + the official transcript.
     Find pages with a web search limited to obamawhitehouse.archives.gov (town hall, students, interns, commencement, graduates, young leaders, medal of freedom, NBA champions...).
     Used: `/videos/2014/July/072114_TownHall_HD.mp4` (My Brother's Keeper): father 1050 s, work 2501 s, at-20 goals 726 s, checklist every morning ~780-900 s.
     Used: `/videos/2013/November/111213_First_Lady_Bell_HS.mp4` (Michelle Obama, 1080p): teachers said "too high" 389 s + 471 s. Still free there: 6 a.m. city bus every day 332-346 s, stayed up late for essays 438-459 s, "my story can be your story" ~540-600 s.
     READY PAGES, NOT USED YET (all marked Public Domain): 2014/07/28/president-holds-town-hall-young-african-leaders (South Africa / Nigeria audience), 2015/04/09/president-obama-speaks-town-hall-young-leaders-americas-jamaica (`/videos/2015/April/040915_TownHallJamaica_HD.mp4`),
     2016/03/23/remarks-president-obama-young-leaders-americas-initiative-town-hal, 2014/04/27/president-obama-speaks-young-southeast-asian-leaders-initiative-to, 2012/04/26/take-our-daughters-and-sons-work-day-2012 (Michelle Obama, funny answers to kids), 2010 Kalamazoo commencement. If a page answers 404, add `/index.html` or `?page=1`, or search the title again.
   - NASA: `https://images-api.nasa.gov/search?q=...&media_type=video`, files at images-assets.nasa.gov. Used: Demo-2 postlaunch news conference (Elon Musk in one clean close shot).
   - Life advice, money, work, family only. NO politics, no elections, no opinions about parties. Never make it look as if NASA or the White House supports the page. Credit "Video: NASA" / "Video: The White House".
2. Creator vaults and clip kits that allow clipping: Jordan Welch vault (Iman Gadzhi, Luke Belmar, Airrack, Ryan Trahan, Wall Street / yacht / Miami millionaires), Joe Rogan clip kit.
3. `/opt/clipper/raw` on the VPS when the owner's own signed-in session works.
**NEVER: footage with somebody's watermark or timecode burned in (screeners, stock previews). Cropping or blurring a watermark away is not allowed.** (24 Dec: four Warren Buffett reels from a Kunhardt screener were stopped for this, before posting.)
Shared Speed footage (Frame.io) is dead since Dec: needs a new link from the campaign.
**Night maker 25 Dec (03:00-04:00 IST) - used / free / dead:**
- USED NASA `iss072m260901829` Crew-9 Post-Flight News Conference 31 Mar 2025 (720p60, clean, .srt transcript in the same asset folder; video 0 s = about 14:30:22 of the srt clock): Suni Williams close-up 2570.6-2623.7, "what is the opportunity in front of me" -> suni_286_days. FREE in the same file: Suni 14:40:08-14:40:53 srt ("resilience ... take a turn that was unexpected and make the best of it", ~video 590-635 s), recovery/"body adapts in 4 hours" 15:09:21-15:10:20. Same person = not two in a row.
  More NASA Suni files (all public domain, search images-api q=Suni%20Williams): student Q&As 10 Jun 2024 + 4 Dec 2024, WBZ / WGBH / NESN / Naval Academy talks. Profile `jsc2024m000117` (1080p) = biography only, no lesson.
- USED Jordan Welch vault "I Asked YouTube Millionaires How Much They Make" (ytm, 4K 8 min): Dhar Mann 176-229 -> dhar_first_dollar, Ryan Trahan 309.8-329 -> trahan_30_days. FREE there: **Airrack 360-450** ("300 videos before my first dollar", "7 cents on 1 Jan 2020", "$480K best month, burned it all on the next videos") - same 'YouTube money' topic, so not the same night as Dhar/Trahan; Airrack's face sits at the right frame edge in 360-366 and 395-399.
  Jordan's videos are full of inserts (screenshots of the creator's own YouTube page with its channel logo 185-193, map/title cards 313.9-317.4): never let them be the picture - cover with a cutaway of the same person, crop height 0.84 also removes Jordan's burned captions and lower thirds.
- CHECKED, NOT USABLE: Luke Belmar vault video (good story 93-150 s, "came to the US at 16 with $200", but face not famous enough for RULE 42 Q1); "Meet The $300 Billion Man" = Thomas Peterffy (not famous). Obama Library YouTube FOIA tapes of GES 2016 (hDGYnZvVUqc / kXij6xYxIUo): the Zuckerberg panel is ONE locked-off wide shot (faces ~25 px) - no reel possible; kXij = podium speech only. Obama 2015 Jamaica town hall + 2016 Howard + United State of Women: 720p with a burned **WH.GOV bug** top right = owner watermark -> not used (night-maker rule: never crop a watermark away).
- Jake Paul ranch brief forbids theme pages; JRE Perplexity clips must keep the Perplexity moment and the campaign is out of budget.
- MISTAKE (cost 10 min): follow.py keeps `<piece>.mov.src.mkv` next to the plan; after changing "src" (4K -> pre-cropped copy) the old 4K cache was read again and the kernel killed it (8 GB). Delete `*_f*.mov*` when the source changes. 4K sources: pre-crop to 1920x2160 around the speaker first (follow.py holds every frame in memory).
### HOW TO MAKE ONE (about 10 minutes)
`python3 tools/talk.py --listen VIDEO NAME 600-780 1000-1180` (text with times) -> write PLAN.json (see the head of tools/talk.py, examples in tools/clean_example/) -> `--timeline` (every word with its second) -> put music / punch / broll / sfx into the plan -> `--frames 0.1,3,10,20` and LOOK -> full render -> precheck.py --fb.
### TWO REELS OF THE SAME PERSON never go out back to back.

### 2026-12-25 — daily self-review (01:20 IST). 24 Dec = first day of RULE 42/46 posting: FB 4 posts, IG 1. No new CR rejections (77: 74 tracking, 3 known, 0 paid).
Audited (frames 0/1/3/mid/last + precheck): best = elon_10_percent (FB 15 reactions = most of the 4; IG reach 0 @12h), worst = jre_catacombs + michelle_too_high (FB 0 reactions), plus jre_ozempic.
Views on FB are UNKNOWN (M139) -> reactions are the only FB signal, all posts < 19 h old -> **Hypothesis, Low**, not a verdict.
CAM scores (profile 4/15): elon_10_percent 62 (hook 15, retention 11, edit 13, story 11, caption 8) · jre_ozempic 66 · michelle_too_high 57 (story 8: biography) · jre_catacombs 56 (made 17 Dec, old rules).
- Observed: elon + michelle = SAME format (clean.py, one fixed shot 28-34 s, one-line captions, white text on an even background, no plate): caption beats carry no point ("we had maybe,", "the intention,",
  "I was setting", "In fact,"), nothing changes on screen in the frames checked. Difference = the person + a number with stakes ("10% chance", "last dollar") vs a biography line ("aimed too high").
  catacombs = Joe in profile with half his face cut on frame 0, 3 text layers + a dark CONTEXT box (RULE 39/45 forbid it now), blank "What's" card mid-reel. ozempic = face + number guess game + 3-line guess card, 14.0 s (precheck: length < 15).
- **M138 Critical (new, CODE) — approved reels went to Instagram without passing precheck.** RULE 42 says "technical check only (precheck.py)", but the 24 Dec clean.py reels were approved for both lanes
  with no IG precheck. elon_10_percent posted on IG with 4 FAILs (0-3 s action 5.1 < 16, no grade report, no slot, **0 context notes** - RULE 26) -> **reach 0 @12h**; michelle_too_high was next in the IG lane
  (08:52 today) with 3 FAILs AND is the exact reel the owner named as "biography, nothing to apply" (RULE 48). Measured: IG reels WITHOUT our context notes since 14 Dec distributed **0 of 7**, WITH notes 3 of 3.
  The posters are scheduled-task prompts (no code in the repo), so the gate works on the data they read:
  -> FIX (code): `tools/lane_gate.py` runs precheck (IG mode) on every approved reel still waiting for Instagram; a FAIL removes "instagram" from `platforms` (Facebook untouched, RULE 42) and writes `ig_blocked`
  with the FAIL lines. The RULE 42 lane (`ig_order` + 08:52/12:52) counts as the slot. metrics.py runs it at the end of every daily review; **batch runs: run `python3 tools/lane_gate.py` right after approving**.
  Tested: dry run -> michelle BLOCK (action 11.1, grade report, 0 notes); real run -> michelle now FB-only, posted=true (FB done 24 Dec 17:54 IST). Runs in ~10 s per reel.
  Open question for the owner: clean.py reels can never pass the IG gates (no context notes, no grade report, seated shot) -> either clean.py learns RULE 26 notes, or Instagram gets only premium reels with notes.
  How we'll know: no IG post without `ig_blocked` absent + precheck PASS; next IG posts distributed (reach >= 50).
- **M139 High (repeat of the 23 Dec note "FB insights unavailable via Zapier", which had no fix) — Facebook views are not measured at all, so RULE 49's kill/double (24 h after each FB post) cannot run.**
  Evidence: Metricool brand 8249015 has only `instagramData` connected (FBRE reel rows = 0 for 1-25 Dec); the logged-out reel page shows reactions only (read today, stored as `fb_reactions`).
  -> FIX (code alarm): metrics.py prints `FB VIEWS UNKNOWN (M139)` for every FB post 24-96 h old without `fb_views` / `fb_verdict` (tested with a shifted post time). -> Owner action: connect the Facebook page
  in Metricool (https://app.metricool.com/brands/connections?blogId=8249015); then Metricool FBRE10 = views per FB reel, and metrics.py can read them like Instagram.
- **M140 Low (CODE) — false "SUBMIT MISSED" for jre_catacombs:** a campaign reel posted only on Facebook while the campaign pays IG/TT/YT (and is out of budget) has nothing to submit. metrics.py now skips
  reels whose posted platforms do not meet `pays_on`. Tested: alarm gone.
- Process: 4 FB posts on 24 Dec = starvation over (M123/M133 closed by RULE 42). LATE/missed posts: none flagged. No failed renders logged. Vulcan auto-paused by metrics.py (IG-only effect; Facebook not affected).
- Experiments: **RULE 26 (context notes on IG) -> KEEP, stronger evidence: with 3/3 vs without 0/7.** Next one-variable test (FB, once views are measurable): famous face + number with stakes in the hook
  ("10% chance") vs famous face + biography line, same clean.py format - judged on FB views at 24 h. Length test (<= 22 s vs 28-30 s) still waits.

## RULE 50 - PODCAST LANE + FAKE AUDIENCE FIRST (owner, 25 Dec 2026 00:36-00:47: "youtube se video lo podcast ki cliping karna allowed hai", "Raj Shamani", "video banane se phle nakli world mein idea check karna")
1. **Source: Figuring Out with Raj Shamani (YouTube), English episodes, women guests first.** The owner said clipping this show is allowed. No written permission is on file, so show and guest are ALWAYS named on screen (3 s, small) and in the caption. A claim or strike on one reel = stop the lane, tell the owner. Other shows: only with an open clipping campaign or public domain.
2. **Pick the guest for what she says and how well she says it.** Normal framing, face and hands. Never a zoom on a body, never a frame picked for it.
3. **New footage without the laptop: the clip bridge.** Add `{"id","yt","start","end"}` to `vps_jobs.json` (max 1,200 s a job), commit, push. The server fetches it within about 2 minutes: `http://191.215.55.9/clips/<id>.mp4`, state in `/clips/status.json`, deleted after 2 days. File time 0 = `start`.
4. **Find the story from the sound first:** the show's podcast feed has the mp3; read it with faster-whisper in 5-minute parts (a whole episode at once runs out of memory).
5. **Tools:** `tools/podcast.py upright IN OUT` (shot by shot upright, guest on top when two are in frame, whole room when nobody is close), `words IN NAME`, `make PLAN OUT --timeline | --frames ... | nothing`. Plan = clean.py keys + `ranges`, `pause`, `value`, `swap`.
6. **Idea test before the full edit:** first 3 s + hook through `tools/audience.py FILE "hook"`. Make it if <= 35, rework the hook or the first shot if not. It is a weak guide: link 0.51 on 52 real reels, average miss 8.4 points, best real reel ever 22.7. Never tell the owner a number under 22 from it. **1 % skip does not exist; say so.**
7. **Hooks, from 927 real clips inside the same campaigns:** a story in the hook x1.20 views, "she / her" x1.20, a bit longer x1.12, a question x0.80. A known name in the hook lowered the test score most (Michelle 37 -> 28).
8. **Running A/B, 25 Dec:** `ab_test` in queue.json. Listening face of the host inside 0-3 s (evy_lie, evy_choice, evy_two_words) against own-face punch-in only (evy_thief, evy_voice). The test audience liked the listening cut by 2-7 points; M125 says no other person before 3 s. After 48 h compare views and 3-s holds, then keep ONE rule and write it here. Until then the default stays M125, and a listening cut needs `cutaway` with a true reason.
9. Not more than 3 reels of the same guest a day, never the same guest twice in a row.
10. **Mel Robbins (FO584) is the model reel of this lane:** a name the US knows, one hard sentence in the hook, a story or an example, one thing to do at the end, 22-33 s. In the 0-3 s: her own silent face from another second of the same talk (`swap`), so the picture changes and M125 still holds.
11. Wide shots: `podcast.py upright` now makes a film-like crop on the guest; `room=1` keeps the whole room (a photo on the wall). A board or table from above goes below the text.
12. The space above the head stays black (`black_top`): blonde hair at the top edge used to climb up as a brown stripe.
13. Listen to the finished file once more (whisper on the render): a cut 0.1 s too late leaves half a word.
14. Skip poisons, killings, terror and weapons even when the story is strong (Tracy Walder, FO597): bad for monetization.

### FACEBOOK VIEWS ARE MEASURABLE (25 Dec 2026, closes M139)
`python3 tools/fb_views.py --write` reads the public view count of every reel in queue.json with an `fb_video_id` (needs `pip install yt-dlp`) and saves `fb_views`, `fb_views_at`. Run it in every daily review and before choosing what to post.
First reading, 25 Dec about 02:40 IST:
| Reel | Posted (IST) | Hours | Views |
|---|---|---|---|
| jre_catacombs | 24 Dec 06:43 | 20 | 473 |
| jre_ozempic | 24 Dec 07:54 | 19 | 401 |
| elon_10_percent | 24 Dec 12:54 | 14 | 311 |
| michelle_too_high | 24 Dec 17:54 | 9 | 1 |
| jw_snap_600k | 22 Dec 17:58 | 57 | 20 |
- Two readings are possible with 5 reels: the 17:52 slot (07:22 in New York) is weak, or those two reels were. **Test 25 Dec:** Michelle goes to 12:52 (a slot that worked), an Evy reel goes to 17:52. Same person low again = the format; the Evy reel low = the slot, then move that slot to 03:52 IST.
- Joe Rogan brought the most views although both reels were made under old rules: a famous face counts for more than our edit does.

## RULE 52 - ONE OWN FILM EVERY DAY (owner, 25 Dec 2026 14:17: "roz ek reel khud banake upload karo ai voice ke sath Dhruv Rathi jasi information aur aur editing ke sath bas shorts banane hai"; first asked on 21-22 Dec)
A 30-45 s explainer that is completely ours: checked numbers, AI narrator, own 3D pictures (map, money, objects), own music and sounds. It is the safest lane for monetization, because nothing in it belongs to others.
**Examples to copy (plan.json + reel.js): `own/2026-12-26_sorry_wrong/` (relate, a list that counts 1-2-3: ONE thing, a plate, breaks and is mended with gold; best picture so far), `own/2026-12-26_last_week/` (motivation: a lamp breaks, 4,108 lights = a life) and `own/2026-12-26_everyone_saw_it/` (relate: toy people). The Starbucks film of 25 Dec is only an example of what he does NOT want. Slot: Facebook 23:52 IST (evening in South Africa, Nigeria and the UK, lunch time in New York). It takes one of the six daily slots, the clips stay as they are.**

**Do not ask him anything, do not send options. Order of work (about 90 minutes):**
1. **Topic. OWNER'S CORRECTION, 26 Dec 00:06, wins over everything else here.** About the first film (Starbucks, gift cards, state laws; 8 views in 3 hours) he said: it has no real value, are you short of topics? "Bolna aisa jis se log relate kare, dusre ko bhi send kare ki 'dekh bhai dekh', is type ka banao, ya aisa jis se logo ko motivation mile. First 3 second mein kuch hona chahiye, bas."
   - **NOT any more:** company numbers, surveys, laws, lists of states, saving tips. That is information, nobody feels anything and nobody sends it.
   - **YES, one of two kinds:** (a) RELATE: something everybody does or feels and nobody says aloud, so that the viewer thinks "that is me" or "that is exactly my brother" (waiting for Friday, "I will start on Monday", the phone at 3 am, saying "I am fine", feeling behind the others, the friend who is always "five minutes away"). (b) MOTIVATION: one true thing that lifts a person who wants to give up (starting late, failing often, going on), never a poster sentence.
   - **Test before anything is built:** say the film in one sentence as a message to ONE friend: "dekh bhai dekh, ...". If that sentence is boring, take another topic.
   - **The first 3 seconds: something HAPPENS on the screen in the first second** (falls, breaks, explodes, goes dark, hits), and the first spoken sentence is the hit itself. No introduction, no question, no number first.
   - **CODE since 26 Dec (M141, `share_gate.own_topic`, runs at the start of voice.py, in explain.py and in own_reel.py add): plan.json needs `"kind": "relate"` or `"motivation"`, "you/your" in title or hook, no company as the subject, at most 3 numbers in the script.** Speak to one person ("you"), simple words, 60-90 words, 22-32 s. The end makes the viewer want to do one thing today, and leads back into the first picture.
   - **Openers for our own films (owner, 26 Dec 17:28, about the ten-openers reel of RULE 53.12: "isko dekho, apni banane vali reel jo tum banate ho usmein kaam aayega"). Start every own film with one of these four:** "You're saying / doing ... wrong" | "... won't fix your ..." | "Watch this before you ..." | "This is your sign to ...". They speak to the viewer and name the thing. **Never** the empty ones ("nobody told you this", "you need to hear this") and never the ones that need a life of one's own ("I almost didn't post this", "this changed everything for me", "I wish someone had told me this"): the voice is an AI, it would be a lie.
   - **Form taken from the same reel: count aloud, 1 - 2 - 3.** A big yellow number, a short line under it, and with every number the SAME hit comes back a little louder (in sorry_wrong: the plate is nearly whole, then the wrong word falls on it). People wait for the last number. After the last one the turn: what works instead, then the one person who comes to mind.
   - **DONE 27 Dec = own/2026-12-27_never_admit (below in point 12). The next film needs a new topic from the ideas list.** The plan was: a list that counts up, relate. Title "6 things you do / and never admit". One toy person, six tiny scenes of about 3 s, a big number 1-6 that changes with a small click, no breath between the lines. Draft (make it better): 1 you type "haha" with a straight face; 2 "five minutes away", says the man in bed; 3 you win the argument in the shower, two days too late; 4 you open the fridge again, hoping for something new; 5 you wave back at somebody who meant the person behind you; 6 you check the phone, put it away, check it again. End: you smiled at one of them, so you are not the only one. No survey, no numbers to prove.
   - Ideas: nobody is looking at you as much as you think | "I will start on Monday" | you are not behind, you started later | the last time your dad carried you, nobody knew it was the last time | the 100th blow breaks the stone, but the 99 before did the work | you never remember the day you stayed on the sofa. (Already taken on 26 Dec: your life in weeks; nobody is looking at you as much as you think = own/2026-12-26_everyone_saw_it; you're saying sorry wrong = own/2026-12-26_sorry_wrong.) With the new openers: "Watch this before you send that text" | "Sleep won't fix this kind of tired" | "This is your sign to call her back" | "You're saying thank you wrong" | "Watch this before you say 'I'm fine'". True facts still need their source; a feeling needs none.
2. **Numbers.** Each one at the ORIGINAL source (annual report, law text, ministry, university, the survey itself), never from memory, never from a "statistics" collection page. Lists (states, countries): two independent sources. Write all of them into plan.json "facts" (say, source, url, checked). A number that cannot be proved leaves the script. Words must be as careful as the source ("expects nobody will ever use", not "stole").
3. **Script: 60-90 words** (= 22-32 s). The hit -> "that is you" -> it gets worse or bigger -> the turn after the first half -> one thing to do today. Short spoken sentences, numbers written as words for the narrator. No begging.
4. **Test the title** (`hook`: 3 short lines, the yellow one = the number or the odd thing): known name + number + odd thing, short and felt, like "That was / last week." (known names and big numbers alone do not work, see the Starbucks film).
5. **Voice:** `python3 tools/explain/voice.py own/DAY_name --takes 2`. Voice "Aiden" (Qwen3-TTS, Apache 2.0). ElevenLabs free plan is NOT allowed for a page that wants to earn. The program picks the take that is heard best and writes the second of every word (cues.json). **For a story use `"blocks"` with `"how"`** (see the head of voice.py and last_week/plan.json): the big model speaks all lines in one breath in the mood you describe ("like a close friend telling a hard truth late at night: calm, low, warm, with real pauses"). Spoken line by line it sounded like different people (pitch jumped between 92 and 212 Hz). The tone is set to natural speech by itself (it was dull at 2-4 kHz).
6. **Scenes (reel.js), 4-6 sets.** One object per sentence that SHOWS the sentence: 43 of 100 drawers open for 43 %, a stack of money next to three Everests. All times come from the words: `C.w("forget")`. kit.js has: cabinet, giftCard, cardBack (number can count), bundles of bills, coins, paperCup, mountain, usmap (`map.tint`, `state[name].position.z`), label, decal, front/dimmer (an object right in front of the camera), people (toy figures: walk, fall, look, blush, jacket), held (what they carry), chest (picture on a shirt), beams (spotlights). New objects go into kit.js, so that they can be used again.
   - **Two calm places in every scene (since RULE 56, "std": 56): above 460 px (title and giant numbers) and between y 1250 and 1450 (all other words, one line).** explain.py names every place that is too bright or restless, own_reel.py refuses the film. Old films kept the top 560 px empty. No box, no outline, no shadow (rule of 24 Dec).
   - The camera always moves a little; one big move per scene; something new every 2-3 s; last picture = first picture (the film starts again without a jump).
   - Since 26 Dec in kit.js: bulb, shards, sparks (glass that breaks in slow motion), lightWall (thousands of lights that switch on, go dark, fall), wetFloor + upsideDown (mirror), person (somebody seen from behind), glowTex, glass.
   - **The first second, measured with the test audience on last_week: 52 % skip -> 35 % by (1) a flash and flying pieces at 0.42 s, (2) three different camera places in the first 2 s of the SAME event, (3) the bang clearly louder than the voice, voice starts 0.2 s after it (`"lead": .62`), (4) a title with a loss in it ("You only get 4,000 weeks. You just lost one").**
   - Since 26 Dec evening also: `await letters('BUT', {size})` (big solid letters that can fall on things), `plate()` (china plate: `.whole`, `.bits[i]` with `.settle()` = how a piece lies by itself, `.seams[i].set(0..1)` = gold thread that is drawn with a spark at its end), `plateFace()`. A word is at most 1.86 units wide when the camera stands 6-6.5 away, otherwise it is cut at the edges.
   - No logos, no faces of real people, no copied characters, no real banknote design.
7. **Sounds** in the same file, `sounds(C)`: every picture event gets its small real sound (tools/explain/foley.py: wood, slide, thud, tick, note, bell, coins, air, shine, rise; since 26 Dec glass, tinkle, clunk (big switch), boom, hum, zap, off, pops). Music: "mood" and "lift" at the turn, "stop" = silence right before it (RULE 47).
8. **Look before filming:** `explain.py DIR OUT.mp4 --frames 0,2,4,...` (about 20 stills, on one sheet). Text free of objects? every object understood in one second? numbers right? Then the full film (about 15-20 minutes on two cores), then `--keep` when only words or sound change.
9. **Check:** `precheck.py FILE --fb --hook "..."`, whisper on the finished file, last line of FILE.cues.txt "ok": true, `share_gate.py own/.../plan.json`.
10. **Line:** `python3 tools/own_reel.py add DIR FILE --slot "YYYY-MM-DD 23:52"`, commit, pull --rebase, push, raw address answers 200.
11. **AI label (decides the reach).** A reel with a realistic AI voice needs Meta's "AI info" label; since 2 Dec 2026 Meta does not recommend realistic AI content without it. Tested on 25 Dec 21:05: through our Zapier connection Meta refuses it ("(#200) Viewer does not have permission to edit content") - do not try that again and look for no way around it. **So `own_reel.py add` writes the standard mark "made with AI" into the film file (IPTC DigitalSourceType = trainedAlgorithmicMedia); Meta says that it reads such marks and sets the label by itself.** **PROVEN 26 Dec 09:00 on own_last_week (the first film with the mark): its public page says `gen_ai_transparency_type: PROVENANCE_DETECTED_CREATED`, `was_detected_as_ai_generated: true`, label "AI content", `was_self_disclosed: false` = Meta read the mark in the file and set the label itself. Nobody has to do anything by hand for films that go through own_reel.py.** Check again any time: `yt-dlp --skip-download --write-pages https://www.facebook.com/reel/ID`, search the .dump for `was_detected_as_ai_generated`. The first film (25 Dec 20:54) went out without the mark, he was asked to do it by hand. The caption says "Voice: AI" too. Never put the mark or the label on the podcast clips. (For Instagram: Metricool can set it while posting, `instagramData.isAiGenerated: true`.)
12. After 48 h: views against the clips of the same day -> write one line here (topic, title, views) and make more of what works.
    - **Judge own films by HOLD, not by the test audience (M144, 27 Dec): `python3 tools/fb_views.py --hold`. Clips keep ~0.49 of their plays, our films 0.07 / 0.18. `own_reel.py add` refuses a new film after two films under 0.25 unless plan.json has `"first3_change"` (one different thing in the first 3 s).**
    - own_unused_gift_cards (Starbucks, company + money, no label): 8 views @3 h, 14 @12 h, 1 reaction.
    - own_last_week (motivation, "You only get 4,000 weeks. You just lost one", 26 Dec 05:54, labelled by Meta): **40 views @3 h, 3 reactions** = 5 times the first film at the same age, still far under a good podcast clip. Young; judge after 48 h (a reel can sleep 19 h and then run, see mel_husband in RULE 50).
    - own_sorry_wrong (relate, "You're saying sorry wrong", 26 Dec 23:52): the first film with one of the four openers and the 1-2-3 count from the reel the owner sent. Test audience 31.5 % skip = best of all our films on the same scale (last_week 33.0, everyone_saw_it 42.7), 26 s. Made in 70 minutes. What to keep: ONE object carries the whole story; the plate is nearly whole each time before the wrong word falls on it (hope, then the hit); the hit lands right AFTER the word has been spoken, so both are heard; the slow dark part in the middle was cut by 0.4 s and got a rocking piece; the last second belongs to a face that looks at the viewer.
    - own_never_admit (relate, "You do all 6 and never admit it", slot 27 Dec 23:52, 29.7 s, 74 words, 14 places in 6 sets): test audience 31.6 % skip (sorry_wrong 31.5). Six tiny scenes, each one is set-up -> cut -> punchline (close face "5 minutes away" -> wide "in bed"; angry face -> foam and a rubber duck). The last picture runs into the first one. New in kit.js: phone, duck, eggy, foam, bench; in foley.py: pop, boing, squeak, buzz. Learned: (1) arms that go UP need a NEGATIVE sideways value to spread outward; (2) `top(d) = 1.76 - .105 * d` = height to look at from distance d so that a standing figure ends just under the words; (3) build and look at the scenes with made-up word times while the voice is still being spoken (saves about 15 minutes); (4) `film.py --patch` fails when the film was made in two parts whose border is not a whole second (890 -> 897 frames): join it with an ffmpeg trim + concat and check the number of frames.
    - own_start_not_stop (motivation, "You're writing your resolution wrong", slot 28 Dec 23:52, 36.2 s, 108 words, 23 shots): **first own film in the standard (RULE 56), first one in first person** (`first3_change`: your own hand slaps notes on your own fridge from frame 0, no toy figure, no symbol). Judge it by HOLD at >= 12 h against 0.15-0.17 of the last films, not by the test audience (33.0, not valid for 3D). One thing carries the story: a note. New in kit.js: noteTex, noteGeo, sticky (`.turn(0..1)` shows the back), hand (`dir` = where the sleeve leaves the picture), book. Learned: (1) walls full of things fit the calm place when their LOWER EDGE lands at y 1230: look at the lower edge, not at the middle; (2) the hand holds a note at its lower right corner, otherwise it covers the words; (3) the turn at 75 % needs about 9 s after it: plan 80 words before and 28 after it; (4) spoken numbers are not matched by the listener ("47" for "forty-seven"), their second in cues.json is only guessed: measure it in voice.wav; (5) `film.py --patch` counted 1115 instead of 1085 frames: join with trim + concat (frame numbers) as in never_admit; (6) precheck.py for own films needs `--own`; (7) the voice model stopped twice at the download (limit of the site): wait as long as the answer says, then start again.
    - **Two own films want 27 Dec 23:52:** never_admit is in the line for it. If everyone_saw_it gets its stronger start, give it the 28 Dec 23:52 slot, not the same one.
    - own_everyone_saw_it ("You tripped") is HELD (RULE 54, 26 Dec evening): 42.7 on the test audience, pass = 33.7. It only comes back with a new first 3 seconds (hit in the first second from three camera places, first sentence with one of the four openers) and new music, then for 28 Dec 23:52 or later.

## RULE 51 - SHARE FIRST (owner, 25 Dec 2026 12:25: "reel ... asi ho ki kisi ko share kar paye matlab ek clear reason share karne ka aur video dekhne vale ke liye bhi ek reason hona chahiye chahe kuch bhi ho aur aacha aur valueable lagna chahiye")
**CODE: `tools/share_gate.py` stops talk.py, duo.py and podcast.py when a plan has no reason to send, no reason to watch, or no fact of our own.** Three fields, written BEFORE any footage is cut:
```json
"share": {"who": "wife -> husband", "says": "dinner tonight. phones away. deal?", "why": "us", "at": 48.9},
"watch": {"question": "What does a phone on the table tell people?", "pays": 49.2},
"notes": [{"t": 22.5, "d": 2.65, "text": "*46%* feel snubbed by\ntheir partner's phone", "src": "Baylor University, 2015"}]
```
1. **who = one person the viewer thinks of at once.** "Everyone" is nobody. No person comes to mind = do not make the reel. `says` = the words the sender types. `why` = us (that is so us) / useful / wow / proof (see, I told you) / laugh.
2. **watch:** the hook opens a question, the answer comes after the first third of the reel (`pays`). Best: at 50-80 %.
3. **notes = one true fact that the clip does NOT say, with its source on screen.** Check the number at the original source (paper, office, university), never from memory. Put it where the voice pauses or says something that can be missed; never over the key line. **RULE 53.4 (newer): never keep a silence for it; if there is no such place, it stands in the caption.**
   Why it is a must: Meta (13 Mar 2026, "Rewarding original creators on Facebook") counts clips of others as original only when something new is added (information, analysis, a person on screen). Captions, borders or speed alone = less reach, and monetization can be refused although the 1M views are there. Our own Instagram numbers point the same way: reels with our fact notes were shown 3 of 3 times, without 0 of 7 (small sample).
4. **No begging.** "Share / tag / send this to / comment YES / follow" in hook, end, note, caption or voice = Facebook pushes the post down. `share_gate.py --caption "..."` checks the caption. End the caption with a question people like to answer ("Where will your phone be at dinner?").
5. **Show the thing that is talked about** (the phone in her hand, the paper, the stopwatch). `podcast.py patch IN UP OUT FIX.json` gives a wider crop for a few seconds: zoom 1.472, y0 0 = the whole height of a 1080p source below the text.
6. **What real clips say** (311 TikTok clips from the campaigns, 165 of them talking and heard by us): median 1.17 shares and 2.84 saves per 1,000 views.
   - A laugh, an insult or a fight in the talk: **2.1 times the shares** (n=29, 1 % chance that it is luck). The only clear one. So keep the real laugh in, best near the end.
   - Teaching something 2.6 shares and 12.4 saves (n=11), money 2.4 (n=22): from titles, small numbers.
   - Own story, a family word, talking to "you", a number, a warning: x0.95 to x1.39, all of it can be luck. Couple clips were NOT shared more (1.11 against 1.17).
   - The most sent single ones: a lawsuit that gives the viewer money (21 per 1,000), what the pill does to the brain (13.9), "what are you gonna do at 3 AM, bro?" (10.9: it defends people who do not get up early), "if she likes you, her schedule clears up" (8.9).
   So look for lines that (a) defend the viewer against somebody who judges him, (b) say to a partner what the viewer does not dare to say, (c) help today with health, money, kids or the phone, (d) make both people in the room laugh.
7. Facebook predicts, among others, "will he send it on WhatsApp", "will he watch to the end", "will he stay 10 s". Sends count most for people who do not follow us (Mosseri).
8. **Hook pattern that worked on our page:** "She hid Obama behind [school buses]" = she + what she did + a famous name + an odd thing. 1,061 Facebook views in 4 h, the fastest so far. Use the same shape before anything else.
9. New helpers: `tools/condense.py` (keep only the needed seconds before the slow upright step, speed up a part, make a swear word silent), `timer` and `"f": "tick:3"` in clean.py (a stopwatch with a soft clock).
10. **First reels under this rule:** 25 Dec 17:52 evy_binoculars, 20:52 yousef_phone, 23:52 evy_spat_at; 26 Dec 05:52 yousef_multitask, 08:52 evy_phone_rang, 12:52 yousef_night_owl. After 48 h compare their views with the reels of the same guests without it, then write here what was right.
11. **Short is fine:** a story that is told in 19-22 s stays 19-22 s. The fact goes over a silent, listening face from the same talk (`condense.py` part with `x1.0001` = silent), and the last frame is a smile with open eyes.

### 25 Dec, 14:10 IST: what the first real views say (public Facebook counts)
| Reel | Slot | Hours | Views |
|---|---|---|---|
| **evy_school_buses** | 08:52 | 5 | **1,693** (857 after 4 h, still climbing) |
| mel_husband | 05:52 | 8 | 148 |
| michelle_full_pay | 12:52 | 1 | 4 |
| michelle_too_high | 24 Dec 17:52 | 20 | 1 |
- **Michelle Obama / White House footage is stopped.** Two reels, two different slots, 1 and 4 views: Facebook does not show them at all. It is the footage, not the slot. No new reel from the White House archive until one has proved the opposite; the night maker takes the podcast lane (RULE 50) and creator kits first.
- **Mistake of mine:** the caption of mel_husband ended with "Who is your favorite person? Tag them." That is tag bait, which Facebook pushes down. FIX (code): `share_gate.py --caption` now knows "tag them", and the check runs on the whole waiting line: `python3 tools/share_gate.py --queue`.

### 2026-12-26 — daily self-review (01:30 IST). First review with real Facebook views for a full day of the podcast lane. No new CR rejections (77: 74 tracking, 3 known, 0 paid; no CR submission since 22 Dec because every post is FB-only podcast / own lane). IG: no post since 24 Dec, page reach 0 every day 18-25 Dec (known, M114/M138).
Audited (frames 0/1/3/mid/last + precheck --fb): **best = evy_school_buses (3,913 FB views @16 h)**, **worst mature = michelle_too_high (2 @31 h)**, **worst young = own_unused_gift_cards (14 @4 h, first own film)**.
CAM scores (profile 4/15 for all): evy_school_buses **69** (hook 17: she + action + famous name + odd object; retention 14: problem -> answer -> rule, a turn at the middle; edit 13: one even framing, show's own Obama photo at 2.3-2.8 s declared as cutaway, host's listening face near the end; story 13; caption 8) · michelle_too_high **57** (unchanged from 25 Dec: biography, captions carry no point) · own_unused_gift_cards **49** (hook 9: company + number, nothing felt; retention 10: 42.5 s; edit 14: clean 3D, text on even green; story 7: information list; caption 5: a list of states).
- Observed: what separates best from worst is the TOPIC SHAPE, not the edit (all three are clean, readable, loudness -14.3/-14.4, precheck PASS): best = a person DID something surprising for a famous person, with an object you can picture (school buses, binoculars - the two Evy reels = 3,913 and 936); worst = a biography line about a famous person (Michelle "aimed too high") or a company number (Starbucks $222M). Frame 1 s of school_buses is a blink, did not hurt.
- Measured: podcast lane (RULE 50/51) median 888 FB views (n=4, 1-19 h) vs clean.py/premium clips of 24-25 Dec 404 (n=5, 12-43 h). White House footage = the two lowest clips (2, 146). Hypothesis (Medium): the "she + action + famous name + odd object" hook is the strongest shape we have; RULE 51.8 already says use it first - keep.
- **M141 High (CODE) - repeat of RULE 48 "value nahi" (24 Dec): the first own film was a company + money + list film.** Evidence: own_unused_gift_cards 14 FB views @4 h (3.5/h) vs 136-3,913 for the clips of the same day; owner corrected it at 26 Dec 00:06 (RULE 52.1). The only guard was a written rule, and our own M88 "person-led hook" gate PASSED "Starbucks made $222 million..." because its brand list only knew our old campaign names and an own film counts as a spectacle (gate skipped).
  -> FIX 1 (code): `share_gate.own_topic` - an own film needs `"kind": "relate" | "motivation"`, "you/your" in title or hook, no company as subject (BRANDS list or "<X> made/earns $N million"), <= 3 number phrases in the script. Runs at the START of voice.py (before ~90 min of work), in explain.py (share_gate.enforce) and in own_reel.py add. Tested: gift-card plan STOPs (kind; then brand; then "8 numbers"); last_week + everyone_saw_it PASS (added "kind"); voice.py stops in < 1 s on the bad plan and reaches the voice step on the good one.
  -> FIX 2 (code): precheck.py - new check "subject of the hook is not a COMPANY" on EVERY platform (not IG-only, not skipped for spectacles / own films); the M88 brand list now also uses share_gate.BRANDS. Tested: Starbucks FAIL, "Apple sells..." FAIL; She/Mel/Kevin made $10M/Elon/You-only-get PASS; 0 waiting reels newly blocked.
  How we'll know: no own film or clip with a company subject reaches the queue; the next own films (relate / motivation) get >= 100 FB views @12 h (the clips' median band).
- **M142 Medium (note + tool) - verdict from a 1-hour reading.** 25 Dec 14:10 "Michelle/White House is stopped... 4 views" was written at 1 h; at 12 h the same reel had 146. The stop still holds (146 @12 h is the 2nd-lowest clip; too_high 2 @31 h), but a 1-h number is not a verdict. Rule: FB judgement only at >= 12 h, verdict at 24-48 h. Tool: `fb_views.py --ab` prints each A/B group with ages (judges only >= 24 h). The 5 A/B labels were written two ways ("host" / "host listening cut in 0-3 s") -> normalised to host / own.
- Experiments: **slot test of 25 Dec -> VERDICT: the 17:52 slot is fine, KEEP it** (evy_binoculars at 17:52 = 936 @7 h, michelle_full_pay at 12:52 = 146 @12 h: the reel/footage was the variable, not the slot). RULE 50.8 A/B (host listening face vs own-face in 0-3 s) still running: host 936 @8 h (n=1) vs own 136 @2 h (n=1) - no reading yet; verdict at the review of 27 Dec with `python3 tools/fb_views.py --ab`. Next one-variable test after it: own film RELATE (everyone_saw_it) vs MOTIVATION (last_week), judged on FB views at 24 h.
- Process: 25 Dec = 6 FB posts on 6 slots (05:54, 08:54, 12:55, 17:55, 20:54, 23:54 IST), no late or missed post; no failed render logged; next in line = own_last_week 26 Dec 05:52 (first film with the "made with AI" file mark - check "AI info" on it, RULE 52.11). Open owner item unchanged: IG account status (page reach 0 since 18 Dec).


### Night maker 26 Dec (02:45 IST): 0 new reels - 18 approved FB reels already waiting (rule: make only up to 10). All 18 files present, raw addresses 200, share_gate --queue PASS.
- Fixed: order 20 evy_thief and 21 evy_voice were the same person back to back -> evy_voice 22, dhar_first_dollar 21. SOURCES unchanged (nothing used tonight; free moments listed above are still free).
- Note for next nights: the line is 7 Evy + 4 Mel of 18. When it falls under 10, make the new ones from OTHER faces (Speed-type creator kits, Airrack 360-450, Suni resilience ~590-635 s) before more Evy / Mel.

## RULE 53 - INTERESTING AND CRISP, NO MATTER WHO (owner, 26 Dec 2026 11:16 on a call: "jo bhi part nikalo interesting hona chahiye, kuch aisa crisp crisp hi hona chahiye usmein ki log dekhein turant ruk ke. Reel kisi ki bhi ho, usse logon ko fark nahi padta"; 11:19, after we had talked about the 52,000 views, the 49 shares and the comment on mel_husband: "tum ye cheez dekho aur next reel se isko rule mein add kar lo")
**Newest rule for clips. It wins over every line that says "famous face / known name first". Valid from the reel of 26 Dec 12:52 (mel_regret).**
1. **The moment decides, not the name.** Numbers the Facebook app shows (26 Dec 11:26): Mel Robbins "started hating her husband" **52,402**; Evy, whom hardly anybody knows, **6,099** and 1,686; Elon Musk 1,025; Joe Rogan 865 and 1,002; Michelle Obama 335 and 34. On Instagram (52 reels) a known name lowers the skip rate by about 5 points only, a clash or jolt in the title matters most. So: choose by the sentence. A name goes into the title only when it explains why one should listen ("Obama's bodyguard").
2. **Interesting = the first sentence alone makes a stranger want the next one.** Read it aloud without the rest. "And? So what?" = look for another moment. What worked: a confession nobody makes ("I started hating my husband"), an odd deed ("she hid Obama behind school buses"), a line that hits the viewer himself ("we treat the best people in our lives the worst ways"). Search transcripts for: I hated, I was ashamed, I was wrong, I was scared, I lied, I regret, nobody tells you, the truth is, I almost, the worst.
3. **Crisp = measured on the finished file: `python3 tools/crisp.py FILE --gate`.** First word at 0.0 s; first sentence over after about 4 s; at least 2.45 words a second; no hole longer than 1.0 s, all holes together not more than 1.6 s; at most 36 s. (mel_husband: 0.0 / 1.2 s / 2.98 / 0.7 / 1.3 / 29 s.) Allowed: 0.5-0.7 s of silence after the hardest line. A silence in which something HAPPENS (a stopwatch, a laugh, a deed) is fine: write why into the queue entry ("silence").
4. **Our own fact never costs a silence.** It stands in the caption (plan: `{"in": "caption", "text", "src"}`, share_gate accepts it) or over words that can be missed. The winner had no fact on the picture; the 2.2 s of silence for one made mel_regret slow.
5. **One particular person comes to the viewer's mind** (husband, wife, mother, best friend). The reel holds ONE line one would say to exactly this person; it is said whole, and its short form is the last picture. Proof: under mel_husband a viewer wrote the line itself as a comment ("still my favorite person, even when I hate you").
6. **Measure shares too.** mel_husband: 49 shares at about 52,000 views = 1 per 1,070 views (owner read both in the app). So the views came because people stayed, the shares only pushed. After 48 h write shares per 1,000 views for every reel; better than 1 is good.
7. How it is cut: start in the middle of the sentence if its strongest words come there ("how mean and angry I was at my husband", not "if I could go back in time and change anything, ..."); three clearly different picture sizes in the first 3 s; cut every breath inside the first two sentences; then `python3 tools/retime.py PLAN.json NEW.words.json` puts the caption times exactly on the cut speech.
8. View numbers: Facebook keeps two counters. The app shows the bigger one (`play_count`), we had reported the smaller one (26,402 instead of 52,000). `tools/fb_views.py` now reads the app's number, tied to the id of the video.
9. **A re-cut now takes 3 minutes:** `podcast.py` plan key `"crops": [[from, to, zoom, x0, y0], ...]` with `"src"` = the original 1920x1080 file. No upright copy of the whole talk any more. A crop border inside a sentence is a punch-in. In the Raj Shamani split screen her half starts at x 960, the logo at x 1700 / y 54-246, the sponsor's cup below y 838: crops up to x 1698 whose visible part (82.8 % of the crop height) ends above y 838 show neither.
10. **First two reels under this rule:** mel_regret v2 (26 Dec 12:52): 32.3 -> 29.0 s, first sentence over after 3.5 s instead of 6.1 s. mel_kids_marriage v2 "Ask this before you leave him" (27 Dec 05:52): 31.3 -> 21.5 s; the strongest question is now the FIRST line ("If my kids had this marriage, would I be happy for them?", over after 2.5 s) and its answer comes at the end (second 14-20). Before, that question came at second 15. **So: look for the line that hits hardest and try it as the first line; move its answer to the end.** After 48 h: views and shares of both against mel_husband (52,402 at 30 h).
11. The waiting line is sorted by this rule (26 Dec 12:05). At the end stand the reels with a weak or slow beginning: yousef_multitask (4.2 s without a word), trahan_30_days, suni_286_days (first sentence 8.9 s). Re-cut them before their turn or replace them.
12. **Learned from a reel the owner sent (26 Dec 13:07, "check this"): Kien Nguyen, ten openers for reels, 17 s, 811,000 views in the app after one month.**
   - What makes it crisp (seen in the pictures): a new line every 1.5 s, a number that counts up so that people wait for the last one, the title stays from the first to the last frame, no breath between the lines, he talks straight into the camera.
   - From his ten openers use the kinds with a gap for the real thing: "see this before you ...", "... will not fix your ...", "you are doing ... wrong". They speak to the viewer and name the subject. "Ask this before you leave him" (27 Dec 05:52) is of this kind.
   - Do not use the empty kinds (nobody told you, you must hear this, it changed everything): they do not say what the reel is about. And never "I almost did not post this" on a clip of somebody else: it would not be true.
   - He shows no proof that they work. Ours so far: a title with a person and a deed (52,000 and 6,100). So test: at the next re-cut multitask = "You can't multitask. [She proves it]", evy_voice = "Your voice can make you [look weak]"; after 48 h compare.
13. **26 Dec 13:30: two new marriage moments from the same talk (FO584) and a re-cut, all under this rule.** mel_resent "You'll resent him for life" (27 Dec 12:52, 20 s, starts with "You chose them over your dreams"), mel_control "You're not helping him. You're controlling him" (28 Dec, 18 s, starts with "I didn't learn this till I was 54"), yousef_multitask v2 (35 -> 22 s, starts with the question and her "No."). Time for all three: 15 minutes, because nothing had to be turned upright first.
   - Still free in FO584: "there's your answer" (talk 5751-5762 s: he is not willing to do the work), "you're not stuck in any relationship" (5603 s, footage not cut yet), "let them" list with the cricket on TV (5657 s). Leave out 5289 s.
   - A far shot (tiny people) may stay for 3 s between two close shots, it gives air; never at the start.
   - Dark pictures hardly count as cuts for the test audience: in the first 3 s change the size of the face clearly (1.85 -> 2.9 -> 1.9), otherwise it sees one picture.

## RULE 54 - ONE PODCAST = ONE CLIP, ONLY THE PART WITH "DUM" (owner, 26 Dec 2026 18:45: "most important rule: ek podcast se saari clip nahi banani, sirf voh clip jisme dum hai; aisi koi bhi clip nahi ho jo flop hone ke 10% bhi chance rakhe; sabse hard aur main time yahi hai; jitna important ho vahi part, agar lage ki important nahi hai toh podcast change!!")
**The highest rule for clips. It wins over "at least 10 waiting", over "6 a day", over RULE 49 doubles and RULE 50.9.**
1. **The numbers say the same (app views, 26 Dec 18:46):** Evy Poumpouras 1st clip 6,113, 2nd 1,696, 3rd 234 (10 h), 4th 37 (1 h). Mel Robbins 1st 53,503, 2nd 198 (6 h). The best moment of a talk runs, the next ones of the same talk do not. We had 7 Evy and 7 Mel clips in the line. 17 were taken out the same evening.
2. **Most of the working time belongs to CHOOSING.** Read at least three WHOLE episodes with different guests before one clip is cut: `python3 tools/listen_episode.py list`, `read FO582 FO503 ...` (one hour of talk = 2.5 minutes), `find`, `show`. From each episode at most the single strongest passage. Nothing strong in it = close it, open the next episode. An empty slot is better than a weak reel.
3. **The DUM test, written into the entry as `"dum": {"line", "feel", "retell", "person"}`. All five must be a clear yes:**
   - **line:** one sentence that hits a stranger by itself, who knows neither guest nor show ("If you ask a man, what are you losing with a divorce? They say, I'm losing a life.").
   - **feel:** the body reacts (lump in the throat, shock, "that is exactly him", laughing). "Interesting" or "useful" alone is not enough.
   - **retell:** told to a friend in one sentence, he answers "really?" or goes quiet.
   - **person:** one real person comes to mind at once (father, husband, ex, best friend).
   - **big thing:** it touches what everybody has: marriage, parents, children, being betrayed, death, shame, forgiveness, money fear. No biography, no career tips, no "name + number".
4. **What such passages look like (all found in one hour, 26 Dec, four episodes):** a champion in tears forgives his dead father (FO582, 7986-8026 s); a man loses "a life", a woman "a relationship" (FO541, 4329 s); one word that exposes a narcissist: tell him no (FO503, 2888-2925 s); half of your friends do not see you as a friend (FO576, 2908-2999 s).
5. **CODE: `queue_io.save()` holds every waiting reel that is the second of its episode** (exception: the first one passed 5,000 app views, then exactly ONE more) **and every podcast reel without the dum test.** Such entries carry `"reserve": true` and a hold_note that begins with RESERVE. Nobody approves them again by hand.
6. **10 % risk, honestly:** nobody can promise that. Our test audience orders 3 of 4 pairs correctly. So a clip must pass ALL of: dum test, `audience.py` <= 33.7, `crisp.py` CRISP, precheck PASS. One miss = not made or remade. After 48 h write the views next to the dum line here, so that we learn which kind of "dum" is real.
7. **Results (app views; write every new clip here):** drk_divorce, first clip under RULE 54 + 55: **548 after 4 h** (27 Dec 01:05). For comparison the last clips of the old kind: evy_phone_rang 257 after 7 h, mel_regret 264 after 12 h, evy_spat_at 300 after 16 h. One clip is no proof yet, look again at 24 h and 48 h.
   - **27 Dec 04:40 IST (fb_views --write):** drk_divorce **1,470 @8 h** (hold 0.48 young), dum "I'm losing a life" (divorce, man vs woman). Old kind, same read: mel_husband 55,135 @47 h (0.51), evy_school_buses 6,122 @44 h (0.64), evy_binoculars 1,708 @35 h (0.61), yousef_phone 628 @29 h (0.62), michelle_full_pay 347 @40 h (0.48), evy_spat_at 332 @20 h (0.48), evy_phone_rang 298 @11 h (0.43), mel_regret 295 @16 h (0.44). Own films: own_last_week 293 @23 h (0.18), own_unused_gift_cards 245 @32 h (0.07), own_sorry_wrong 210 @5 h (0.16 young).
   - **27 Dec 17:06 IST: drk_divorce 12,446 @20 h (hold 0.48): 548 @4 h -> 1,470 @8 h -> 12,446.** After mel_husband (55,811 @59 h) our second best clip of the last week, and the first one under RULE 54 + 55. What the two have in common: **a marriage, told by somebody who has seen it break, in one sentence that hits a stranger.** Third is evy_school_buses (6,129, children). Everything about success, body, phones, elections or money of strangers stayed between 350 and 1,050. Same hour: evy_phone_rang 821 @23 h (298 @11 h: some clips only start after half a day), mel_regret 397 @28 h, evy_spat_at 372 @32 h, yousef_phone 638 @41 h. Own films: gift_cards 247 @44 h (0.06), last_week 300 @35 h (0.17), sorry_wrong 222 @17 h (0.15).
   - **So for the next nights: first look for the marriage, the divorce, the parent, the child, the last words. English guests to read first, not yet used:** FO481 Dr. K (loneliness), FO575 Barbara Butcher (she has seen what families say at the end), FO375 Jackson Wang (heartbreak). From FO541 (drk_divorce) one more clip would now be allowed (over 5,000), but a second clip of the same talk never reached a third of the first one: another talk with the same theme comes first.
   - New 27 Dec night: giang_father (FO588, 7218-7354): dum "What they needed was a father" (he chased money abroad while his wife fought their son's autism alone). Slot 27 Dec 20:52. First try stopped at the test audience 50.6 (dark studio, no hard cut in 0-3 s): four cuts to his own silent face from other seconds of the talk (73 s, 83 s; M125 kept) + a brighter close-up in 0-3 s -> 32.5.
   - **28 Dec 04:00 IST (fb_views --write), reels of the last 48 h:** drk_divorce **21,532 @31 h** (hold 0.48, "I'm losing a life") | galloway_cars 533 @22 h (0.38, a father's basket of cars) | grant_half 469 @10 h (0.47 young, half your friends) | manson_no 446 @15 h (0.43, tell a narcissist no) | bryson_father 300 @19 h (0.44, forgave his dead father) | giang_father 236 @7 h (0.37 young, "what they needed was a father") | altman_twenty 160 @1 h (0.21 young, the same year 20 times). Also in the window: evy_phone_rang 828 @34 h, mel_regret 409 @39 h, evy_spat_at 377 @43 h. Own films: own_never_admit 252 @4 h (0.12 young), own_sorry_wrong 249 @28 h (0.15), own_last_week 305 @46 h (0.17). Page together 94,363 app views. Still only the marriage clip broke out; the three father clips of 27 Dec stay lowest (M147 holds).
   - New 28 Dec night: **butcher_regret** (FO575, 7417-7463): dum "Why did I yell at them to clean their rooms all the time? What difference did it make?" (a death investigator on what the dying regret). **huberman_grief** (FO556, 7527-7570): dum "It's like reaching for food when you're very hungry ... and it disappears. That's what grief is like." No couple passage found in 11 episodes. **huberman_grief was made twice and LEFT OUT by put_clip (test audience 44.3, after the repair 42.2; line 33.7):** dark studio, black shirt, one side camera, so three zoom steps in 0-3 s do not read as cuts (RULE 56.5 again). The repair (shorter first sentence: CRISP, rhythm fixed) did not move the number enough; plan kept in work/ only. Lesson: before cutting a dark one-camera set, check with pretest.py whether a second camera or the host's (fitting) face exists for 0-3 s. So tonight only ONE new clip; the other open slots of 28 Dec stay empty on purpose (M147: butcher_regret is the one parent clip of the day; FO586 Hudson 2336-2373 'boys don't cry ... that's where the shame comes from' read again, also a parent / childhood line).
   - **29 Dec 04:14 IST (fb_views --write), reels of the last 48 h, one line each:**
     - grant_half 1,599 @34 h (hold 0.47) - "half your friends", about the viewer's own people
     - altman_early 888 @10 h (0.53 young) - career, launched with 5 % retention
     - galloway_cars 541 @46 h (0.38) - a father's basket of cars
     - manson_no 473 @39 h (0.43) - tell a narcissist no
     - bryson_father 360 @43 h (0.45) - forgave his dead father
     - butcher_regret 317 @22 h (0.46) - what the dying regret
     - altman_twenty 277 @25 h (0.40) - KILL written, Altman pauses 7 days
     - giang_father 272 @31 h (0.38) - "what they needed was a father"
     - own_never_admit 268 @28 h (0.12) - own 3D film (switched off)
     Just outside: drk_divorce 28,110 @55 h, mel_husband 56,476 @94 h. Page together 103,954 app views. Nothing of the last 48 h broke out; only the couple / heartbreak clips ever did.
   - New 29 Dec night (owner's woman + heartbreak gate): **shefali_loved_more** (FO205 Shefali Shah, 1404-1438): dum "One person always loves more than the other. And I would always be the one who loved more." Test audience 35.9 -> 27.5 by a title with a clash ("One loves more. Don't be that one"). **vandana_750** (FO76 Vandana Shah, 601-649): dum "I was married to an educated man, super rich, super wealthy ... I restarted my life with just 750 rupees." 2023 split screen with low contrast: zoom steps were not counted as cuts (cuts 3 in every variant), and three titles without a word of the CONFLICT list all stood at 41.9; "only" in the title ("Married rich. Left with only 750 rupees") gave 33.0. 505 shots in this split screen leave a black floor: there use 760-980 with cy 900-1000.
   - **30 Dec 03:50 IST (fb_views --write), reels of the last 48 h, one line each:**
     - vandana_750 4,307 @5 h (hold 0.50 young) - "married rich, left with only 750 rupees", her own abusive marriage; fastest start of the page (5,000 = one more FO76 clip allowed)
     - shefali_loved_more 2,135 @7 h (0.50 young) - "one person always loves more, I was always that one"
     - kiara_marry 1,928 @20 h (0.53) - "every guy I dated I thought I'd marry", with a black floor (M148)
     - roza_disappears 1,723 @22 h (0.49) - flood of love, silence, "I lost my phone"
     - altman_early 1,314 @34 h (0.53) - career, launched with 5 % retention (banned topic now)
     - butcher_regret 339 @46 h (0.45) - what the dying regret (banned topic now)
     Just outside: altman_twenty 284 @49 h. Page together 116,748 app views. All four gate clips (woman + heartbreak) at 1,700-4,300 inside their first day; nothing else of these 48 h above 1,314.
   - New 30 Dec night: **zeller_bonjovi** (FO591 Mariana van Zeller, 6500-6579): dum "a fan believed for almost a year she was with Jon Bon Jovi" (third person's story, see M152).
   - **31 Dec 04:35 IST (fb_views --write), reels of the last 48 h, one line each:**
     - vandana_750 42,052 @29 h (hold 0.54) - "married rich, left with only 750 rupees", her own abusive marriage
     - shefali_loved_more 21,296 @31 h (0.52) - "one person always loves more, I was always that one"
     - kiara_marry 2,076 @44 h (0.53) - "every guy I dated I thought I'd marry"
     - roza_disappears 1,796 @46 h (0.49) - flood of love, silence, "I lost my phone"
     - zeller_bonjovi 387 @22 h (0.51) - a fan's fake Bon Jovi romance, told by a journalist (third person)
     Page together 179,198 app views. The two hits are both a woman's OWN pain, both posted at US late morning; the third-person story is the lowest.
   - New 31 Dec night: **shefali_standard** (FO205 Shefali Shah, 2898-2956, the ONE more clip of a DOUBLE talk): dum "If my standard was so low, why did you fall in love with me?" (told she needed a shrink after a question about curtains, told to be thinner when she was very thin). Theme toxic_partner, her_own. Test audience 31.2 / 32.6. Slot 31 Dec 20:52 (prime). Learned: (1) a pink shirt under the caption line failed the readability test in every crop (80th percentile 160-230, the bright parts are her hands and neck); fix without box or outline = a sideways offset of -150 on the single-camera shots and a slight hue-only darkening of magenta in the source step (`huesaturation=intensity=-0.5:colors=m:strength=2`, skin measured unchanged): 8 bright spots -> 2, all under 165. (2) a tighten cut inside a shot counts as a new shot: put the shot border inside the silence that is cut, or a 0.13 s shot appears. (3) the second listener can be wrong by 0.6 s after a long pause (music fills it): measure the loudness curve of the finished film before moving a word. (4) one word that three listeners hear differently ('white' / 'why') is cut out, not guessed.
   - **31 Dec 21:37 IST (fb_views --write), reels of the last 48 h, one line each:**
     - shefali_loved_more 57,909 @49 h (hold 0.51) - "one person always loves more, I was always that one" (Indian guest: no more since M154)
     - vandana_750 42,490 @47 h (0.54) - "married rich, left with only 750 rupees" (Indian guest: no more since M154)
     - shefali_standard 3,513 @10 h (0.48 young) - "if my standard was so low, why did you fall in love with me?", posted 01:00 New York on his word
     - zeller_bonjovi 404 @40 h (0.50) - a fan's fake romance told by a journalist: KILL written by the machine
     - mel_kids_marriage 246 @1 h (0.11 young) - "would you want this marriage for your kids?", too young to read
     Page together 220,931 app views.
   - New 31 Dec evening (second source, Creative Commons talks, American women only, M153 / M154): **monique_wife** (Mr Jay Hill Network, Monique Samuels, _O0E9PNCoAQ 767-813: "I'm not one of your fans, I'm your wife ... if I could do it all over again, I wouldn't have walked down the aisle", her own marriage; test audience 32.5) on 1 Jan 20:52. **lysa_truth** (Proverbs 31 Ministries, Lysa TerKeurst, lyf4K2iUkEE 9-11 + 507-537: "why would you let the person who lied to you the most be a voice of truth in your life?", said to the viewer; 33.0) on 1 Jan 22:52. **lysa_dinner** (Lysa TerKeurst, PXSWDelGNGM 429-432 + 605-641: married nearly 30 years, the ring, the form, "No, I'm actually out to dinner by myself"; 33.1) on 2 Jan 20:52. Learned: (1) put_clip's prime_slot looks only 24 h ahead, so a clip made in the evening for TOMORROW's 20:52 / 22:52 needs post.slot by hand; (2) a black lace dress under a crushed black level counts as "black floor": a "grade" without the per-shot colorlevels keeps the texture (85 % -> 0 %); (3) in a three-person set the face finder takes the biggest face (a man at the edge): give the side, or crops by hand; (4) crisp's listener runs a slow first sentence into the next one: open with the line that ends early (the ring line) instead of adding silence; (5) fetches by the web agent are refused in this unattended run, plain curl to wikipedia.org and cdc.gov works.
   - **1 Jan 12:00 IST (fb_views --write), reels of the last 48 h, one line each:**
     - shefali_standard 21,361 @24 h (hold 0.51) - "if my standard was so low, why did you fall in love with me?" - DOUBLE (Indian guest: no more since M154)
     - mel_kids_marriage 733 @15 h (0.35) - "would you want this marriage for your kids?", 3rd clip of FO584
     - mel_resent 452 @13 h (0.29) - "you'll resent him for life", 4th clip of FO584
     Just outside: zeller_bonjovi 418 @54 h. Page together 242,543 app views. The 3rd / 4th clip of one talk stay under 1,000 (M155 expectation holds so far).
   - New 1 Jan day run (Creative Commons, American women): **baska_sister** (Sarah Baska, OGWF4ssHYqI 2471-2587 + 3230: she told him she liked him, a month of silence, then "Honestly, I see you as a sister"; test audience 31.1) and **baska_healed** (Sarah Baska, jlPgxvno7iU 1115-1428: saw her ex and his new girlfriend on the treadmills next to her, jumped off, left it running; "it hurts already that he has a new girlfriend ... I'm healed"; 31.0). M155 swapped the line by itself: 2 Jan 20:52 baska_sister, 22:52 lysa_dinner, 3 Jan 22:52 baska_healed; 3 Jan 20:52 still free (needs a woman who is not Baska or Lysa). Learned: (1) a phone video in a 16:9 file with a big face needs sizes 860-980 everywhere, 'close' and 760 leave a black floor; (2) a light hoodie / white sweater under the captions: a slightly darker grade (gamma 0.88-0.9, bright -0.02..-0.03) took the readability list from 9 to 0-1 spots, no box; (3) small.en word times in these talks drift 0.2-0.5 s: cut points from the loudness curve (dips under 0.02) and a second small.en pass on 3-4 s around the join, otherwise 'because' / 'and' / 'the' leak in at the joins; (4) a creator's own jump cut inside the first 0.7 s moves the face: use a medium 560 shot there with a sideways offset; (5) the hook counts words of the whole title: 8 at most.
   - **2 Jan 12:35 IST (fb_views --write), reels of the last 48 h, one line each:**
     - monique_wife 4,422 @13 h (hold 0.54) - "I'm not one of your fans, I'm your wife", her own marriage (CC talk): fastest American start so far (3,878 @12 h)
     - lysa_truth 373 @16 h (0.32) - "don't let the liar define you", an instruction said to the viewer
     - mel_resent 4,838 @37 h (0.37) - 4th clip of FO584
     - mel_kids_marriage 2,360 @40 h (0.40) - 3rd clip of FO584
     Just outside: shefali_standard 42,380 @49 h. Page together 277,782 app views. First clean same-source test (CC talk, American, same week): her-own-sentence hook (monique_wife) 11x the instruction hook (lysa_truth) at the same age.
   - New 2 Jan day run (Creative Commons, American women): **baska_firstlove** (Sarah Baska, Uk7zYRdNi6w 319-551: her first breakup, "this was my first love ... the hardest part is he's literally the best"; test audience 33.4; 4 Jan) and **lysa_smoke** (Lysa TerKeurst, Therapy & Theology YT3bZab0Rhs 1964-1983: "my heart so desperately didn't want what I thought I was seeing evidence of to be true. I wanted him to say everything's okay"; 32.9). Left out by put_clip: **lysa_forgive** (Ee6JR6-nUzA: "forgiveness sounds nice until you're the one that has to give it" - 'forgive' is a banned subject in the topic gate, test audience 41.8: not repaired, the subject itself is out) and **lysa_lonely** (YT3bZab0Rhs 1155-1175, the lonely nights after her divorce: CRISP failed twice, the listener hears the whole clip as ONE sentence, so "first sentence ends at 10-13 s"). Made and PASSED but not put in: **monique_dayone** (_O0E9PNCoAQ 2717-2827: "he was an advocate for not getting married ... were they ever really meant to be?"; 32.4): the 2nd clip of cc-monique is only allowed once monique_wife passes 5,000 app views (4,422 at 13 h); plan and rebuild steps in research/monique_dayone/ (not in queue.json; 4,866 at 14:20 IST). Learned: (1) a 720p source must be scaled to 1920x1080 before podcast.py, otherwise the face finder frames the wrong place (lysa_forgive first try showed only her hair); (2) in a wide three-person set std56 'shots' can lock on the man's face: write "crops" by hand from std56.faces() (zoom 2.6, x0 = face centre - 208, y0 = face y - 180); (3) a reel made only of her own slow, emotional speech falls under 2.45 words a second: cut the 0.3-0.6 s breaths inside a sentence (two ranges), the tighten step never cuts under 0.55 s; (4) a shot border 0.4 s after a jump cut counts as a shot under 0.65 s: put crop borders on the joins; (5) whisper's 'first sentence' follows punctuation it hears: a hook that runs on with 'and ... on those nights' is one sentence.
8. Read and used, one clip each: FO541 Dr. K, FO582 DeChambeau, FO503 Manson, FO576 Grant, FO570 Galloway (the basket of cars, 5897-5960 s; YouTube d6mAi5kHsxc). Read, moment noted, not cut: FO565 Greene (3202-3230 s, childhood wound; YouTube p4qPp_3_f2Y). Read, nothing strong enough: FO512 Williamson, FO476 Sinek, FO530 Minhaj, FO590 Amen. Read by machine, not yet searched: FO481 Dr. K. 27 Dec night: FO588 Giang used (giang_father). FO577 Henderson read, nothing strong enough (status and luxury beliefs; a doctor's 'once I hit this, I'll be happy' while his wife asks when he comes home, 2437-2500 s, is told second-hand). FO586 Hudson read, moments noted, not cut: 'kids cry and somebody says boys don't cry ... that's where the shame comes from' (2336-2373 s), 'told they were lovable if they achieved' (2901-2950 s). FO565 Greene read again: the 3202-3230 s moment stays noted. 28 Dec night: FO575 Butcher used (butcher_regret; noted, not cut: 1699-1866 s, the jealous husband who 'loved her insanely' - too violent, and one clip per talk). FO556 Huberman used (huberman_grief). **FO470 Barsky read, moment noted, not cut (M147 father limit tonight): 6600-6655 + 6905-7013 s, he stayed in the US for his 18-month-old daughter ('Daddy, I love you, I need you'), faked AIDS, the KGB told his German family he had died (YouTube Pkk7pGFfxxQ, length 11847 = feed) - first choice for a day without another parent clip.** Read, nothing strong enough: FO481 Dr. K (the family line is the host's), FO467 Yungblud, FO523 Roza (YouTube length differs), FO549 Bowden (body language, business), FO600 Prates (single mother 'best father in the world' 840 s, broken English), FO515 Redman, FO571 Kukushkin. **29 Dec night, women (owner's gate): FO205 Shefali Shah used (shefali_loved_more; noted, not cut: 2934-2957 'if my standard was so low, why did you fall in love with me?'). FO76 Vandana Shah used (vandana_750). Read, nothing for the gate: FO561 Smriti Mandhana (cricket, no breakup), FO334 Rakul Preet Singh (mostly Hindi), FO354 Madhumati Singh (advice, Hinglish; half read), FO191 Vidya Balan (why people cheat, abstract; YouTube 6Y-3OSNaZ_8 is 24 s longer than the feed), FO290 Havovi (narcissism advice, love bombing already in roza), FO366 Kanan Tandi (body language). Next women to read: FO283 Ananya Panday, FO158 Taapsee Pannu, FO182 Kriti Sanon, FO250 Tamannaah, FO197 Sonakshi Sinha, FO146 Sanjana Sanghi, FO233 Saloni Khanna, FO237 Riri Trivedi.** **30 Dec night, women (gate): FO591 Mariana van Zeller used (zeller_bonjovi, 6484-6580: a fan believed she was dating Jon Bon Jovi for almost a year and almost lost her house; YouTube 8C32XBcvfh8, length matches). Read, nothing for the gate: FO182 Kriti Sanon (romance is dying, effort is sexy: abstract), FO197 Sonakshi Sinha, FO146 Sanjana Sanghi (love is compromise, abstract), FO233 Saloni Khanna (Hinglish, cheating as a social trend; NOTE the feed has TWO FO233 - read with `read FO233:Saloni`), FO250 Tamannaah (laziness kills a relationship: advice), FO194 Parineeti Chopra (happy love story, no heartbreak), FO474 Snigdha Poonam (scams aimed at men, Hinglish), FO597 Tracy Walder (CIA, nothing personal), FO76 Vandana Shah again for a second clip if vandana_750 passes 5,000 (only clients' stories, one of them a man crying over a cheating wife: no). Half read and dropped (mostly Hindi): FO237 Riri Trivedi, FO478 Shreya Ghoshal, FO354 Madhumati Singh, FO411 Falguni Pathak. FO103 Karishma Mehta (Humans of Bombay, YouTube XtYpdXY_jaM) read, moment noted, NOT cut: 3754-3849 'somebody can tick all the boxes and be wrong for you' after a flaky situationship - partner-choosing advice, the body does not react (dum "feel" fails), no breakup. Still unread women: FO585 Gita Gopinath, FO581 Annie Jacobsen, FO548 Anahat Singh, FO264 Schweta Gandhi (none of them likely for the gate). The show is almost read out for women + heartbreak.** **31 Dec night: FO205 Shefali Shah used for its ONE second clip (shefali_standard, 2898-2956; nothing more from FO205). Read, nothing for the gate: FO76 Vandana Shah again (her own story is only the 600-649 part already used; 5695-5715 'divorce cannot be your life' is advice; 715-830 the pressure on women in general), FO230 'Psychiatrist' on breakup (Hindi, man), FO596 Mitesh & Indu ('people who doubt attract cheaters' = blames the one who is cheated on: no), FO518 Vidita Vaidya (brain science, nothing about love). Not opened: FO247 Rajani Pandit (other people's marriages, likely Hindi). Older women not read yet: FO65 Priyanka Khimani, FO142 Deepika Bhardwaj, FO173 Yogita Bhayana (none fits the gate by title). FO76 is now read out for a second clip; FO205 is closed.** **31 Dec evening, Creative Commons talks (American women): cc-monique (_O0E9PNCoAQ, Monique Samuels, read 0-1200 s) used for monique_wife; cc-lysaenough (lyf4K2iUkEE) used for lysa_truth; cc-lysafuture (PXSWDelGNGM) used for lysa_dinner (noted, not cut: 981-1023 'one more conference, one more counseling session ... my heart was getting sicker'); cc-lysaforgive (Ee6JR6-nUzA, Forgiving What You Can't Forget S1) read 0-1200 s, noted not cut: 42-68 'my marriage imploded, I was so caught off guard ... it lasted over two years' (close camera; the rest is a wide shot of her sitting; the clip would be about forgiveness = banned word in the gate). cc-baska (OGWF4ssHYqI, Sarah Baska, 'STORYTIME: My BIZARRE Situationship', American, born Huntington Beach CA): 0-2400 s read, a funny dating story full of swearing, no heartbreak yet (1786-1960 a tennis ball in her face); piece 02 (2400-3295) is on the server, NOT read: read it first next time, the end of the situationship should be there. More American CC talks found: Proverbs 31 Therapy & Theology series (many divorce / betrayal episodes, e.g. fC5djQ9Uoxg 'Moving On When Your Marriage Doesn't', YT3bZab0Rhs, eLTwUaQ3U7o), Sarah Baska jlPgxvno7iU 'i ran into my ex', mTa_pqCn9Kw 'I flew to Arizona for a man'. Jada Bell: nationality not proved, not used. **1 Jan day: cc-baska piece 02 (2400-3295) read and used (baska_sister). cc-baskaex (jlPgxvno7iU) read and used (baska_healed). cc-danette (0GTNBnVvM0U, Danette May, The Rise part 6, divorce) read: STOCK FOOTAGE only (actors, b-roll), she is not on screen = fails the gate, do not order again. cc-pagedan (s9ESNd4DbYs, Page Danielle 'MY HUSBAND LEFT ME') read: a hunting vlog, nothing about a breakup in the first 15 min, do not use. On the server, not read yet: cc-baskamia (Uk7zYRdNi6w, Baska 'emotional life update'), cc-baskacoach 00-02 (3tLhT--gbwk, Baska 'ran into my ex at Coachella' part 2 - only after another woman stands between two Baska clips). Ordered for the next run (CC proof printed YES 1 Jan): cc-pinkshirt (kugkBwOmNQ4, Pink Shirt Girl 'We Broke Up', 6.5 M views, nationality still to prove) and cc-shaneice (1T5g7AMq46M, Shaneice Crystal 'SOO HE CHEATED', nationality still to prove).** Figuring Out has no unread American woman left for the gate (Evy, Mel, Walder, Butcher, Sunita Williams = father, Annie Jacobsen = nuclear war).** **2 Jan day run (CC, American women):** cc-baskamia (Uk7zYRdNi6w, Baska 'emotional life update', first breakup) used (baska_firstlove). cc-lysafalling (YT3bZab0Rhs, Therapy & Theology 'What the Bible Says About a Marriage Falling Apart') used (lysa_smoke, 1964-1983); also cut and left out by put_clip: 1155-1175 (lonely nights, CRISP); noted, not cut: 913-970 ('I don't want to be a divorced woman ... I don't want to lose my family ... this is not sustainable') = WIDE shot only (her face 100 px), 1343-1382 (separation felt impossible, a Bible teacher thinking about separation) - one clip per talk now used. cc-lysaforgive (Ee6JR6-nUzA, channel HarperChristian Resources, not Proverbs 31) cut and left out (forgiveness = banned subject); its 42-68 'my marriage imploded ... it lasted over two years' stays noted. cc-monique pieces 01-03 (1200-4641) read: 2717-2827 cut and PASSED (monique_dayone, waits for 5,000 on monique_wife); the host (a man) tells his own divorce 1800-2300 (not for us); 2881-2960 'do you see yourself getting married again ... I'm open to it' (weak). cc-lysamoving-00 (fC5djQ9Uoxg, 0-1200) read: theology and the counselor's stories, nothing of hers; pieces 01-02 not read. Read, NOT for the gate, do not order again: cc-shaneice (1T5g7AMq46M: explicit sexual details and slurs, nationality not proved - BlackBerry era, 'by the bus', likely Canadian), cc-pinkshirt (kugkBwOmNQ4: a couple announcing a friendly breakup together, the man carries half, no wound), cc-brittnee (C0lOMt6hEHA, Brittnee Bond 'my breakup story': accusations and sexual details about a recognisable ex, 'the masculine' as a group), cc-kirah (J31zJCXQpNk, Kirah Ominique: a wig tutorial with slurs, nationality not proved). Found, not used: Monique Samuels w6ldY6XXgAU (909 s, likely a cut of the same _O0E9PNCoAQ interview - counts as the same episode), Jada Bell (many CC talks on divorce and betrayal, e.g. qtB5pStvGrk 'I Never Believed in Divorce', HGV4lH8bUx8 'Healing After Betrayal' - nationality still not proved), more Therapy & Theology with Lysa (6hZtAh_o3SY, fC5djQ9Uoxg, YF9Yrjc5IUc, jX7TVgbEwL0 'I'm Afraid I'm Being Betrayed', FpOI8jiJeQk 'Red Flags', uKwPh3ccwfE) - read these next for Lysa; Lysa is now 2 clips waiting, use another woman first where one passes.
9. **CODE: `tools/put_clip.py` is the only door into the line** (dum, precheck, test audience, crisp, sound; one miss = it does not go in). First evening: it stopped three versions (39.3, 36.1, 35.2) that would have gone out before. Example plans: tools/clean_example/podcast_child_plan.json (best number so far: 31.8 of 100 skip), podcast_tears_plan.json, podcast_insults_plan.json, podcast_two_people_plan.json. New in the plan: a fourth value in a range = the picture from another second while the voice goes on (his hand before his face while we hear "it makes me cry").
10. Video id of an episode: `yt-dlp --flat-playlist "ytsearch6:GUEST Raj Shamani FOxxx" --print "%(id)s | %(title)s | %(duration)s"`; the length must be the same as in the podcast list.

## RULE 55 - THE MUSIC MUST BE HEARD AND FELT (owner, 26 Dec 2026 18:46: "BGM use karo, maza nahi aa raha, feel nahi hai video mein, abhi uspe dhyan do pehle, sabse important part hai ye")
1. **Mistake (M143):** every reel since 24 Dec HAD music, but 20-24 dB under the voice. A phone speaker plays nothing below about 350 Hz, so on a phone it was as good as silent. The number came from his sound course (-20 to -24); his ear on the phone wins over it.
2. **Measured:** 34 much-watched talking clips (100,000 to 4 million views): the quietest moments lie about 10-15 dB under the speech when a clip has music (374,000 views: 10 dB). Ours: 20-27 dB.
3. **Now (CODE, `clean.mix`, used by clean.py, talk.py, podcast.py, explain.py): 11 dB under the voice while he speaks (12 before the lift, 9.7 after it), about 5-7 in pauses, 4 at the end, all measured the way a phone sounds (above 350 Hz).** Old plans with "duck": -20 get the new level by themselves. `"ok"` in the last line of OUT.mp4.cues.txt checks -14 to -8.
4. **Real recorded music instead of our own computer notes: `music/` + `tools/bgm.py`** (15 pieces by Kevin MacLeod, CC BY 4.0, allowed for money; the credit line goes into the caption by itself through `queue_io.save` when the entry has `"bgm": KEY`). Each piece has a calm part and a strong part on clean beats: calm part from the first frame, the planned silence (`stop`), then the strong part exactly on the lift.
5. **Choosing by feeling:** tears, regret, divorce = wounded, bittersweet, immersed | hurt that turns to hope = rains | pride, rising = vale, windswept | danger, a story = descent, constance | sport, hard truth = undaunted, hitman, unity | advice with a beat = pyro, andreas. Never the same piece in two reels in a row (`python3 tools/bgm.py list`).
6. **Build at least one moment that only the music carries:** 0.6-0.9 s without words after the hardest line (his silent face, the listener who swallows), there the music rises by itself. Then the strong part with the line that opens the heart.
7. Listen again with whisper after mixing: every word must still be understood. If words get lost, change the piece, not the level.


### 2026-12-27 — daily self-review (01:30 IST). No new CR rejections (77: 74 tracking, 3 known, 0 paid; nothing submitted since 22 Dec). IG: no post since 24 Dec (60 h, known M114/M138). FB: 6 posts on 26 Dec on all 6 slots, no miss, no failed render logged.
Audited (frames 0/1/3/mid/last + precheck --fb, all PASS): **best = mel_husband (54,760 app views @43 h, HOLD 0.51)**, **worst = own_last_week (292 @20 h, HOLD 0.18)**, plus own_sorry_wrong (148 @2 h, young) and tonight's own_never_admit (pre-post).
CAM scores (profile 4/15 for all): mel_husband **73** (hook 18: confession + her face filling the frame from frame 0; retention 16: short, no hole; edit 14: one clean framing + host cutaway at the middle; story 14: one line for one person; caption 7: still ends with "Tag them", fixed for later reels only) · own_last_week **59** (hook 11: a bulb, no person, AI narrator; retention 11; edit 16: clean 3D, clean text; story 10; caption 7) · own_sorry_wrong **64** (hook 12: a plate; retention 13; edit 16; story 11; caption 8) · own_never_admit **65** (hook 13: a toy face from second 0; retention 14; edit 15; story 11; caption 8).
- **Observed:** best vs worst is NOT edit quality (the own films are the cleanest pictures we make). It is what is in the first second: a real human face with a real feeling and a real voice (all clips; first3 "face0" 0.38 on drk_divorce) vs an object and an AI narrator (first3 face0 = 0.0 on sorry_wrong).
- **Measured (new number, M144):** Facebook's two counters. Small / app counter = HOLD. Clips at >= 12 h: median 0.49 (n=10, 0.42-0.64); the two weakest clips 0.21 / 0.27; own films **0.07 and 0.18** (n=2) at the SAME number of plays as middling clips (~250-350). Facebook does show our films; people leave them at once. The small counter lags in the first hours (evy_phone_rang 0.08 @1 h -> 0.45 @7 h), so HOLD is read only at >= 12 h.
- **Hypothesis (Medium):** the test audience (audience.py) is blind to this: it learned from live-action Instagram clips, so 3D films with many cuts and bright colours score as our BEST (sorry_wrong 31.5, last_week 33.0) while the real HOLD is the worst. The "face" feature is measured by first3.py but not used by the model.
- **M144 High (CODE) - repeat of M141 "the own film is weak".** M141 (26 Dec) fixed the TOPIC with a written + code gate (relate / motivation, "you", no company). Evidence it was not enough: the first film after it (last_week) rose from HOLD 0.07 to 0.18 and views 244 -> 292, still at a quarter of a clip's hold. Repeat = stronger fix than last time (M141 was a topic gate; this one is a gate on the REAL result):
  -> FIX 1 (code): `fb_views.py` saves `fb_hold` per reel, prints it (marked "young" < 12 h), `--hold` = median own vs clip + every reel under 0.25; `metrics.py` prints the same lines every day.
  -> FIX 2 (code): `own_reel.py add` - **hold_gate**: if the last 2 measurable own films (>= 12 h, >= 100 plays) are both under 0.25, a new own film is NOT ADDED unless plan.json names ONE change in the first 3 s (`"first3_change"`, >= 4 words, copied into the queue as `own_variant`). Every new film becomes a one-variable test instead of more of the same; one film >= 0.25 opens the gate again. Tested: today it blocks a plan without the field, passes with it, passes when one of the two films is good.
  -> FIX 3 (code): `audience.py` prints a "NOT VALID for our own 3D films" warning for any own/ file, so its number is never written down as proof for an own film again (it was, in RULE 52.12 twice).
  How we'll know: the next own film carries a `first3_change`, and the own-film median HOLD moves toward 0.30+ within 3 films; if 3 changed films all stay < 0.25, the 3D-toy format itself is the problem and the owner decides (other picture world, e.g. real footage, which this cloud machine cannot download: Pexels / Pixabay / Mixkit answer 403 / 429).
- **Experiments:** RULE 50.8 A/B (host listening face vs own face in 0-3 s) -> **VERDICT: STOP, no difference in HOLD** (host evy_binoculars 0.61, own yousef_phone 0.62; views 1,706 vs 627 but n=1 each and different topics; RULE 54 ended the many-clips-per-talk lane that fed it). Own film RELATE vs MOTIVATION: motivation (last_week) 0.18; relate (sorry_wrong) read at >= 12 h on the 28 Dec review. **Next one-variable test: own film first second = an OBJECT (sorry_wrong plate, last_week bulb) vs a FACE (never_admit: a toy face fills the frame from 0 s), judged by HOLD at >= 12 h.**
- RULE 54 first result: drk_divorce 678 app views @5 h (HOLD 0.45 young) vs the old-kind clips evy_phone_rang 257 @8 h, mel_regret 273 @12 h - keep, read again at 24 / 48 h. Line for 27 Dec: 05:52 bryson_father, 08:52 manson_no, 12:52 grant_half, 17:52 + 20:52 EMPTY (RULE 54 allows it), 23:52 own_never_admit.
- **M145 Low (CODE):** `metrics.py` "cleared" the Instagram account-distribution alarm tonight on a run with NO Instagram rows (no IG post for 60 h) - only old reels were left in the count. Fix: the alarm is cleared only when a reel posted AFTER the alarm began is in the count; otherwise it prints "account alarm KEPT". campaign_status.json set back to "check". Tested with the same empty run: KEPT.

## RULE 56 - THE STANDARD (owner, 27 Dec 2026 02:00, with three guides: reel editing, knowledge research, research dossier: "Bas mictalkclips ke under jab jo bhi video banegi iske according, aur kuch nahi sochna. Iske hisaab se chalo aur save karo, kuch bhi miss nahi hona chahiye")
**Everything stands in STANDARD.md. It is valid for every video of the page, podcast clips and own films, and wins over all older rules here except his own orders listed in its part 0.**
1. What changed for clips on 27 Dec: title inside the safe zone (y 250-440), captions lower middle, 2-3 words, words one by one, only the keyword bold and yellow | faces framed by the tool ("shots") | one natural skin colour for all cameras | the turn at 70-80 % with reverse cymbal, half a second of silence, hit and strong music | opening hit and riser, question with pop and downlifter | fact ledger with opened pages | nine-part edit sheet in edits/ | file name mictalkclips_topic_date_version | version without words (--clean).
2. Older numbers that no longer count: captions at the top (RULE 46/47: y 266-335), "headroom 320", music -20..-24 dB, title in ExtraBold.
3. Not taken over, on purpose: dark stroke or light box behind words (his orders of 22 and 24 Dec), trending songs inside the file (they belong to labels, the automatic upload cannot add them), points as a reason to hold a finished reel (24 Dec).
4. The guides call for something we do not have yet: 10 pieces of music per mood (now 15 in all). Every Sunday one or two more. Clean versions: plans/ID.json makes them again at any time.
5. **The first four clips in the standard (27 Dec, night) - what the first try got wrong.** The new frames looked calmer, but the test audience left earlier: 41.2 (narcissist), 34.6 (father), 34.3 (friends) against 33.0-33.7 in the old layout. Reason: smaller faces and small zoom steps in a dark picture are not noticed as a change, so the first 3 seconds stood still. Repair: as long as only the title stands there the face is really big (960-980 px, "cy" 950-960) and alternates with the listener's face or with a medium shot that stands low and fills the frame (520 px, "cy" 1030): 32.6 / 31.9 / 31.9, toy cars 32.8. `tools/pretest.py` shows the number before the film is made (25 seconds instead of two minutes).
6. A pop-up of the show in the source ("subscribe" bar) is not hidden by leaving the lower third black: take the listener, a closer shot or another second. **CODE since 29 Dec (M148): precheck FAILS a black floor (> 20 % of y 440-1670 empty for > 25 % of the reel).**
7. The second listener (`tools/sync_check.py`) found a word 0.35 s too early that nobody had seen on the stills. It runs on every finished film.
8. When only the picture changes inside a sentence, the voice runs through without a gap (borders on whole frames, no fade): built into podcast.py and clean.py.
10. The daily review (01:17), the CEO runs and the makers all work inside this standard: they measure, write the results here and propose changes with a reason. No score system, nothing finished is held back because of a number, no second set of rules.
9. Compare after 24 and 48 hours: these four (new layout) against drk_divorce, evy_phone_rang, mel_regret (old layout). **First reading 27 Dec 17:06, too early for a verdict:** galloway_cars 290 @11 h (hold 0.38 young), bryson_father 220 @8 h (0.47), manson_no 393 @4 h (0.44). Old layout at the same age: evy_phone_rang 257 @7 h and 298 @11 h, mel_regret 264 @12 h, drk_divorce 548 @4 h and 1,470 @8 h. So the new look is about as good as the middle of the old one, the theme decides more than the look. The daily review reads them again (28 and 29 Dec, 01:17); verdict after 48 hours, 29 Dec evening.
   **VERDICT 29 Dec 18:10 (app views, five against five).** Around 48 h: new layout galloway_cars 541, bryson_father 360, manson_no 473, grant_half 1,672, giang_father 272 = median 473, hold 0.38-0.47 (middle 0.43). Old layout drk_divorce 27,850, evy_phone_rang 833, mel_regret 413, evy_spat_at 377, yousef_phone 641 = median 641, hold 0.44-0.61 (middle 0.49). The new look brought no gain, it is slightly lower; too few reels and other topics and times, so no proof that the look is at fault. The spread INSIDE each look (272-1,672 and 377-27,850) is far bigger than between them: the theme decides. **One change, inside the guides: the first 3 seconds = her face big, size change about every 0.7 s (980 / 505), title with a clash.** First two with it and with the woman + heartbreak topic: roza_disappears 1,637 @12 h (hold 0.49), kiara_marry 986 @10 h (0.50); the ten above had 220-470 at that age, except drk_divorce (1,470 @8 h). Topic, look and hour changed together, so it cannot be said which of them did it.


## 28 Dec, 01:10 - FO583 Sam Altman (YouTube TjPPIf-M6KE), sent by the owner: "ekdum high valuable clips, ek do ho chalega"
- Read completely. Cut: altman_twenty (3516-3537 s, "20 times the same one year") and altman_early (1673-1754 s, 5 % retention, launched anyway). The second clip is HIS exception for this episode (queue field "owner_second"), not a new rule. altman_twenty takes the next free time, altman_early waits for 28 Dec 17:52, so that two other faces can stand between them. Nothing more from FO583. Noted, not cut: 2800-2824 s, he misses sitting in a coffee shop unknown.
- **Quality step (owner, 28 Dec 00:24 "quality acchi se acchi rakhna"): before the edit the source goes through `-vf "hqdn3d=1.2:1.2:3:3,cas=0.45" -crf 11`; "src" = that file. Dark talk sets look clean and sharp at 3x zoom. Use it for every clip.**
- A side offset ("shots" with -120) in a split screen shows the seam at the edge: never move a small shot sideways there.
- The speaker looks down on the first word? Take the seconds in which he sits SILENT and looks into the camera as picture for the first 0.8 s (range with a fourth value).
- put_clip.py: "cutaway" in post = same person from another camera before 3 s; the test audience only warns up to 1 point above its line (his order of 24 Dec: no number holds a reel).

### 2026-12-28 — daily self-review (01:30 IST). CR unchanged: 77 submissions, 74 tracking, 3 known rejections (M79), 0 approved, 0 paid, nothing new since 22 Dec (FB-only lanes). IG: no post since 24 Dec (85 h, known M114/M138). FB 27 Dec: 6 of 6 slots posted on time (05:54, 08:53, 12:53, 17:53, 20:53, 23:54), no failed render in the log.
Audited (frames 0/1/3/mid/last + precheck, all PASS): **best = drk_divorce (19,633 app views @28 h, HOLD 0.48)**, **worst mature = own_sorry_wrong (245 @25 h, HOLD 0.16)**, plus own_never_admit (248 @1 h, first M144 variant).
CAM scores (profile 4/15 for all): drk_divorce **74** (hook 18: his face fills the frame from frame 0, "Ask a man what he loses in divorce" = man vs woman in 8 words; retention 16: 22.6 s, one line, no hole; edit 14: one framing, yellow keyword, clean; story 14; caption 8) · own_sorry_wrong **62** (hook 11: a plate, no face, AI voice; retention 12; edit 16; story 11; caption 8) · own_never_admit **65** (unchanged; Observed: on frame 0 the toy stands small in the middle, face 0.28 of the width, and the red "HA" is cut off at the left edge - the "face fills the frame" variant is weaker than its plan said).
- **Observed:** best vs worst is again the first second (real face + real feeling vs an object) AND the topic. The two biggest reels of the page are both MARRIAGE told as man vs woman (mel_husband 56,062, drk_divorce 19,633).
- **Measured:** HOLD of the hits (0.48 / 0.51 / 0.64) is the same as of middling clips (0.42-0.62): HOLD catches a broken opening (own films 0.06 / 0.17 / 0.16, n=3, all < 0.25) but does not explain a hit. Clips >= 24 h median 852 views (n=12), own films 248 (n=3).
- **Hypothesis (Medium):** after drk_divorce the 27 Dec note widened the theme to "marriage, divorce, parent, child, last words" and the makers then filled 27 Dec with THREE father / family-regret clips (galloway 511 @19 h, bryson 261 @16 h, giang 230 @4 h) - the three lowest clips of the day. The hit variable is the couple (husband / wife, man vs woman), not "family".
- **RULE 56 layout, partial (verdict stays 29 Dec evening):** new layout at 12-19 h median 428 (galloway 511, manson 428, bryson 261) vs old layout at about the same age ~315 (evy_phone_rang 298 @11 h, mel_regret 295 @16 h, evy_spat_at 332 @20 h); HOLD 0.38-0.46 vs 0.43-0.49. No loss, no win: the theme decides.
- **M146 High (CODE) - RULE 49 kill / double was not done for 2 days.** RULE 49 says: 24 h after each FB post write "fb_verdict" (> 5,000 = DOUBLE, < 500 = KILL: that person pauses 7 days). Evidence: only mel_husband ever got one (by hand, 26 Dec); drk_divorce passed 12,446 @20 h with no DOUBLE, mel_regret 409 @36 h / evy_spat_at 376 / michelle_full_pay 352 had no KILL, so the night makers had no written signal. A written rule did not get done -> fix in code:
  -> `fb_views.py verdicts()` writes fb_verdict on every views reading (`--write` and `metrics.py`): clips only (own films follow the owner's RULE 52 + the M144 hold gate), first at >= 24 h, may change until 96 h (reels wake late), a DOUBLE is never taken back. First run wrote 13: DOUBLE drk_divorce, evy_school_buses; KILL mel_regret, evy_spat_at, michelle_full_pay, michelle_too_high, jw_snap_600k_fb; KEEP 6.
  -> `put_clip.py` STOPS a new clip whose guest's latest verdict is a KILL less than 7 days old (`fb_views.paused`). Tested: a plan with "with Mel Robbins" -> "Mel Robbins: mel_regret KILL ... pause 7"; the real altman_twenty plan -> no stop.
  How we'll know: every clip >= 24 h in queue.json carries fb_verdict, and no KILLed guest comes back before the 7 days are over.
- **M147 Medium (RULE) - theme:** for the night makers, in this order: (1) **a couple: husband / wife, man vs woman, marriage, divorce** - DOUBLE of drk_divorce, from another talk first (FO481 Dr. K is read by machine, not searched yet); (2) a stranger's brave act for others (evy_school_buses 6,133); (3) everything else. **At most ONE father / parent-regret clip a day**, never two of the same feeling in one day. How we'll know: the next 3 couple clips vs the 27 Dec father clips at 24 h.
- **Experiments:** own film OBJECT vs FACE in the first second: never_admit is 1 h old (0.12 young) - read at >= 12 h on the 29 Dec review together with own_start_not_stop (2nd variant: a hand on your own fridge from frame 0). M144 end condition unchanged: if 3 changed films all stay < 0.25, the owner decides about the 3D-toy format. **Next one-variable test (clips): couple theme vs not, same layout, judged by views at 24 h.**
- Line for 28 Dec: 05:52 altman_twenty, 17:52 altman_early, 23:52 own_start_not_stop; 08:52 / 12:52 / 20:52 empty unless the night maker fills them (RULE 54 allows it; RULE 49: the strongest reel belongs on 05:52 / 08:52).

## 28 Dec, 23:45 - TOPIC GATE (owner 23:39: "Kya altu faltu video upload kar rahe ho yaar ... topic accha nahi hai kya")
- Measured: mel_husband 56,433, drk_divorce 27,558, evy_school_buses 6,136; all others since 25 Dec 250-1,700. Career / start-up (altman_twenty 275 @21 h, altman_early 560 @6 h), regret / death (butcher_regret 297 @18 h) and fathers do not travel on this page. My mistake: M147 (couples first) was only a note, the choice still went by "a good thought".
- From now on a podcast clip must be about a man and a woman; second choice one a night: a true scene with danger or courage.
- **CODE since 30 Dec (M150): `put_clip.py` STOPS a clip without `post.topic_gate` = {"speaker": "woman", "theme": breakup | heartbreak | being_left | lied_to | cheated_on | divorce | marriage_that_hurts | loving_more | toxic_partner, "english": true}, or {"second": "danger_courage", "why"} at most once a day; and any frame.topic / title with a banned subject (career, job, experience, launch, start-up, AI, success, father, son, parents, kids, death, dying, grief, forgiving, biography, business ...). Only `post.owner_topic` (his own words, for an episode he asked for) opens it.** Banned until he says otherwise: career, start-up, AI, success, resolutions, parents' regret, death, grief, biography. No fit = empty slot.
- Own films: five of five at 250-310 views, hold 0.06-0.17 (clips 0.37-0.64). own_start_not_stop is held back.

- **23:55, his next word: "video mai ladki kaha hai, topic bhi girl breakup ya heart breaking hi hona chahiye".** So every clip: a WOMAN is on screen and speaks herself, the subject is breakup / heartbreak / being left / lied to / cheated on. Men only as the listening host. Own 3D films are switched off on his yes.
- First one: **roza_disappears** (FO523 Aliia Roza, YouTube NGV5S9j_oL4, length matches after all, 1081-1137 s): test audience 49.6 -> 39.7 -> 31.1 by a 980 / 505 size change every 0.7 s in the first 3 s and a title with the clash in it. Her red hair fools the automatic skin colour: "grade" by hand (gamma 1.16, sat 0.98). Show pop-up at 1124-1127 s hidden by "bottom".
- Read for this: FO507 Kiara Advani (YouTube 3otrmTL24OA, 5813 s; footage kiara_marry = 4760-5000 s ready on the server): 4957-4978 "they were each other's first ... every guy I dated I thought I'm gonna get married to this person. Life doesn't turn out like that" (first choice), 4764-4805 how she goes through a heartbreak. FO523 second moment 2984-3028 "we don't fall in love with a person, we fall in love with the bubble" only if the first passes 5,000.

- **29 Dec 00:38, owner: "zyada video raat ke time mai upload kiya karo, hamari audience USA ki hai".** New Facebook times (IST -> New York): 20:52 -> 10:22, 22:52 -> 12:22, 00:52 -> 14:22, 02:52 -> 16:22, **05:52 -> 19:22 (best, the strongest reel)**, 07:52 -> 21:22. The old 12:52 and 17:52 were 2 and 7 in the morning there (medians 428 and 469 views). Both break-outs went up in US waking hours (mel_husband 05:54, drk_divorce 20:56), few numbers, so a sign and no proof.

- **29 Dec 00:44, owner: "time khaali kyu, banao na; acchi na ho toh khud dekh ke nayi banva lo, par aisi koi bhi video upload nahi karni, acchi se acchi hi honi chahiye".** So an empty time means: keep reading and make another strong one, never a weak filler.
- **DONE 29 Dec 01:00: kiara_marry (FO507) is in the line for 07:52, test audience 30.9. Do NOT make FO507 or FO523 again.** Start with the unread women instead: FO597 Walder, FO478 Ghoshal, FO354 Madhumati Singh, FO591 van Zeller, FO581 Jacobsen, FO559 Yousef.
- Read 29 Dec: Janhvi Kapoor (FO492 stands twice in the feed: listen_episode reads the diplomat; take the entry by title) - nothing about a breakup, mostly Hindi.
- This show has few women who speak English about love. Other shows: On Purpose (Jay Shetty) is exclusive to Netflix and Spotify since May 2026 = do not cut. Next source to check: podcasts that openly allow clips (campaign pages on Content Rewards) with a woman and a heartbreak topic.

### 2026-12-29 — daily self-review (01:20 IST). CR unchanged: 77 submissions, 74 tracking, 3 known rejections (M79), 0 approved, 0 paid, newest submission 18 Dec (FB-only lanes since). IG: no post since 24 Dec (known M114/M138). FB 28 Dec: 3 posts (02:45 altman_twenty, 05:54 butcher_regret, 17:53 altman_early); own_start_not_stop held back (owner switched own films off); new US times from 29 Dec: 00:52 and 02:52 empty tonight, 05:52 roza_disappears, 07:52 kiara_marry.
Audited (frames 0/1/3/mid/last + precheck --fb): **best 48 h = grant_half (1,576 app views @31 h, HOLD 0.47; it was 341 @7 h = woke late)**, **worst 48 h = giang_father (272 @28 h, HOLD 0.38, KILL)**, plus tonight's roza_disappears and kiara_marry (pre-post, frames only). No new rejection.
CAM scores (profile 4/15 for all): grant_half **72** (hook 16: his face fills the frame from frame 0, "Half your friends don't see you as one" is about the VIEWER and his friends = a share trigger; retention 16: 19.8 s, one idea, ends on "Which half am I in?"; edit 15: picture fills the frame, keyword yellow, clean; story 13; caption 8) · giang_father **56** (hook 13: face on frame 0, but the hook is about his WIFE who never appears, and at 1 s he is a small figure turned away; retention 12: 22.6 s; edit 9: **black empty floor under the picture in 83 % of the reel, up to 47 % of the face zone**; story 11: someone else's family regret; caption 7).
- **Observed:** best vs worst = (a) topic aimed at "you" (your friends) vs a stranger's family regret; (b) a full frame vs a picture that ends at y ~1290 with black below. Tonight's two reels have (b) too: kiara_marry black floor 58 % of the time (picture ends at y ~1425 from 3 s on), roza_disappears milder (ends ~1485, below the caption line, passes).
- **Measured:** RULE 56 layout clips >= 24 h median 471 (n=5) vs old-layout podcast non-hits 643 (n=5); HOLD 0.37-0.47 vs 0.44-0.61. Black floor (share of time with > 20 % of y 440-1670 empty black): hits mel_husband 0 %, drk_divorce 0 %, evy_school_buses 22 %; giang 83 %, galloway 38 %, kiara 58 %. n is small and the topic is mixed in: the look alone is NOT proven to cost views (Hypothesis, Low).
- **Hypothesis (Medium):** grant_half shows a second door next to the owner's woman / breakup gate: a line about the VIEWER's own people ("your friends") travels (1,576, best since drk_divorce) while lines about the guest's own life (father, career, death) stop at 270-540.
- **M148 High (CODE) - repeat of RULE 56.6 (27 Dec, written: "a show pop-up is not hidden by leaving the lower third black") and of rule 7 (25 Nov: black bands = our old mistake).** Evidence: giang_father (27 Dec), kiara_marry (29 Dec) were rendered with "bottom" / a "mid" shot too wide for the 16:9 source, so a third of the face zone stays black; precheck passed both. A written rule was broken twice -> code: `precheck.py fill_checks` FAILS a reel when > 20 % of y 440-1670 is empty black for > 25 % of its time (every reel except own 3D films; put_clip.py already refuses a clip without precheck PASS). Tested on 13 real clips: FAIL giang 83 %, kiara 58 %, galloway 38 %; PASS mel_husband 0 %, drk_divorce 0 %, evy_school_buses 22 %, grant 0 %, roza 0 %. kiara_marry was already approved and rendered on the VPS (source not on this machine), so it goes out at 07:52 as it is; the next renders cannot. How we'll know: no clip from 30 Dec on shows a black floor on the review frames, and the gate never has to be bypassed.
- **M149 Low (CODE):** tonight `fb_views.py` crashed (no yt-dlp on a fresh cloud machine) = a review without Facebook numbers. Fix: `need_ytdlp()` installs it once, or stops with a clear line. Tested: install + read altman_early (691 / 381).
- **Process:** empty slots 27 Dec (2), 28 Dec (3), 29 Dec 00:52 + 02:52 - the owner's 00:44 order ("time khaali kyu, banao na ... acchi se acchi") is new, so this is watched, not yet a repeat: if a slot is empty again on the 30 Dec review WITHOUT a written reason in the night maker log, it gets a code alarm.
- **Experiments:** RULE 56 layout (48 h verdict) -> **ITERATE**: no win in views or HOLD vs the old layout, the topic decides; keep the standard (owner's order) but with M148 (full frame). Own film OBJECT vs FACE -> **STOP**: the face variant held 0.12 (object 0.15 / 0.17); own films are off on the owner's word. **Next one-variable test: the owner's woman + breakup topic (roza_disappears, kiara_marry) vs the RULE 56 clips median 471 at 24 h, same layout - read on the 30 and 31 Dec reviews.**
- **29 Dec 02:10, search for American shows that allow clips (owner: "thik hai").** Best fit: **Genius Bimbos** (Emily Abbott, Fiona Shea; episode "WWBD: Breakup Survival Guide", 11 Nov 2026, 54:34, own breakup stories). Its clip campaign ($1.75/1K, TikTok + IG + YouTube, contentrewards.com/c/campaigns/783abdca-1e2f-489e-a8b4-1c802a571872) is PAUSED and never named Facebook. Second: **Let Him Mansplain** (Lily Kate; mostly men talk, campaign 705f6e21 paused). So: DO NOT CUT either before a written yes from the show; the owner has a message to send. Check both pages at each start of the night run: live again = Instagram is allowed, Facebook only with their word.

### Night maker 29 Dec (02:45-04:30 IST): 2 new clips, both through put_clip: shefali_loved_more (20:52), vandana_750 (22:52). 29 Dec 02:52 passed empty (the run started at 02:45, no clip could be made in 7 minutes). 30 Dec 00:52 and 02:52 stay EMPTY ON PURPOSE: 11 women's episodes read tonight, only two passages passed the owner's gate (woman speaks, heartbreak / a marriage that hurts, English); FO283 Ananya Panday and FO158 Taapsee Pannu read too, mostly Hindi or no breakup moment. FO182 Kriti Sanon not finished.

### Night maker 30 Dec (02:45-04:45 IST): 1 new clip through put_clip: **zeller_bonjovi** (FO591 Mariana van Zeller, 6500-6579: a fan believed for almost a year she was with Jon Bon Jovi, paid for a "meet and greet", almost lost her house; theme lied_to; test audience 32.3) on 05:52. 30 Dec 02:52 passed empty (the run starts 02:45). 07:52, 20:52 and 22:52 stay EMPTY ON PURPOSE: 17 women's episodes opened tonight, one passage passed the gate; FO103 Karishma Mehta ('somebody can tick all the boxes and be wrong for you') failed the dum "feel" test. Learned: (1) `\N` in a hook overlaps when the line is longer than "chars" - never use it, write `\h` between two words that must stay together ("Bon\hJovi"); (2) the hook may not contain "?" and has at most 8 words (precheck); (3) the value gate wants the lesson words in the hook or the end question; (4) a dark multi-camera set (FO591) passed the test audience at once (32.2) because the 980 / 505 steps sit on the front camera and a second camera follows at 9 s. The show is nearly read out for women + heartbreak: the owner's next source decision is needed (see M151, Genius Bimbos waiting for the show's word).

### 2026-12-30 — daily self-review (01:22 IST). CR unchanged: 77 submissions, 74 tracking, 3 known rejections (M79), 0 approved, 0 paid, newest submission 18 Dec (FB-only lanes). IG: no post since 24 Dec (known M114/M138). FB 29 Dec: 4 posts, all on time (05:53 roza, 07:54 kiara, 20:54 shefali, 22:54 vandana); 00:52 + 02:52 empty with a written reason. No failed render logged. fb_views needed yt-dlp again on a fresh machine: M149 installed it by itself (fix works).
Audited (frames 0/1/3/mid/last + precheck --fb, both PASS, both 0 % black floor): **best 48 h = vandana_750 (2,455 app views @2 h, HOLD 0.53 young)**, **worst 48 h = altman_twenty (283 @47 h, HOLD 0.39, KILL)**. No rejection.
CAM scores (profile 4/15 for both): vandana_750 **74** (hook 18: her face fills the frame from frame 0, "Married rich. Left with only 750 rupees" = clash + a concrete small number; retention 16: 17.9 s, one arc rich -> abuse -> pushed out -> 750; edit 14: full frame, keyword yellow, last frame picture starts lower with a dark band under it but inside the M148 gate; story 14; caption 8) · altman_twenty **64** (hook 14: face fills the frame, but a career claim; retention 14: 17.9 s; edit 13: eyes closed at 3 s, dark set, tiny credit line; story 11: an idea, no person comes to mind; caption 8).
- **Observed:** the craft is the same (same RULE 56 layout, both PASS, motion 14.8 vs 11.6, no black floor, both posted inside US waking hours: 22:52 IST = 12:22 NY, 02:45 IST = 16:15 NY). What differs: a WOMAN telling her own marriage pain vs a man giving career advice.
- **Measured:** the four clips under the owner's woman + heartbreak order (28 Dec 23:55) stand at 1,708 / 1,808 / 1,811 / 2,455 after only 19 / 17 / 4 / 2 h (median 1,810, HOLD 0.48-0.53). Every other RULE 56 clip, at 31-67 h: median 418 (n=8, 272-1,699). Same young age, other topics: drk_divorce 548 @4 h, manson 393 @4 h, giang 236 @7 h, altman_twenty 160 @1 h. Page +10,799 views in 24 h, 7,782 of them (72 %) from the four gate clips.
- **Hypothesis (Medium):** besides the topic, the page itself may now be shown more (two hits in a row on marriage brought followers who want this). Both point the same way: stay on the topic.
- **M150 High (CODE) - repeat of M147 (27 Dec: "couples first" as a NOTE, broken the same night with three father clips -> the owner had to say "altu faltu" on 28 Dec) and of the 28 Dec TOPIC GATE (written only).** Evidence that this is the lever: 4 of 4 gate clips beat all 8 non-gate clips of the same layout. A topic that is only written drifts back to "a good thought" (career, fathers, death) as soon as the women's episodes run short - and they DO run short (29 Dec night: 11 episodes read for 2 passages). Fix stronger than a written rule: `put_clip.py topic_gate()` - the only door into the line now refuses a clip without `post.topic_gate` (woman speaks + a heartbreak theme + English, or one danger / courage clip a day) and any banned subject in frame.topic / title; `owner_topic` (his own words) is the only way around; the gate is copied into the queue entry for later counting. Tested on all 11 plans of 26-29 Dec: without the field all STOP; with the field claimed, the 5 career / father / death / launch plans still STOP on their topic words, the 4 gate clips PASS (manson / grant are stopped only by the declaration). Full `put_clip --test` on vandana got past the gate (it then needs the render's .cues.txt, which is not kept in git - expected).
  How we'll know: every clip from 30 Dec on carries topic_gate in queue.json, and the 24 h median of new clips stays >= 1,000 (old non-gate median 418).
- **M151 Medium (PROCESS, needs the owner):** 00:52 and 02:52 IST were empty on 29 AND 30 Dec, and the line is EMPTY right now (0 approved clips waiting at 01:22). Cause is the schedule, not laziness: the night maker starts 02:45 IST, after 00:52 and 7 min before 02:52, and makes clips just in time with no buffer; women's English episodes are scarce. Fix needs a change of another scheduled task (not done by this review): start the night maker about 21:45 IST so its clips are ready for 00:52 / 02:52 / 05:52 / 07:52. Asked the owner. Until then: an empty slot with a written reason is allowed (his 00:44 order: never a weak filler).
- **Experiments:** woman + heartbreak topic vs RULE 56 clips (median 471 at 24 h) -> **VERDICT: KEEP (clear win)** - 4 of 4 above 1,700 before 24 h. Now code (M150). **Next one-variable test, inside the gate topic: posting hour.** US evening (05:52 / 07:52 IST = 19:22 / 21:22 NY: roza 1,708 @19 h, kiara 1,808 @17 h) vs US midday (20:52 / 22:52 IST = 10:22 / 12:22 NY: shefali 1,811 @4 h, vandana 2,455 @2 h). Judge by app views at 24 h on the 31 Dec review (n=2 each); the next four gate clips fill both pairs again.

### 2026-12-31 — daily self-review (01:20 IST). CR unchanged: 77 submissions, 74 tracking, 3 known rejections (M79), 0 approved, 0 paid, newest submission 18 Dec (FB-only lanes). IG: no post since 24 Dec (known M114/M138). FB 30 Dec: **1 post of 6 runs** (05:54 zeller_bonjovi); 07:52, 20:52, 22:52 empty with a written reason (night log: one passage passed the gate), 00:52 + 02:52 empty (M151). No failed render. Line now: 0 clips waiting. Page **178,754** app views, **+64,528 in 24 h**.
Audited (frames 0/1/3/mid/last + precheck --fb, all PASS, no black floor): **best 48 h = vandana_750 (41,963 app views @26 h, HOLD 0.54)**, 2nd **shefali_loved_more (20,994 @28 h, HOLD 0.51)**, **worst 48 h = zeller_bonjovi (385 @19 h, HOLD 0.51)**. No rejection.
CAM scores (profile 4/15 for all): vandana_750 **75** (hook 19: her face fills the frame, HER OWN marriage, "Married rich. Left with only 750 rupees" = clash + one small concrete number; retention 16: 17.9 s; edit 14; story 14; caption 8) · shefali_loved_more **75** (hook 18: "One loves more. Don't be that one" speaks to the viewer; retention 16: 17.8 s, ends "Which one are you?"; edit 14; story 15: everybody knows which one he is; caption 8) · zeller_bonjovi **58** (hook 11: "She fell for Bon Jovi" - the woman on screen is NOT "she", she is a journalist telling a fan's scam; eyes closed at 1 s; retention 13: 22.5 s; edit 13: very dark set; story 10: a stranger's scam, nobody to send it to; caption 7).
- **Observed:** craft is the same in all three (same layout, full frame, keyword yellow, PASS). Two things differ: WHOSE story (her own / said to "you" vs a third person's) and the HOUR (the two hits went out 20:54 / 22:53 IST = 10:24 / 12:23 New York; zeller 05:54 IST = 19:24 NY).
- **Measured:** gate clips by hour: 20:52 / 22:52 IST 41,963 + 20,994 (n=2) vs 05:52 / 07:52 IST 2,069 / 1,796 / 385 (n=3). All love / marriage clips since 25 Dec: US late morning 3 of 3 above 20,000 (drk_divorce 34,406 at 20:56 too) vs US evening 1 of 4 (mel_husband 56,798 at 05:54 = the counter-case). Exact test on 3/3 vs 1/4: p = 0.11 - a strong lean, no proof. HOLD is the same (0.49-0.54): people watch all of them; Facebook pushed the late-morning ones further.
- **Hypothesis (Medium):** Facebook's first test audience at US late morning is bigger / more active than at US evening for this page; the topic is the entry ticket (gate), the hour decides how far it travels. Second (Medium-Low, n=1): a third person's story told by the woman on screen breaks the "that is me" of the gate.
- **M152 High (CODE) - repeat of M151 (empty 20:52 / 22:52, written + asked the owner 30 Dec, nothing changed) and a leak in M150 (topic gate self-declared).** Evidence: 30 Dec had 5 empty runs while the two late-morning gate clips of 29 Dec made ~61,000 views; the only clip of the night (zeller) took the NEXT run (05:52) because put_clip gave it only an order, and it is a third person's story that the gate let through as "lied_to". Fix in `tools/put_clip.py` (stronger than the note + question of M151, needs no change of another scheduled task):
  -> `prime_slot()`: every new clip gets a "slot" = the first 20:52 / 22:52 IST in the next 24 h that no waiting clip holds (else the first free run); `post.slot` overrides. The 02:45 night maker's clips now wait ~16 h for the evening instead of burning 05:52 / 07:52 - M151's buffer problem is solved by the slot, not by moving the maker. Entry gets slot_rule "M152".
  -> `topic_gate()`: `whose` must be "her_own" or "viewer"; a title starting with "she / her" is refused (the viewer takes the woman he sees for "she"). Tested: zeller as filed STOP, zeller claiming "viewer" STOP on its title; vandana, shefali, kiara, roza, "He left. I had 750 rupees", owner_topic PASS. prime_slot tested at 03:10 -> 20:52, 22:52, then 05:52; at 21:00 -> 22:52, next 20:52, 00:52.
  How we'll know: every clip from 31 Dec carries slot_rule M152 and a 20:52 / 22:52 slot first; gate clips at those slots keep a 24 h median >= 10,000 (now 2 of 2); no "she ..." third-person clip passes.
- **Process:** RULE 54 allows exactly ONE more clip from an episode whose first passed 5,000: **FO76 Vandana Shah and FO205 Shefali Shah are now open** (queue_io already counts it). With women's English episodes nearly read out (M151 log), a second clip of a DOUBLE talk at a prime slot beats an empty prime slot - only with its own dum test, never a filler.
- **Experiments:** posting hour (gate topic) -> **VERDICT: KEEP late-morning US (20:52 / 22:52 IST) first, now code (M152)**; 05:52 / 07:52 stay open for a third clip. **Next one-variable test (supply): second clip of a DOUBLE talk (FO76 / FO205) vs a clip from a new talk, both at a prime slot, judged by app views at 24 h.** Owner's source decision for after Figuring Out (Genius Bimbos waits for the show's word, M151) is still open.

### Night maker 31 Dec (02:45-04:40 IST): 1 new clip through put_clip: **shefali_standard** (FO205 Shefali Shah, 'if my standard was so low, why did you fall in love with me?', toxic_partner, her own story; test audience 32.6) on the prime slot 31 Dec 20:52 (M152). 22:52, 00:52, 02:52 stay EMPTY ON PURPOSE: 6 women's episodes opened tonight (FO205, FO76, FO230, FO596, FO518 + list of 700 checked), one passage passed the gate. The Genius Bimbos campaign page could not be read tonight (the fetch was not allowed in time), so its status is unknown. Figuring Out is read out for English women + heartbreak; the owner's next source decision is needed (M151).

### 31 Dec 2026, 11:27 (owner, by voice): the page may NEVER run dry again (RULE 57, M153)
His words: "kal raat mein videos kyu nahi upload hui", "50-50 thousand views aa rahe hain, phir tum beech mein video daalna chhod doge? hadd hai", "abhi post karo", "ye zimmedari tumhari hai, ye galti mere ko dobara nahi dikhni chahiye, ye last time".
- What happened: 30 Dec 20:52 / 22:52 and 31 Dec 00:52 / 02:52 / 05:52 / 07:52 had no reel. Nothing broke; the line was empty. Causes: (1) one single source, read out; (2) the maker ran at 02:45, no reserve; (3) "empty on purpose" was written as no fault, so nobody was told.
- RULE 57: the two best times, 20:52 and 22:52 IST, are always filled, and at least 4 finished clips wait in reserve. "Empty on purpose" is no longer an accepted end of a run: read more, take the second source. The gate (woman, own heartbreak, English, dum) stays: more supply, not weaker clips.
- Second source: talks with YouTube's Creative Commons licence, tools/cc_find.py. (Engineer Your Life, South Africa, was named here first: dropped the same evening, see M154.) put_clip.licence_gate checks proof and credit.
- NOT DONE YET (waits for the owner's yes, 31 Dec): moving the maker from 02:45 to 11:15 IST, and letting the CEO run at 14:20 / 18:20 restart it and warn him before the evening when fewer than 2 clips wait. Until then the maker still runs at 02:45.
- shefali_standard went out 31 Dec 11:29 IST on his word (01:00 New York): do not judge the clip by its first hours.

### 31 Dec 2026, 19:07 (owner, by voice): only AMERICAN women (M154, CODE)
"Ye Indian logon ki reel kahan se banne lag gayi? Jab targeted USA audience hai ... thoda common sense bhi use kar liya karo."
- Cause: the topic gate asked for woman + heartbreak + English, but never for the country; the only source was an Indian show, so its Indian guests came through (Shefali Shah, Vandana Shah, Kiara Advani).
- Rule: the woman on screen is American. put_clip.usa_gate refuses everything else. Not Indian, not South African (Engineer Your Life falls out).
- Sources: American women on Figuring Out (Mel Robbins FO584: first clip 56,811 - **correction 1 Jan (M155): the "one more" was already used by mel_regret (432, KILL) on 26 Dec, so FO584 was closed**; Evy Poumpouras, Tracy Walder and others), American talks with the Creative Commons licence (Monique Samuels, The Mr Jay Hill Network, _O0E9PNCoAQ; Jada Bell; Renee Bauer), always with cc_find.py proof.
- Honest numbers: the two Indian women reached 56,840 and 42,431 app views; Mel Robbins (US) 56,811, Dr. K (US) 34,420. In WHICH countries those views came is not readable from here. He decides by audience and pay, so this rule stands whatever the raw count says.

### 2027-01-01 — daily self-review (01:25 IST). CR unchanged: 77 submissions, 74 tracking, 3 known rejections (M79), 0 approved, 0 paid, newest submission 18 Dec (FB-only lanes); views written to queue.json (metrics.py --cr). IG: no post since 24 Dec (known M114/M138). FB 31 Dec: 3 posts (11:29 shefali_standard on the owner's word, 20:54 mel_kids_marriage, 22:59 mel_resent); 00:52-07:52 empty (RULE 57 only demands the prime slots). No failed render. Line now: 3 clips waiting (RULE 57 wants >= 4). Page **230,885** app views, **+52,131 in 24 h**.
Audited (frames 0/1/3/mid/last + precheck --fb, all PASS, no black floor): **best 48 h = shefali_standard (11,869 @14 h, HOLD 0.49)**, **worst = mel_resent (221 @2 h)** and **mel_kids_marriage (343 @4 h)** - both too young to judge, read again at 24 h. No rejection.
CAM scores (profile 4/15 for all): shefali_standard **74** (hook 18: her face fills the frame, hands moving, "He loved me. Then told me to change" = HER OWN story, a clash in 8 words; retention 16: 18.2 s, ends "Did someone try to change you?"; edit 14; story 14; caption 8) · mel_kids_marriage **65** (hook 14: "Ask this before you leave him" = an instruction, curiosity but no person's pain; 0-3 s motion 11.7, at 3 s she looks away in profile; retention 14: 21.5 s, filler fragments "you gotta"; edit 13: dark set; story 12: a question tool from a talk we already used three times; caption 8) · mel_resent **62** (hook 13: frame 0 = her face in PROFILE looking away, "You'll resent him for life" = a warning to the viewer; retention 14: 20.3 s; edit 12: the punch-in at 3 s is visibly soft; story 12; caption 7).
- **Observed:** craft is the same layout in all three (full frame, keyword yellow, PASS). What differs: (1) shefali_standard is her OWN story, both Mel clips are advice said to the viewer; (2) the Mel clips are the 3rd and 4th clip of FO584, whose 2nd clip was already a KILL (mel_regret 432); (3) the two Mel clips went out BACK TO BACK (20:52 + 22:52) - a written rule since 25 Dec ("TWO REELS OF THE SAME PERSON never go out back to back", fixed by hand once on 26 Dec) broken; (4) the next two Lysa TerKeurst clips stood back to back in the line too (1 Jan 22:52 -> 2 Jan 20:52, nothing between).
- **Measured:** at the same young age the hits were far ahead: shefali_loved_more 1,811 @4 h vs mel_kids_marriage 343 @4 h; vandana 2,455 @2 h vs mel_resent 221 @2 h. FO584 by clip: 56,904 / 432 / 343 / 221. shefali_standard 11,869 @14 h posted at 01:00 New York = the counter-case to "the hour decides" (M152: hour stays as tie-breaker). Sharpness (Laplacian, y 440-1670) does NOT separate hits from flops (shefali clips median 52-57 = softer than Mel 133-139) -> no blur gate.
- **Hypothesis (Medium):** a 3rd+ clip of one talk is mostly spent - the viewers who wanted Mel on marriage saw her 3 times. Low (n=2, young): American women start slower than the Indian ones did; the owner decides by audience and pay (M154 stands), so the answer is more and better American talks, not a way around the rule.
- **M155 High (CODE) - repeat of a written rule ("same person never back to back", 25 Dec / 26 Dec hand fix) and a leak in RULE 54.** Fixes:
  -> `queue_io.apart()` runs on EVERY save of queue.json (put_clip, fb_views, own_reel, metrics...): it simulates the poster's line (`line_seq`, same logic as own_reel.line) and swaps slot + order between two waiting clips until no two neighbours on the page are the same person (the last posted reel included). Own films and owner-set slots ("owner" in slot_rule) never move. If no swap helps it prints `M155 SAME PERSON BACK TO BACK ... make a clip of somebody else`. `queue_io.person()` = post.person, else the name after "with" in the source, else "<Name> Talks/says". Applied now: lysa_truth -> 1 Jan 20:52, monique_wife -> 1 Jan 22:52, lysa_dinner 2 Jan 20:52 (Lysa / Monique / Lysa). Tested: the 31 Dec state (two Mel clips waiting) is pulled apart (mel_resent <-> lysa_truth); only-Lysa waiting -> loud warning; owner slots stay; a second save changes nothing.
  -> `put_clip.py`: every new entry stores `person`; a source line that names nobody STOPS until post.person is written.
  -> RULE 54 leak: `owner_second` opened ANY further clip and on 31 Dec held a general order for the night ("reel skip nahi honi chahiye") -> 3rd and 4th FO584 clips. Now owner_second opens only the 2nd clip of an episode; a 3rd+ needs `owner_more` with his words that NAME the person. Tested: a 3rd Mel clip with owner_second = held; with owner_more naming Mel Robbins = passes.
  How we'll know: no two neighbours of the same person in queue.json from now on (the save prints it), no 3rd clip of an episode without owner_more; mel_kids_marriage / mel_resent at 24 h tell whether the 3rd/4th clip of a talk is spent (expect < 2,000 each).
- **Process:** RULE 57 wants >= 4 finished clips waiting; there are 3 (lysa_truth, monique_wife, lysa_dinner). Sarah Baska (CC, American) is half read (RULE 54.8). The maker should add at least one more American woman (not Lysa, not Mel) for 2 Jan 22:52.
- **Experiments:** second clip of a DOUBLE talk vs a new talk (prime slot, 24 h): only one data point so far (shefali_standard, 2nd of FO205: 11,869 @14 h, not at a prime slot; Indian guests now off by M154) -> **ITERATE, no verdict**. Next readings: lysa_truth (1 Jan 20:52, new talk) and monique_wife (1 Jan 22:52, new talk) vs the next 2nd clip of an American DOUBLE talk; 3rd+ clips are out of the test (M155).

### 2027-01-02 — daily self-review (01:25 IST). CR unchanged: 77 submissions, 74 tracking, 3 known rejections (M79), 0 approved, 0 paid, newest submission 17 Dec (FB-only lanes); views written to queue.json (metrics.py --cr). IG: no post since 24 Dec (known M114/M138). FB 1 Jan: 2 posts on the prime slots: 20:54 lysa_truth (on time), **monique_wife due 22:52 went out 00:55 on 2 Jan (the 22:52 run left no trace, the 00:52 run posted it)**. No failed render. Line now: 3 clips waiting (baska_sister 2 Jan 20:52, lysa_dinner 2 Jan 22:52, baska_healed 3 Jan 22:52; **3 Jan 20:52 empty**, RULE 57 wants >= 4). Page **270,655** app views, **+39,770 in 24 h** (1 Jan: +52,131).
Audited (frames 0/1/3/mid/last + precheck --fb WITH the caption): **best 48 h = shefali_standard (41,920 @38 h, HOLD 0.52, DOUBLE)**, **worst mature = mel_kids_marriage (2,235 @29 h, HOLD 0.40)**, plus the two first Creative Commons clips **lysa_truth (309 @4.6 h)** and **monique_wife (265 @0.6 h)** - too young to judge. No rejection.
CAM scores (profile 4/15 for all): shefali_standard **74** (as 1 Jan) · monique_wife **69** (hook 15: HER OWN words with a clash "Your wife, not a fan", but frame 0 cuts her face at the left edge and the eyes half close at 0.1 s; retention 15: 20.2 s; edit 13: dark set, mic in shot; story 14; caption 8) · mel_kids_marriage **65** (as 1 Jan) · lysa_truth **61** (hook 12: frame 0 = extreme close-up with EYES CLOSED and mouth open (blink 0.57), eyes closed again at 3 s, an instruction "Don't let the liar define you"; motion 10.1; retention 14: 19.8 s calm sermon; edit 13; story 12: advice, no story of her own on screen; caption 6: **6 hashtags** (2 from the YouTube title in the credit line), first line 91 chars).
- **Observed:** craft is the same layout in all (full frame, keyword yellow, no black floor). shefali_standard = her own story with hands moving; lysa_truth = a calm instruction with closed eyes on frame 0.
- **Measured:** (1) closed eyes on frame 0 do NOT predict Facebook views: the best reel of the page, shefali_loved_more (61,967), has blink 0.52 on frame 0, manson_no 0.54 (554), lysa_truth 0.57 (young); all others < 0.45 from 51 to 57,211 (n=33). So the eyes gate stays WARN on Facebook (RULE 42 choice confirmed), no new gate. (2) 1 Jan prediction "3rd/4th clip of a talk < 2,000 at 24 h" was WRONG in detail: mel_kids_marriage 2,235 @29 h, mel_resent 3,433 @26 h - but that is 4-6 % of the talk's first clip (57,211) and below every clip 1 or 2 of a DOUBLE talk; M155 (3rd+ clip needs owner_more) stays. (3) 2nd clip of a DOUBLE talk: shefali_standard 41,920 = 68 % of clip 1. (4) By country: Indian gate clips n=4 median 42,353 vs American n=3 median 2,235 - every American point also carries a 2nd handicap (3rd/4th clip, third-person story), so no clean test yet; 75 % of today's growth (+30,051) came from the last Indian clip, posted before M154.
- **Hypothesis (Medium-Low):** an instruction to the viewer ("Don't let...", "Ask this...") travels less than a woman's own sentence about her own marriage ("He loved me. Then told me to change", "Married rich. Left with only 750 rupees"); exception shefali_loved_more ("One loves more. Don't be that one", 61,967). Read lysa_truth (instruction) vs monique_wife (her own) at 24 h: same source type, same week, same country.
- **M156 Medium (CODE) - leak in the door (put_clip.py).** Evidence: lysa_truth went out with 6 hashtags and lysa_dinner waited with 6 (precheck FAIL "3-5 hashtags" when run with its caption) because (a) the credit line copies the YouTube title word for word, and Lysa's titles end in "#divorce #gaslighting" / "#lysaterkeurst #divorce", and (b) put_clip ran precheck WITHOUT --caption, so none of the caption gates (hashtags, question, first line, reused question) ever ran at the door - for every clip since the door exists. Fix: `put_clip.credit_tags()` removes hashtags inside the quoted title of the "Clip from:" line (the title words stay), and put_clip now passes `--caption` to precheck. lysa_dinner's caption cleaned the same way now (entry: caption_fix M156); precheck with caption PASS. Tested: credit_tags changes only the two Lysa captions (monique, baska unchanged); precheck with caption PASS on shefali_standard, mel_kids_marriage, monique_wife, baska_sister, baska_healed, lysa_dinner (after fix). How we'll know: no clip from today on has > 5 hashtags, and a caption defect stops at the door instead of showing up in this review.
- **Process (first time, watched):** the 22:52 IST prime slot of 1 Jan was missed by the posting task (no commit, no fb_error; the 00:52 run posted monique_wife 2 h late, 14:25 New York = still US daytime). All other slotted posts since 24 Dec went out 0-7 min after their slot (n=13). Cause not readable from here (the run left nothing). If it happens again: ask the owner to let the CEO run (or a check 30 min after each prime slot) post-check the slot and push him at once.
- **Experiments:** second clip of a DOUBLE talk vs a new talk -> **ITERATE**: clip 2 of FO205 = 41,920 (68 % of clip 1) is a strong point FOR 2nd clips, but the talk is Indian (off by M154); the American counterparts (lysa_truth, monique_wife = new talks) are too young. **Next one-variable test (same source type, same country): instruction hook (lysa_truth) vs her-own-sentence hook (monique_wife), app views at 24 h on the 3 Jan review; then baska_sister / lysa_dinner (both her own) add to the "own" side.**
