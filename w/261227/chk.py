import sys, librosa
from faster_whisper import WhisperModel
m=WhisperModel("small",device="cpu",compute_type="int8")
for f in sys.argv[1:]:
    y,_=librosa.load(f,sr=16000)
    s,_=m.transcribe(y,language="ko",initial_prompt="열두 띠, 쥐띠, 소띠, 말띠, 환갑, 곳간, 홍책사 한 수.",condition_on_previous_text=False)
    print(f.split('/')[-1]," ".join(x.text for x in s))
