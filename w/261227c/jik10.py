# 인스타 직언 자리 세 편(2026-12-27): 아빠, 막내, 잘 들어 주는 친구. 렌더러는 w/261224c/jik7.py. 사용: python3 jik10.py time | still | build [ID ..]
import sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "261224c"))
_a, sys.argv = sys.argv, ["jik10", "none"]
import jik7 as j
sys.argv = _a
j.J = H / "jikf"; j.T = j.J / "tmp"; j.P = j.J / "pub"; j.narr.TMP = j.T
A, S_, N, C, D, K, U = j.A, j.S_, j.N, j.C, j.D, j.K, j.U
E = {
 "F01_dad": dict(src="f", tag="우리 아빠", rows=[
  (1, "아빠들, 나는 됐다는 말,", "", D), (1, "오늘도 했죠?", "", "N0106"),
  (2, "외식하자면 배부르다 하고,", "외식하자면\n*배부르다* 하고", "N0202"), (2, "남은 건 또 다 먹었고요.", "남은 건 또\n*다 먹었고요*", "8051382"),
  (3, "사주에서는 아빠를 편재라고 불러요.", "사주에서는 아빠를\n*편재*라고 불러요", N), (3, "재물과 같은 글자라, 늘 지갑부터 열어요.", "*재물과 같은 글자*라\n늘 지갑부터 열어요", None),
  (4, "한 수 드릴게요.", "한 수 드릴게요", C), (4, "이번 주 하루는, 지갑 말고 숟가락부터 들어요.", "하루는 지갑 말고\n*숟가락부터* 들어요", None),
  (5, "아빠한테 보내고,", "아빠한테 *보내고*", "FLW17"), (5, "이번엔 내가 산다고 하세요.", "이번엔 *내가 산다*고\n하세요", S_)]),
 "F02_youngest": dict(src="f", tag="우리 집 막내", rows=[
  (1, "막내들, 아직도 심부름은,", "", K), (1, "내 몫이죠?", "", "N0119"),
  (2, "의견 말하면 어리다 하고,", "의견 말하면\n*어리다* 하고", "N0207"), (2, "물 떠 올 땐 다 컸다고 하고요.", "물 떠 올 땐\n*다 컸다*고 하고요", "W14"),
  (3, "사주에서는 형제를 비견이라고 불러요.", "사주에서는 형제를\n*비견*이라고 불러요", N), (3, "어깨를 나란히 한다는 뜻이에요.", "*어깨를 나란히*\n한다는 뜻이에요", None),
  (4, "한 수 드릴게요.", "한 수 드릴게요", C), (4, "이번 설엔, 심부름 말고 메뉴를 정해 봐요.", "이번 설엔 심부름 말고\n*메뉴를* 정해 봐요", None),
  (5, "우리 집 막내한테 보내 주세요.", "우리 집 막내한테\n*보내 주세요*", S_), (5, "물은 내가 뜬다고요.", "물은 *내가* 뜬다고요", "N0131")]),
 "F03_listener": dict(src="f", tag="잘 들어 주는 친구", rows=[
  (1, "친구 고민은 다 들어 주고,", "", U), (1, "내 고민은 삼켰죠?", "", "N0107"),
  (2, "잘 들어 주는 사람이라고만 하고,", "*잘 들어 주는 사람*\n이라고만 하고", "N0128"), (2, "너는 어떠냐는 말은 없었고요.", "*너는 어떠냐*는 말은\n없었고요", "W05"),
  (3, "사주에서는 듣는 힘을 물로 봐요.", "사주에서는 *듣는 힘*을\n물로 봐요", N), (3, "담기만 하면, 넘치는 게 물이고요.", "담기만 하면\n*넘치는 게* 물이고요", None),
  (4, "한 수 드릴게요.", "한 수 드릴게요", C), (4, "오늘은 먼저, 나도 할 말 있다고 해 봐요.", "오늘은 먼저\n*나도 할 말 있다*고 해 봐요", None),
  (5, "내 얘기 다 들어 준 친구한테,", "내 얘기 다 들어 준\n친구한테", "FLW04"), (5, "너는 어때, 하고 보내 주세요.", "*너는 어때?* 하고\n보내 주세요", S_)]),
}
HK = {"F01_dad": "나는 됐다는 말\n*오늘도* 했죠?", "F02_youngest": "아직도 심부름은\n*내 몫*이죠?", "F03_listener": "친구 고민은 다 듣고\n*내 고민은* 삼켰죠?"}
for k in E: E[k]["rows"] = [(r[0], r[1], HK[k] if r[0] == 1 else r[2], r[3]) for r in E[k]["rows"]]
j.E = E


def prep():
    vw = j.J / "f_voice.wav"
    if not vw.exists():
        (j.T / "Jf_tts.mp3").write_bytes((j.J / "f.mp3").read_bytes()); j.narr.voice(dict(id="Jf", brand="hcs"), None); (j.T / "Jf_voice.wav").rename(vw)
    seg = j.align(vw, [r[1] for k in E for r in E[k]["rows"]] + [j.ENDT]); i, out = 0, {}
    for k in E: n = len(E[k]["rows"]); out[k] = seg[i:i + n]; i += n
    out["end_f"] = seg[-1]; j.json.dump(out, open(j.J / "timing.json", "w")); return out


if __name__ == "__main__":
    m = sys.argv[1]
    if m == "time":
        t = prep()
        for k in E: print(k, [(round(a - t[k][0][0], 2), round(b - t[k][0][0], 2), r[1][:7]) for (a, b), r in zip(t[k], E[k]["rows"])])
    if m == "still":
        L = []
        for k in E:
            nm = None
            for i, r in enumerate(E[k]["rows"]):
                nm = r[3] or nm; fr = j.view(j.base(nm), nm, .5, 2, False); fr = j.blend(j.blend(fr, j.virt()), j.cap(E[k], i))
                if r[0] == 1: fr = j.blend(fr, j.top(E[k]))
                L.append(j.cv2.resize(fr, (198, 352), interpolation=j.cv2.INTER_AREA))
        j.Image.fromarray(j.np.vstack([j.np.hstack(L[i:i + 10]) for i in range(0, len(L), 10)])).save("/tmp/jik10.jpg", quality=85)
    if m == "build":
        for k in sys.argv[2:] or E: j.build(k)
