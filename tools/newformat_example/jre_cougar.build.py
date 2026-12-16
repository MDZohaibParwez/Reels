import sys,json; sys.path.insert(0,"/home/claude/reels/tools")
from mg import render
R="/tmp/w/src/jre1.mp4"; A="#FF4030"; P={"src":R,"crop":"680:434:1076:620"}; J="698:530:497:88";J7="810:525:441:92"; G="698:530:670:60";G7="810:525:610:60"
strip="Perplexity is a sponsor of The Joe Rogan Experience"
jobs={
"c1":{"kind":"versus","dur":3.8,"title":"SAME WEIGHT. NO WEAPONS.","a":["🐾","160 LB","COUGAR"],"b":["🧍","160 LB","MAN"],"hot":"a","t_b":.5,"cy":760},
"c2":{"kind":"split","dur":4.6,"top":{"src":R,"ss":65.0,"crop":J7,"snaps":[1.1,2.6,3.65]},"panel":{**P,"ss":66.5},"marks":[[256,22,1060,66,.35],[18,66,538,106,2.1]],"top_h":700,"band":225,"strip":strip},
"c3":{"kind":"height","dur":2.4,"title":"HOW HIGH IT JUMPS","bars":[["NBA rim",10,"10 FT"],["Cougar",18,"18 FT"]],"emoji":"🐾","max":20,"gap":.35,"base":.61,"top":.19},
"c4":{"kind":"split","dur":1.8,"top":{"src":R,"ss":85.28,"crop":J,"snaps":[.5]},"bottom":{"kind":"board","title":"THE HUNTER","rows":[["Cougar","160 LB",.1,False]],"cy":.30,"rh":180}},
"c5":{"kind":"split","dur":3.4,"hold":True,"top":{"src":R,"ss":89.5,"crop":J,"snaps":[.05,1.7]},"bottom":{"kind":"board","title":"4X ITS OWN WEIGHT","rows":[["Cougar","160 LB",-1,False],["Bull elk","700 LB",.55,True]],"cy":.40,"rh":180}},
"c6":{"kind":"split","dur":1.0,"hold":True,"top":{"src":R,"ss":92.80,"crop":G7},"panel":{**P,"ss":93.0},"top_h":700,"band":225,"strip":strip},
"c7":{"kind":"split","dur":1.5,"hold":True,"top":{"src":R,"ss":94.85,"crop":"810:525:490:92","snaps":[.6]},"panel":{**P,"ss":95.0},"top_h":700,"band":225,"strip":strip},
"c8":{"kind":"split","dur":1.2,"hold":True,"top":{"src":R,"ss":99.35,"crop":G},"bottom":{"kind":"question","text":"Would you survive it?","cy":.34}},
"c9":{"kind":"split","dur":1.6,"hold":True,"top":{"src":R,"ss":100.46,"crop":"698:530:600:75","snaps":[.4]},"bottom":{"kind":"question","text":"Would you survive it?","cy":.34}},
}
import os
for k in (sys.argv[1:] or jobs): render({"accent":A,**jobs[k]},f"/tmp/w/a/{k}.mp4")
