# 인스타 직언 1월 첫 주 3편(2026-12-27). 렌더러는 w/261224c/jik7.py. 사용: python3 jik8.py time | still ID.. | build [ID ..]
import sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "261224c"))
_a, sys.argv = sys.argv, ["jik8", "none"]
import jik7 as j
sys.argv = _a
j.J = H / "jik"; j.T = j.J / "tmp"; j.P = j.J / "pub"; j.narr.TMP = j.T
A, S_, N, C, D, K, U = j.A, j.S_, j.N, j.C, j.D, j.K, j.U
E = {
 "D01_ox": dict(src="c", tag="소띠", yrs="61, 73, 85, 97년생", rows=[
  (1, "소띠분들, 남들 다 옮길 때,", "", A), (1, "혼자 그 자리 지켰죠?", "", "W05"),
  (2, "묵묵하다는 칭찬은 들었는데,", "*묵묵하다는 칭찬*은\n들었는데", "N1229"), (2, "달라진 건 별로 없고요.", "달라진 건\n*별로 없고요*", "N0104"),
  (3, "이천이십칠년은 소띠와 마주 보는 해예요.", "2027년은 소띠와\n*마주 보는* 해예요", N), (3, "자리를 바꾸는 움직임으로 풀어요.", "*자리를 바꾸는*\n움직임으로 풀어요", None),
  (4, "한 수 드릴게요.", "한 수 드릴게요", C), (4, "내가 하는 일을, 종이 한 장에 다 적어 봐요.", "내가 하는 일을\n*종이 한 장*에 적어요", None),
  (5, "그 자리 지킨 소띠한테, 보내 주세요.", "그 자리 지킨 소띠한테\n*보내 주세요*", S_)]),
 "D02_tiger": dict(src="c", tag="호랑이띠", yrs="62, 74, 86, 98년생", rows=[
  (1, "호랑이띠분들, 잘된 건 다 같이 한 거고,", "", K), (1, "안된 건 내 탓이었죠?", "", "N0128"),
  (2, "일은 내가 다 했는데,", "일은 *내가* 다 했는데", "N0105"), (2, "이름은 맨 끝에 적혀 있고요.", "이름은 *맨 끝에*\n적혀 있고요", "N0112"),
  (3, "이천이십칠년은 호랑이띠와 부딪히지 않는 해예요.", "2027년은 호랑이띠와\n*부딪히지 않는* 해예요", N), (3, "숨은 일을 꺼내 보이기 좋은 해로 풀어요.", "숨은 일을 *꺼내 보이기*\n좋은 해로 풀어요", None),
  (4, "한 수 드릴게요.", "한 수 드릴게요", C), (4, "이번 주에 한 일 세 줄, 윗사람한테 먼저 보내요.", "이번 주에 한 일 *세 줄*\n윗사람한테 먼저 보내요", None),
  (5, "말없이 다 해낸 호랑이띠한테, 보내 주세요.", "말없이 다 해낸 호랑이띠\n*그 사람한테 보내 주세요*", S_)]),
 "D03_goat": dict(src="c", tag="양띠", yrs="67, 79, 91, 03년생", rows=[
  (1, "양띠분들, 거절 문자,", "", U), (1, "썼다가 지웠죠?", "", "N0125"),
  (2, "결국 좋아요라고 보내고,", "결국 *좋아요*라고\n보내고", "FLW15"), (2, "약속 날까지 후회하고요.", "약속 날까지\n*후회하고요*", "N0209"),
  (3, "이천이십칠년은 양띠 본인의 해예요.", "2027년은\n*양띠 본인의 해*예요", N), (3, "남 일정보다, 내 일정이 먼저인 해로 풀어요.", "남 일정보다 *내 일정*이\n먼저인 해로 풀어요", None),
  (4, "한 수 드릴게요.", "한 수 드릴게요", C), (4, "이번 주 약속 하나는, 다음에 보자고 보내요.", "이번 주 약속 하나는\n*다음에 보자*고 보내요", None),
  (5, "거절 못 하는 양띠한테, 보내 주세요.", "거절 못 하는 양띠한테\n*보내 주세요*", S_)]),
}
HK = {"D01_ox": "남들 다 옮길 때\n*혼자 그 자리* 지켰죠?", "D02_tiger": "잘된 건 다 같이\n안된 건 *내 탓*이었죠?", "D03_goat": "거절 문자\n*썼다가 지웠죠?*"}
for k in E: E[k]["rows"] = [(r[0], r[1], HK[k] if r[0] == 1 else r[2], r[3]) for r in E[k]["rows"]]
j.E = E


def prep():
    vw = j.J / "c_voice.wav"
    if not vw.exists():
        (j.T / "Jc_tts.mp3").write_bytes((j.J / "c.mp3").read_bytes()); j.narr.voice(dict(id="Jc", brand="hcs"), None); (j.T / "Jc_voice.wav").rename(vw)
    seg = j.align(vw, [r[1] for k in E for r in E[k]["rows"]] + [j.ENDT]); i, out = 0, {}
    for k in E: n = len(E[k]["rows"]); out[k] = seg[i:i + n]; i += n
    out["end_c"] = seg[-1]; j.json.dump(out, open(j.J / "timing.json", "w")); return out


if __name__ == "__main__":
    m = sys.argv[1]
    if m == "time":
        t = prep()
        for k in E: print(k, [(round(a - t[k][0][0], 2), round(b - t[k][0][0], 2), r[1][:9]) for (a, b), r in zip(t[k], E[k]["rows"])])
    if m == "still":
        L = []
        for k in sys.argv[2:] or E:
            ep, *_ = j.plan(k); nm = None
            for i, r in enumerate(ep["rows"]):
                nm = r[3] or nm; fr = j.view(j.base(nm), nm, .5, 2, False); fr = j.blend(j.blend(fr, j.virt()), j.cap(ep, i))
                if r[0] == 1: fr = j.blend(fr, j.top(ep))
                L.append(j.cv2.resize(fr, (270, 480), interpolation=j.cv2.INTER_AREA))
        j.Image.fromarray(j.np.vstack([j.np.hstack(L[i:i + 9]) for i in range(0, len(L), 9)])).save("/tmp/jik8.jpg", quality=88)
    if m == "build":
        for k in sys.argv[2:] or E: j.build(k)
