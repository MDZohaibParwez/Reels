# STANDARD for every mictalkclips video (RULE 56)

Owner, 27 Dec 2026, 02:00: "Bas mictalkclips ke under jab jo bhi video banegi iske according, aur kuch nahi sochna. Iske hisaab se chalo aur save karo, kuch bhi miss nahi hona chahiye."
Made from the three guides he sent: **Reel Editing Master** (A), **Knowledge Research + News Picker** (B), **Research Dossier** (C). Every point of them stands here, with the place where our tools do it. This page wins over older rules in LESSONS.md, except for his own orders in part 0.
[code] = the tool does or checks it, [hand] = the maker does it and ticks it in the edit sheet.

## 0. Where his own earlier orders stay above the guides
- **Words never get a black outline, box, plate or shadow** (RULE 27, 39, 24 Dec; the guide names a dark stroke or a light box as two ways to high contrast). Contrast comes from the place: the readability test [code] looks at the picture under every caption.
- **One podcast = one clip, only with "dum"** (RULE 54). **English reels.** **No GTA here.** **Own films only what people recognise themselves in, or motivation** (RULE 52). **A reel is never held back because of a score** (24 Dec): the 1-5 points in part 6 only help to CHOOSE a topic.
- **Music must be heard on a phone** (RULE 55): 11 dB under the voice. That is the same distance as in guide A (voice -12..-6, music -22..-18).

## 1. Way of working (A)
Story first, sound second, picture third, effects last. Nobody touches effects before story and sound stand. Every cut earns its place. One reel, one idea. Real and human beats polished. Effects carry the story, they never replace it. If somebody would scroll in the first two seconds, the edit has failed. Layer by layer: each one is looked at before the next one begins.

## 2. Before the first cut (A stage 1, B stage 0, C step 0) -> plan keys "frame", "story", "value"
- 9:16, 1080 x 1920, 30 fps (60 only for planned slow motion), 48 kHz stereo, H.264 high bitrate [code]
- nothing important within 250 px of the top and bottom edge: title 250-440, face 455-1240, captions about 1330, name 1575 [code]
- write down: target length, audience, promise in one line, hook line, reveal moment, end question
- "frame": topic, why now, who is affected, what they already know, the ONE question this reel answers. A vague question is sharpened until evidence can answer it.
- thesis in one line, the sentences the reel needs, each marked number / date / quote / name / event / causal, and what would kill the thesis (search for that too). What the owner believes at the start is claim C1: it is checked, not assumed.

## 3. Story map: six beats (A stage 2) -> plan key "story": {"kind", "beats": [{"t","beat","what"}], "reveal"}
| beat | when | |
|---|---|---|
| hook | 0-2 s | works with the sound off, raises a question, specific, no clickbait |
| context | 2-5 s | one sentence |
| proof | 3 to 5 beats | each one new fact or step; in a clip under 20 s two are enough |
| reveal / turn | 70-80 % of the length [code: 65-85 %] | music turns here: reverse cymbal, 0.5 s silence, hit, strong part |
| meaning for the viewer | right after | |
| question or action | last 1.7 s | a reason to comment, never "follow for more" [code] |

What serves none of these beats is cut out. No logo intro, no greeting.

## 4. Cuts (A stage 3)
- pauses, filler words, dead air out [code: crisp.py]
- a new picture every 1.5-3 s; the first 3 s may be faster (0.7-1.5 s) [code: no shot under 0.65 s, none over 4.5 s, the average fits the kind]
- **the first 3 seconds** [code: `tools/pretest.py` asks the test audience with stills, before the film is made]: while only the title stands there, the face may be really big ("shots": [from, to, 980, {"cy": 960}]), then a medium shot that stands low and still fills the frame ([from, to, 520, {"cy": 1030}]), then big again; or the face of the listener between two sentences (range with a fourth value = picture from another second). In a dark picture a small zoom is not noticed as a change.
- when only the picture changes, the voice runs through without a gap [code]
- average shot: knowledge 2-3 s calm | news 1.5-2.5 s urgent | story 2-4 s emotional | trend 0.7-1.5 s fast
- jump cuts for talking heads, match cuts between places, J and L cuts (sound leads or trails; plan: fourth value in a range = picture from another second) [hand]
- longer only when emotion or evidence needs it; cut on meaning, never on every beat of the music

## 5. Words on the picture (A stage 4)
- 2-3 words, one line at a time, lower middle, words appear one by one when spoken [code]
- only the keyword is bold (ExtraBold, yellow), the rest SemiBold white [code: "gold"]
- timing checked by hand after the machine: `python3 tools/sync_check.py FILE.mp4` = a second listener hears the finished film and names every word that is early, late or different; those places are listened to or measured (retime.py, seg.py); names, numbers and special words corrected by hand [hand]
- words add meaning: fillers and repeated words are left out ("fix": {"like,": ""}) [hand]
- every text stays long enough to be read twice

## 6. Sound and music (A stages 5, 6)
- three layers always: voice -12..-6, effects -15..-10, music -22..-18 dB = effects 3-9 dB and music about 11 dB under the voice [code]
- music ducks under the voice, never covers consonants [code]; hiss and echo out before music comes in [code: hiss]
- recipe [code, std56.recipe]: opening low hit + subtle riser | text appears: soft pop (or typewriter click) | change of place or speaker: whoosh ("whoosh": [t]; also swipe or tape stop) | number: tick ("numbers": [t]; also cash register) | reveal: riser or reverse cymbal, half a second of silence, hit | ending: soft downlifter (or the room dying away)
- effects only on meaningful moments, never on every cut [code: at most one whoosh in 5 s]
- music follows the feeling: knowledge = lo-fi, ambient, soft piano | news = tension strings, pulse | story = cinematic piano that builds | energy = phonk, Afrobeat, club | nostalgia = 90s / 2000s with grain
- never one track in one mood over the whole reel; it changes at the reveal [code]
- library: 10 pieces per mood in music/ (now 15 in all; grow it every Sunday, free licences only). Trending songs belong to their labels and our automatic upload cannot add them: look at the trend weekly for mood and tempo (a trend lives one to two weeks), not for the song itself. The strongest 1-2 seconds of our piece belong under the hook.

## 7. Motion and graphics (A stages 7, 8)
- learn and use in this order: keyframes | words one by one | text behind a person | arrows, circles, underlines | labels that follow a thing | counters and charts | camera moves over photos and screenshots | photo to video
- for knowledge films: number counter, map zoom, document with highlight and underline, quote with source, simple bar or line chart, before-and-after split
- one animation idea per beat; ease in and out, never linear [code: push and zoom are eased]; only what the voice talks about; never more than two motions at once
- face: zoom on the key line ("punch"), at most one face effect in 5-7 s [code]; zoom as fast as the sentence, not the music; never zoom + shake + glow together; calm, removed or studio background only against distraction and only where it looks real; a frame may follow a product or document; glow never plastic; eye correction only if it looks natural; the edge of a mask is checked picture by picture

## 8. Colour and export (A stages 9, 10)
- one warm, clean look, skin natural, slightly more contrast, all cameras matched BEFORE effects [code: std56.look measures the skin]; grain and halation only for nostalgia; no flicker, noise or dropped frames
- first frame works as a thumbnail [code: eyes, title from frame 0] [hand: look at it]
- about -14 LUFS, true peak under -1 dB [code]; file name mictalkclips_topic_date_version [code]
- a clean version without words ("--clean") comes with every film; what is needed to make it again at any time stays in plans/ID.json [code] (the films themselves would make the repository too big)

## 9. Kinds of reels (A)
talking head static (one frame, strong words, jump cut every 2 s, zoom on key lines: our podcast clips) | brainrot stack (only fun, never serious) | phone-first raw (honest, little grading) | nostalgia remix | slow-motion story (60 fps, ambient sound) | story in parts (each ends on a question, same look)

## 10. Repair (A) - read with fb_views.py and the retention curve
- people leave at 3 s: new hook, most surprising picture or claim first, no intro
- in the middle: pattern break at least every 15 s, change place / angle / zoom / graphic, cut the proof that says the same again
- before the end: reveal earlier, shorter setup, end on a question instead of a summary

## 11. Research before writing (B, C) -> research/<slug>/dossier.md (template: research/TEMPLATE_dossier.md)
1. No script before the research is done. Every number, date, name and quote has a link. Primary sources first (reports, filings, papers, court papers, company pages, government data). Fact and opinion are kept apart; opinion is called opinion.
2. **Choosing a topic:** 25-40 candidates (news wires, official pages, papers, YouTube and podcasts, Reddit / X / comments for how people talk, courts and regulators), for each: headline, source + link, date, claim in one line, field, primary source yes / no, why it matters. Shortlist: primary source opened, headline really supported, new or reheated, sample size / conflicts of interest / missing data noted, exact names and numbers, both versions when two good sources differ.
3. **Points 1-5** (table "top picks": points and one line why) for impact, newness, specificity, attention, explainable in 60-90 s (25 at most). Top 5-8, at most 3 of one field, the strongest leads, what cannot be explained simply is dropped, before-and-after or cause-and-effect preferred. Pick by impact, not by how viral the headline sounds. One strong story beats five weak ones.
4. **Gather:** today's date first; search the opposite of every key claim ("... fact check / false / debunk") and the other side's best fact; for a viral number find who said it first and "of what?"; for a viral clip or photo: stop, look at the source, find better coverage, trace the original. What the model remembers is no evidence: every verified or partly row has a page OPENED in this run. Seen only as a search snippet = [snippet] = unverified. Only a summary by the fetch tool = note [summary]. Blocked page: other copy, DOI, second outlet, archive; never around a bot check; then unverified + next step. "Searched and found nothing" is a result too. Save the dossier after every round.
5. **Ledger:** ID | Claim | Type | Status | Tier | Sources | Safe wording | Note. Status verified / partly / disputed / unverified / false. Verified = one tier 1 source, or two independent tier 2 (not the same agency text). Tier 1 document, official data, reviewed paper | 2 good news agency, specialist press | 3 expert interview, industry report | 4 social post, collector page (never alone). Note: sample size, year, scope, who disputes it. Unverified rows name the one step that would settle them.
6. **The 3-5 claims the reel stands on:** 2-3 questions that could overturn each, answered from ANOTHER source. Contested topics: the strongest case against the thesis and each side's best fact, in a separate pass.
7. `python3 tools/ledger_check.py dossier.md` [code], every FAIL repaired. After writing: `--script lines.txt` [code] = no number, year or share in the reel without a row, no line that repeats a false claim. The ledger is never loosened to pass.
   Then in this order: what is right in the first idea and what must be corrected | lines that are safe to say | "Do not claim" list | what could not be verified. How-to topics (platforms, writing, tools): the same ledger, but instead of the story a list of rules, each with its claim ID, and a table of ready-made tools.
8. **From verified rows only:** story spine in time order (what happened, why, what changes, what stays, the real conflict) | then vs now with the number that makes it real | the secret, kept for the reveal at about 75 % | the myth to kill (belief, evidence, why it spread) | the uncomfortable mirror that points back at the viewer | both sides: strongest for, strongest against, what each gets right and exaggerates | what is still unknown, what to ask an expert
9. **Pictures:** for every beat a page to show (which line to highlight), a photo with licence, or a mood picture when no proof is needed. Real pictures for facts, made pictures only for mood. What each one proves.
10. **Reel brief (45-90 s knowledge film):** hook word for word | context in one sentence | 3-5 beats with one fact and one source each | the turn | what it means for the viewer | last line | words on the picture | pictures | caption and hashtags. One idea, at most three numbers, no jargon, never several news stories in one reel.
11. **Podcast brief, if he wants one:** 3 titles, summary, why now, guest, questions (one that brings a personal story, 3 basics, 3 hard ones, one that shows the real trade-off, a closing one), facts for the host, myths, sensitive points, clip moments. Guest check: own experience or data, earlier interviews, speaks without jargon, takes counter-arguments, free and fitting. Search: "[topic] podcast guest expert", "researcher interview", "official report author", "conference talk".
12. **Fair:** accusations stay accusations, with the denial. No crime told as fact. Quotes: the earliest dated source wins; many famous quotes are fake. Political topics neutral.
13. **After posting:** a mistake found later goes into the correction log of the dossier (date, what was wrong, repair) and a pinned comment is drafted; the old row stays and is marked false.
14. **Every Sunday, 30 minutes:** 10 min 25-40 headlines, 10 min shortlist of 8 and the top 3 checked, 10 min two reel ideas and one podcast angle -> research/ideas.md (date, topic, points, status).
15. **Tone:** like a well-informed friend at the table. Short sentences, concrete details, no hype, no fake suspense; what is uncertain is said to be uncertain.

## 12. Checklist, ticked for every reel (A 12 points + B 10 points) -> OUT.sheet.md, part 9 [code: put_clip.py writes it]
hook works without sound | one clear idea | every claim has its source on the picture or in the caption | no dead air | words synced and readable | voice louder than music | effects only on meaningful moments | motion fits the words | face effects natural | colour the same in all shots | last picture gives a reason to comment | export right
every fact sourced | primary source opened | no invented quote, name or number | date and place right | both sides fair | no jargon | hook specific | the reel answers the question of "frame" | shown pictures really exist | uncertainty said plainly

## 13. What comes with every reel (A "how to respond")
`OUT.sheet.md`: story map with times, cut list, caption plan, sound cue sheet, music, animation and effects, colour, export, checklist. It goes into edits/. In the chat he gets two or three plain sentences, not the sheet.


## RULE 57 (owner, 31 Dec 2026)
The page never runs dry: 20:52 and 22:52 IST always filled, 4 finished clips in reserve. Too few in Figuring Out = second source (tools/cc_find.py, Creative Commons talks). Same gate, same standard.
