import sys; sys.path.insert(0,"/home/claude/reels/tools")
from mg import render
R="/tmp/w/src/jre11.mp4"; A="#35D0FF"; P={"src":R,"crop":"868:436:1021:619"}; J="640:486:530:130"
strip="Perplexity is a sponsor of The Joe Rogan Experience"
jobs={
"c1":{"kind":"board","dur":2.9,"title":"HOW BIG IS IT?","rows":[["Guess 1","30 miles",-1,False],["Guess 2","1 mile",-1,False],["Open to tourists","0.9 mile",.55,False]],"cy":.36,"rh":200},
"c2":{"kind":"split","dur":3.95,"top":{"src":R,"ss":98.14,"crop":J,"snaps":[1.1,2.3,3.1]},"bottom":{"kind":"board","title":"UNDER THE STREETS OF PARIS","rows":[["Depth","20 m, 5 floors down",.2,False],["Rest of maze","Banned since 1955",1.7,True]],"cy":.42,"rh":180}},
"c3":{"kind":"counter","dur":2.7,"title":"ALL TUNNELS UNDER PARIS","from":1,"to":186,"unit":"MILES","t_end":.5,"marks":[[30,"their guess"]],"sub":"About New York to Boston, straight line","cy":.34},
"c4":{"kind":"split","dur":2.1,"top":{"src":R,"ss":116.98,"crop":J,"snaps":[.9]},"panel":{**P,"ss":117.0},"marks":[[246,62,602,90,.2]],"strip":strip},
"c5":{"kind":"split","dur":2.0,"hold":True,"top":{"src":R,"ss":118.9,"crop":J,"snaps":[.05,1.0]},"bottom":{"kind":"question","text":"Would you go down there?","cy":.34}},
}
for k in (sys.argv[1:] or jobs): render({"accent":A,**jobs[k]},f"/tmp/w/c/{k}.mp4")
