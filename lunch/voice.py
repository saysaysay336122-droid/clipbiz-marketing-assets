"""소식과 이야기 원고를 읽는다. 기준 소리가 다섯 가지다.
  e  돈 소식의 경제 기자 목소리(voice/ref_e.wav. 2027-01-03 새벽에 글로 설명해 여덟을 만들고 다섯을 추려, 앞의 기자 목소리까지 여섯을 이름 가리고 견줘 가장 사람 같은 것을 고름)
  m  대표 목소리(기본). 기준 소리는 공개 저장소에 없다. 환경 변수 OWNER_VOICE나 /home/claude/private_hcs/voice/owner.wav에서 읽고, 없으면 멈춘다
  n  글로 설명해 새로 만든 기자 목소리(voice/ref_n2.wav. 2027-01-02 밤에 다섯 후보를 가려 듣기로 두 번 견줘 고름), o  그 앞의 낮은 남자 목소리(voice/ref.wav), f  여자 목소리(voice/ref_f.wav). 모두 실제 사람의 것이 아니다
모델: Qwen3-TTS 1.7B Base(Apache 2.0). 받아쓰기: faster-whisper large-v3-turbo.
사용: python3 voice.py 대본.json 폴더 [n|e|o|f|m]. 대본은 [{"id": "1", "say": ["문장", "문장"], "tail": "a"}]. 숫자는 한글로 적는다.
한 대목을 두 번 읽혀 빠르기와 높이가 고르고 받아쓰기가 맞는 것을 고른다. 결과는 폴더/번호.wav, 폴더/timing.json"""
import os, sys, json, re, gc, ctypes, pathlib, subprocess, time, numpy as np, soundfile as sf
FILES = {"Qwen/Qwen3-TTS-12Hz-1.7B-Base": "config.json generation_config.json merges.txt model.safetensors preprocessor_config.json tokenizer_config.json vocab.json speech_tokenizer/config.json speech_tokenizer/configuration.json speech_tokenizer/model.safetensors speech_tokenizer/preprocessor_config.json", "mobiuslabsgmbh/faster-whisper-large-v3-turbo": "config.json model.bin preprocessor_config.json tokenizer.json vocabulary.json"}
def model(hf, ms):
    """받아 둔 것이 있으면 그것을 쓴다. 없으면 허깅페이스에서 파일을 하나씩 받고(3.8GB에 1분 안팎, 429면 쉬었다 다시), 그래도 안 되면 모델스코프에서 받는다(1초에 1MB라 느리다)"""
    from huggingface_hub import snapshot_download as h
    try: return h(hf, local_files_only=True)
    except Exception: pass
    d = pathlib.Path.home() / "tts" / hf.split("/")[1]; ok = True
    for f in FILES[hf].split():
        g = d / f; g.parent.mkdir(parents=True, exist_ok=True)
        if g.exists(): continue
        for k in range(8):
            c = subprocess.run(["curl", "-sSL", "--retry", "3", "-C", "-", "-o", str(g) + ".part", "-w", "%{http_code}", f"https://huggingface.co/{hf}/resolve/main/{f}"], capture_output=True, text=True).stdout[-3:]
            if c in ("200", "206"): os.replace(str(g) + ".part", g); break
            pathlib.Path(str(g) + ".part").unlink(missing_ok=True) if c == "429" else None; time.sleep(8 + 6 * k)
        else: ok = False; print("받지 못함:", f, c, flush=True); break
    if ok: return str(d)
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--break-system-packages", "modelscope"], check=True); from modelscope import snapshot_download as m; return m(ms)
H = pathlib.Path(__file__).resolve().parent; WHO = sys.argv[3] if len(sys.argv) > 3 else "m"; RT0 = "우유팩을 종이와 함께 버리면 안 됩니다. 이달부터 300세대 이상 아파트는 따로 모아야 합니다."
REF, HZ, RT = {"m": (pathlib.Path(os.environ.get("OWNER_VOICE", "/home/claude/private_hcs/voice/owner.wav")), 147, "태어난 해, 끝자리로 보는 나의 2027년이에요. 1월 22일, 보름달에 소원 빌기 좋은 띠예요. 2027년, 웃을 일 많은 출생연도예요. 우리 집엔 누가 있나요?"), "n": (H / "voice" / "ref_n2.wav", 178, "한국 이용자가 한 달 새 두 배로 늘었습니다. 어제까지는 일 위였는데, 하루 만에 순위가 뒤집혔습니다. 왜 그럴까요? 지금 바로 확인해 보시죠."), "o": (H / "voice" / "ref.wav", 118, RT0), "f": (H / "voice" / "ref_f.wav", 238, RT0), "e": (H / "voice" / "ref_e.wav", 105, "지수는 올랐는데, 내 계좌는 왜 그대로일까요? 숫자를 하나씩 뜯어봤습니다. 열 종목 가운데 일곱 종목은, 오히려 떨어졌거든요.")}[WHO]
PACE = 5.0 if WHO == "e" else 6.1  # 1초에 읽는 글자. 돈 소식은 천천히 읽는 쪽을 고른다
if __name__ == "__main__" and not REF.exists(): sys.exit(f"기준 소리가 없다: {REF}")
D = {"영": "0", "공": "0", "일": "1", "이": "2", "삼": "3", "사": "4", "오": "5", "육": "6", "칠": "7", "팔": "8", "구": "9"}
def pitch(x, sr):
    """목소리 높이의 가운데 값. 대목마다 높이가 크게 다르면 다른 사람처럼 들려 버린다"""
    import parselmouth; v = parselmouth.Sound(np.asarray(x, float), sr).to_pitch(time_step=.01, pitch_floor=60, pitch_ceiling=420 if WHO == "f" else 300).selected_array["frequency"]; v = v[v > 0]; return float(np.median(v)) if len(v) else 1.0
def speak(items, out, takes=2, seed=5):
    import torch; torch.set_num_threads(2)
    from qwen_tts import Qwen3TTSModel
    m = Qwen3TTSModel.from_pretrained(model("Qwen/Qwen3-TTS-12Hz-1.7B-Base", "Qwen/Qwen3-TTS-12Hz-1.7B-Base"), device_map="cpu", dtype=torch.bfloat16); p = m.create_voice_clone_prompt(ref_audio=str(REF), ref_text=RT)
    for e in items:
        ok = len(list(out.glob(f"{e['id']}_?.wav"))); n = len(key("".join(e["say"]))); cap = int(n / (3.3 if WHO == "e" else 4.4) * 12.5) + 24  # 1초에 12.5칸. 끝을 못 맺고 늘어지면 여기서 끊기고 버린다
        for k in range(6):
            if ok >= takes: break
            f = out / f"{e['id']}_{k}.wav"
            if f.exists(): continue
            torch.manual_seed(seed + 17 * k + 1000 * (len(e["id"]) % 7)); t = time.time(); w, sr = m.generate_voice_clone(text=" ".join(e["say"]), language="Korean", voice_clone_prompt=p, max_new_tokens=cap); L = len(w[0]) / sr; bad = L > cap / 12.5 - .3; off = abs(12 * np.log2(pitch(w[0], sr) / HZ)); bad = bad or off > 3.6; print(f.name, round(L, 1), "초, 만드는 데", round(time.time() - t), "높이 차이", round(off, 1), "버림" if bad else "", flush=True)
            if not bad: sf.write(f, w[0], sr); ok += 1
            del w; gc.collect(); ctypes.CDLL("libc.so.6").malloc_trim(0)  # 비운 메모리를 돌려줘야 느려지지 않는다(메모리 6GB 환경)
def trim(x, sr, th=.004):
    i = np.flatnonzero(np.abs(x) > th); return x[max(0, i[0] - int(.03 * sr)): i[-1] + int(.16 * sr)] if len(i) else x
def key(s): return re.sub(r"[^가-힣0-9a-zA-Z%]", "", s)
def dist(a, b):
    p = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        q = [i]
        for j, y in enumerate(b, 1): q.append(min(p[j] + 1, q[-1] + 1, p[j - 1] + (x != y)))
        p = q
    return p[-1]
def pick(items, out):
    import parselmouth
    from faster_whisper import WhisperModel
    M = WhisperModel(model("mobiuslabsgmbh/faster-whisper-large-v3-turbo", "mobiuslabsgmbh/faster-whisper-large-v3-turbo"), device="cpu", compute_type="int8"); T = {}
    for e in items:
        best = None; n = len(e["say"]); want = key("".join(e["say"]))
        for f in sorted(out.glob(f"{e['id']}_?.wav")):
            x, sr = sf.read(f); x = trim(x, sr); g = out / "t.wav"; sf.write(g, x, sr)
            a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "quiet", "-i", str(g), "-ar", "16000", "-ac", "1", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
            seg = list(M.transcribe(a, language="ko", beam_size=5, word_timestamps=True)[0]); ws = [w for s in seg for w in s.words]; txt = "".join(w.word for w in ws)
            v = parselmouth.Sound(str(g)).to_pitch(time_step=.01, pitch_floor=60, pitch_ceiling=420 if WHO == "f" else 300).selected_array["frequency"]; v = v[v > 0]; f0 = float(np.median(v)); wid = 12 * np.log2(np.percentile(v, 90) / np.percentile(v, 10)); rate = len(want) / (len(x) / sr)
            err = dist(re.sub(r"[0-9%]", "", key(txt)), re.sub("", "", want)) / len(want)
            tot = np.cumsum([len(key(s)) for s in e["say"]]) / len(want); L = len(x) / sr; gaps = [((b.start + a_.end) / 2, b.start - a_.end) for a_, b in zip(ws, ws[1:])]; cut = []
            W = [key(w.word) for w in ws]; acc = ""; pre = []
            for w in W: acc += w; pre.append(acc)
            for m in range(1, n):  # 문장 사이: 앞 문장까지의 원고와 받아쓰기가 가장 가까운 낱말 뒤, 비슷하면 쉼이 긴 자리
                a0 = key("".join(e["say"][:m])); k = min(range(len(pre) - 1), key=lambda k: dist(pre[k], a0) - 1.5 * gaps[k][1]) if len(pre) > 1 else 0; cut.append(round(float(gaps[k][0]) if gaps else tot[m - 1] * L, 2))
            sc = err * 4 + abs(rate - PACE) * .25 + abs(12 * np.log2(f0 / HZ)) * .16 + max(0, max([g_[1] for g_ in gaps] or [0]) - .75) - .06 * min(wid, 11);  # 높낮이가 살아 있는 쪽을 고른다
            print(f.name, "점수", round(sc, 2), "초당", round(rate, 1), "높이", round(f0), "폭", round(wid, 1), "어긋남", round(err, 2), cut, txt)
            if best is None or sc < best[0]: best = (sc, x, sr, cut, txt)
        sf.write(out / f"{e['id']}.wav", best[1], best[2]); T[e["id"]] = dict(len=len(best[1]) / best[2], cut=best[3], heard=best[4])
    (out / "t.wav").unlink(missing_ok=True); (out / "timing.json").write_text(json.dumps(T, ensure_ascii=False, indent=1))
if __name__ == "__main__":
    it = json.loads(pathlib.Path(sys.argv[1]).read_text()); o = pathlib.Path(sys.argv[2]); o.mkdir(parents=True, exist_ok=True); speak(it, o); gc.collect(); ctypes.CDLL("libc.so.6").malloc_trim(0); pick(it, o)
