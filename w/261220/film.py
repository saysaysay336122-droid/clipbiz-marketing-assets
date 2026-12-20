# 화면을 시간에 따라 그려 영상으로 만든다. 달라진 프레임만 다시 찍는다.
import subprocess, sys
from pathlib import Path


def film(html, total, out, tmp, fps=30):
    from playwright.sync_api import sync_playwright
    tmp = Path(tmp); tmp.mkdir(parents=True, exist_ok=True)
    for f in tmp.glob("*.jpg"):
        f.unlink()
    n = int(round(total * fps)); lst = []; last = None; cur = None; shots = 0
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        p = b.new_page(viewport={"width": 1080, "height": 1920})
        p.set_content(html); p.wait_for_timeout(300)
        for i in range(n):
            s = p.evaluate("t=>render(t)", i / fps)
            if s != last:
                cur = tmp / f"{i:05d}.jpg"; p.screenshot(path=str(cur), type="jpeg", quality=94); last = s; shots += 1
            lst.append(cur)
        b.close()
    t = tmp / "l.txt"
    with open(t, "w") as f:
        for c in lst:
            f.write(f"file '{c}'\nduration {1 / fps:.6f}\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(t), "-vf", f"fps={fps},format=yuv420p", "-frames:v", str(n),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", str(out)], check=True)
    return shots
