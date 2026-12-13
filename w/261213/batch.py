# 음성 내려받기와 전체 렌더(2026-12-13). 사용: python3 batch.py [id ...]
import json, sys, time, urllib.request, traceback
from pathlib import Path
import narr, tbl, scripts, tables
HERE = Path(__file__).resolve().parent
m = json.load(open(HERE / "jobmap.json"))
B = "https://cdn.aistudio.dropshot.io/public/jobs/prod/{}/output/{}"
ids = sys.argv[1:] or list(m)


def url_for(job):
    for name in ("output_0.mp3", "output_0_source.mp3"):
        u = B.format(job, name)
        try:
            urllib.request.urlopen(urllib.request.Request(u, method="HEAD"), timeout=20)
            return u
        except Exception:
            pass
    return None


for k in ids:
    t0 = time.time()
    try:
        u = None
        for _ in range(10):
            u = url_for(m[k])
            if u:
                break
            time.sleep(6)
        if not u:
            print("NOURL", k, flush=True)
            continue
        if k in scripts.SPECS:
            out, info = narr.build(scripts.SPECS[k], u)
            print("OK", k, info["total"], round(time.time() - t0), flush=True)
        else:
            tb = tables.TABLES[k]
            vw = tbl.voice(tb, u)
            total = tbl.render_video(tb, vw, tbl.OUT / f"{k}.mp4")
            print("OK", k, round(total, 2), round(time.time() - t0), flush=True)
    except Exception:
        print("FAIL", k, flush=True)
        traceback.print_exc()
