"""python3 retime.py PLAN.json NEW.words.json : listens to the cut-together speech and writes the word times back on the source clock (exact captions after very tight cuts)"""
import json,sys,numpy as np
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import talk
from faster_whisper import WhisperModel
P=json.load(open(sys.argv[1])); a=np.fromfile(P['audio'],np.float32); R=[]
for r in P['ranges']:
    s,e=r[:2]; R+=[(s,e)] if len(r)>2 and r[2]=='keep' else talk.tighten(a,s,e,max(P.get('pause',.9),.55),keep=.16)
x=np.concatenate([a[int(s*16000):int(e*16000)] for s,e in R]); x=np.concatenate([x,np.zeros(8000,np.float32)])
W=[(w.word.strip(),float(w.start),float(w.end)) for s in WhisperModel('small.en',compute_type='int8',cpu_threads=2).transcribe(x,word_timestamps=True,beam_size=5,condition_on_previous_text=False)[0] for w in s.words]
def src(t):
    c=0.
    for s,e in R:
        if t<c+(e-s)-1e-6: return s+t-c
        c+=e-s
    return R[-1][1]
O=[]
for w,s,e in W:
    m=min(e,s+.9); c=0.                                         # a word that begins a hair before a cut belongs to the piece behind the cut
    for p,q in R:
        c+=q-p
        if s<c<(s+min(e,s+.4))/2+.02: s=c; break
    O.append(dict(w=w,s=round(src(s+.01),2),e=round(src(max(s+.05,m-.02)),2)))
json.dump(O,open(sys.argv[2],'w')); print(round(sum(e-s for s,e in R),2),'s'); print(' '.join('%s@%.2f'%(w,s) for w,s,e in W))
