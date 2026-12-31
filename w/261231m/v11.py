# 우리 식구는 몇 점, 이어지는 판(7.0초). 그림과 표는 v10과 같고, 음악과 이음매만 바꿨다. 사용: python3 v11.py A|B
import sys, subprocess, pathlib, numpy as np, cv2
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "261231v"))
import v10
from v10 import art, layer, W, HH, FPS, SPLIT, PEND
TOT = 7.0; HERE = pathlib.Path(__file__).parent; M = pathlib.Path("/home/claude/wk/mus")
def frame(t, a, l, fl):
    z = 1 + .022 * (1 - np.cos(2 * np.pi * t / TOT)); w = 1080 / z; h = 700 / z; cx, cy = 590, 402 + 350
    A = np.float32([[z, 0, W / 2 - z * cx], [0, z, 350 - z * cy]]); top = cv2.warpAffine(a, A, (W, 700), flags=cv2.INTER_LINEAR)
    fr = np.zeros((HH, W, 3), np.uint8); fr[:700] = top; bs = a.shape[0] - 320; fr[PEND - 60:] = cv2.resize(a[bs:, 0:1180], (W, 293), interpolation=cv2.INTER_AREA)[-(HH - PEND + 60):]
    g = np.linspace(.5, 1, 400)[:, None, None]; fr[:400] = (fr[:400] * g).astype(np.uint8)
    sn = fr[:SPLIT - 6].copy(); H0 = SPLIT + 10
    for x, y, s, k, ph in fl: cv2.circle(sn, (int(x + 14 * np.sin(2 * np.pi * k * t / TOT + ph)), int((y + H0 * t / TOT) % H0) - 8), int(s), (255, 255, 255), -1, cv2.LINE_AA)
    fr[:SPLIT - 6] = cv2.addWeighted(sn, .7, fr[:SPLIT - 6], .3, 0)
    al = l[..., 3:].astype(np.float32) / 255; fr = (fr * (1 - al) + l[..., :3] * al).astype(np.uint8); r = int(t / .875) - 1
    if r >= 0:
        u = (t % .875) / .875; q = min(1, u / .15, (1 - u) / .2); y0 = SPLIT + 34 + 126 * r; c = fr[y0:y0 + 126].copy(); cv2.rectangle(c, (36, 2), (1044, 124), (214, 60, 40), 8); fr[y0:y0 + 126] = cv2.addWeighted(c, q, fr[y0:y0 + 126], 1 - q, 0)
    return fr
if __name__ == "__main__":
    k = sys.argv[1]; a, l = np.asarray(art()), np.asarray(layer()); rg = np.random.default_rng(3); fl = [(rg.uniform(0, W), rg.uniform(0, 560), rg.uniform(3, 7), int(rg.integers(1, 3)), rg.uniform(0, 6)) for _ in range(46)]
    wav, out = M / f"{k}.wav", HERE / f"score_{k}.mp4"; subprocess.run([sys.executable, str(HERE / "loop_music.py"), k, str(wav)], check=True)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostats", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    n = int(round(TOT * FPS))
    for f in range(n): p.stdin.write(frame(f / FPS, a, l, fl).tobytes())
    p.stdin.close(); p.wait(); print(out, n)
