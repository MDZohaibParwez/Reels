# box.sh dir y0 h zoom facey  -> wide.mp4 -> aroll.mp4 (1080x1920 canvas, video window at y0)
cd $1; python3 /home/claude/reels/tools/facetrack.py wide.mp4 win.mp4 --size 1080x$3 --zoom $4 --face-y $5 --track win.json ${6:+--follow "$6"} 2>/dev/null
ffmpeg -v error -y -i win.mp4 -filter_complex "[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=40:2[bg];[bg][b]overlay=0:$2" -c:v libx264 -preset veryfast -crf 14 -c:a copy aroll.mp4
python3 -c "
import json;t=json.load(open('win.json'));json.dump([b and [b[0],b[1]+$2,b[2],b[3]] for b in t],open('track.json','w'))"
