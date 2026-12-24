import sys, json; from pathlib import Path
H=Path(__file__).resolve().parent; sys.path[:0]=[str(H.parent/"261213"),str(H.parents[1]/"tools")]
import narr
L=["1월, 운이 좋은 띠 1위는 쥐띠예요.","그런데 12위 양띠도, 6월에는 1위예요.","열두 띠 모두, 1위인 달이 하나씩 있어요.","내 띠는 몇 월일까요?","띠만 누르면 바로 나와요.","가입 없이, 무료예요.","지금 아래 버튼을 눌러 보세요."]
s,d=narr.segments(H/"voice.mp3",len(L),L); print(d)
for l,x in zip(L,s): print([round(v,2) for v in x],l)
json.dump(s,open(H/"seg.json","w"))
import librosa; from faster_whisper import WhisperModel
y,_=librosa.load(str(H/"voice.mp3"),sr=16000)
sg,_=WhisperModel("small",compute_type="int8").transcribe(y,language="ko",word_timestamps=True)
print(" | ".join(f"{w.word}@{w.start:.2f}" for q in sg for w in q.words))
