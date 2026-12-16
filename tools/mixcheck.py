import sys,subprocess,numpy as np
from faster_whisper import WhisperModel
L=lambda p:np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout,np.int16).astype("float32")/32768
a=L(sys.argv[1]); m=WhisperModel("small.en",compute_type="int8",cpu_threads=2); print(" ".join(x.text for x in m.transcribe(a)[0]))
