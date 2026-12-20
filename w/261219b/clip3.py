# 클립비즈 다섯 편 만들기: w/261213/narr.py를 그대로 쓰고 대본과 실사 자리만 바꾼다. 사용: python3 clip3.py [ID ...]
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "261213"))
import narr  # noqa: E402
sys.path.insert(0, str(HERE))
from scripts3 import SPECS  # noqa: E402
import shutil, subprocess  # noqa: E402
narr.STOCK = Path("/home/claude/v2/stock")
narr.TMP, narr.OUT = HERE / "tmp", HERE / "pub"
for k in sys.argv[1:] or list(SPECS):
    sp = SPECS[k]
    shutil.copy(HERE / "voice" / f"{k}.mp3", narr.TMP / f"{k}_tts.mp3")
    out, info = narr.build(sp, "")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "0.7", "-i", str(out), "-frames:v", "1", "-q:v", "3", str(narr.OUT / f"{k}_cover.jpg")], check=True)
    print(k, info, flush=True)
