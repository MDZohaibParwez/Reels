# monique_dayone - made and PASSED put_clip --test on 2 Jan 2027 (test audience 32.4, CRISP, sound OK), NOT in the line yet

Why waiting: RULE 54 - a 2nd clip of cc-monique (_O0E9PNCoAQ) is allowed only after monique_wife passes 5,000 app views (4,866 at 14:20 IST, 2 Jan).
Slot when allowed: 4 Jan 22:52 (after baska_firstlove, 4 Jan 20:52).

Rebuild (the film was in work/, which git ignores):
1. curl http://191.215.55.9/clips/cc-monique-02.mp4 -> raw.mp4 (video 2400-3600 s)
2. ffmpeg -ss 280 -to 470 -i raw.mp4 -vf "hqdn3d=1.2:1.2:3:3,cas=0.45" -crf 12 ... src.mp4 ; python3 tools/podcast.py words src.mp4 src
3. word fixes in src.words.json: delete 'when' at 103.08; 'and' at 141.84 -> s 142.1 e 142.5; 'And' at 143.42 -> s 143.65
4. python3 tools/podcast.py make plan.json out.mp4 --clean ; look at the stills ; python3 tools/put_clip.py plan.json out.mp4 2027-01-04_monique_dayone (post.slot = "2027-01-04 22:52")
Re-open the Pew page of C3 on the day it is put in (STANDARD 11.4).
