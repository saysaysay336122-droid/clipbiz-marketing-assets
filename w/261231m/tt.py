# 틱톡 판: 오른쪽 단추 자리를 피해 표시와 긴 자막을 옮긴다. python3 tt.py reaper meeting
import sys, subprocess; from cut import *; import plan
def fix(L):
    o = []
    for it in L:
        t, x, y, z, c, k = it[:6]
        if t == "가상인물": x, y = min(x, 850), min(y, 820)
        elif t == "맛있다": x = 800
        elif F(k, z).getlength(t) > 800: z = int(z * 800 / F(k, z).getlength(t))
        o.append((t, x, y, z, c, k) + tuple(it[6:]))
    return o
for a in sys.argv[1:]:
    c = getattr(plan, a)(); n = c["name"] + "_tt"; c["name"] = n; c["subs"] = [(x, y, fix(L), f) for x, y, L, f in c["subs"]]; run(c, False)
    a0 = str(H / f"pub/{n}.mp4"); cv = str(H / f"pub/{n[:-3]}_cover2.jpg")  # 개인 계정은 표지를 따로 못 거니 맨 앞 두 칸(0.08초)에 표지를 둔다
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "24", "-t", "0.0834", "-i", cv, "-i", a0, "-filter_complex", "[0:v]scale=1080:1920,format=yuv420p,setsar=1[c];[1:v]setsar=1[b];[c][b]concat=n=2:v=1[v];[1:a]adelay=83:all=1[a]", "-map", "[v]", "-map", "[a]", "-map_metadata", "1", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", "24", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(T / f"{n}.mp4")], check=True)
    (T / f"{n}.mp4").replace(a0); print(n)
