# 예약해 둔 옛말 두 편(손톱, 문지방)에 연재 이름을 넣고 마지막 화면을 홍책사 얼굴 화면으로 바꾼다. 앞부분 그림과 글은 w/261230 그대로다.
import subprocess, sys
import folk10 as K
from folk10 import np, cv2, W, HH, H, E, X, TAG, put, text, kb, endcard, endtext, Image
TAG = text([("홍책사 옛말 풀이", 146, 40, K.GO, K.SB, -1)])
def do(n, c, end, off=()):
    src = H.parent / f"261230/pub/{n}.mp4"; tot = c + E; N = int(tot * 30); ec = kb(endcard(), E, 1.0, 1.03, 540, 400); tx = text(endtext(*end)); sil, out = H / f"tmp/{n}_s.mp4", H / f"pub/{n}.mp4"
    r = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(src), "-t", str(c + X), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", str(sil)], stdin=subprocess.PIPE); last = None
    for k in range(N):
        t = k / 30
        if t < c - .02:
            f = np.frombuffer(r.stdout.read(W * HH * 3), np.uint8).reshape(HH, W, 3).copy()
            if not any(a <= t < b for a, b in off): put(f, TAG, 9)
            last = f; 
            if k == 60: Image.fromarray(f).save(H / f"pub/{n}_cover.jpg", quality=93)
        else:
            g = np.ascontiguousarray(ec(t - c if t > c else 0)).copy(); put(g, tx, max(0, t - c)); e = min(1, max(0, (t - c) / X)); f = cv2.addWeighted(last, 1 - e, g, e, 0) if e < 1 else g
        p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait(); r.kill()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(sil), "-i", str(src), "-filter_complex", f"[1:a]atrim=0:{tot},afade=t=out:st={tot - .8}:d=0.8[o]", "-map", "0:v", "-map", "[o]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-map_metadata", "-1", "-movflags", "+faststart", str(out)], check=True); print(n, round(tot, 2))
do("nail2027", 23.6, ("밤에 손톱 깎는 식구에게", "옛말 하나 더"), off=[(18.9, 23.6)])
do("sill2027", 20.8, ("부모님께 보내 드릴", "옛말 하나 더"))
