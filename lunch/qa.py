"""완성한 소식 편을 올리기 전에 기계로 걸러 낸다. 하나라도 걸리면 예약하지 않는다.
사용: python3 qa.py data/번호.json [커밋]     build까지 끝낸 뒤에 돌린다. 커밋을 붙이면 저장소에 올라간 파일이 내 파일과 같은지도 본다.
결과는 qa/번호.json, 화면 모음은 qa/번호.jpg(검수자에게 보여 줄 것). 끝 값이 0이면 통과."""
import sys, json, re, pathlib, subprocess, difflib, tempfile, numpy as np, cv2, soundfile as sf
from PIL import Image
from lunch import F, tw
import news
H = pathlib.Path(__file__).resolve().parent; L, R = news.L, news.R
LEN = {"셋": (17, 29), "하나": (27, 57)}; YEAR = ("올해", "내년", "작년", "지난해", "재작년", "내후년"); BIZ = ("ansimclip", "hiclip", "clipmarket", "clipbiz.kr", "클립비즈", "안심클립", "하이클립", "클립마켓", "070-8098")
HYPE = ("충격", "속보", "대박", "난리", "경악", "필독", "레전드", "무조건", "100%", "역대급")
POST = ("ig", "fb", "fbc", "fbtitle", "threads", "tt", "ttitle")
def texts(e): return {**{k: e.get(k, "") for k in POST}, "yt제목": e.get("yt", {}).get("title", ""), "yt설명": e.get("yt", {}).get("text", ""), "yt댓글": e.get("yt", {}).get("q", "")}
def screen(e):
    o = []
    for p in e["items"] + [e["end"]]:
        o += p["head"] + [l for c in p["cap"] for l in c] + p.get("src", [])
        for q in p.get("panel", []): o += [q.get("title", "")] + [str(x) for r in q.get("rows", []) for x in r[:4]] + [str(x) for r in q.get("bars", []) for x in r[:2]] + [str(q.get("big", "")), str(q.get("note", ""))] + [str(x[1]) for x in q.get("dots", [])]
    return o
# 대표가 합격시킨 두 편(2027-01-02 그록 5, 태권도 학원비)을 잰 값에서 조금 여유를 둔 바닥. 낮추지 않는다. 못 맞추면 편수를 줄인다
BASE = dict(장면당=4.0, 첫움직임=.3, 움직임=.3, 밝기=(42, 92), 말빠르기=(6.7, 8.4), 비트레이트=3.0, 그림=3)
# 돈 소식은 천천히 읽고 어두운 남색 화면이라 말 빠르기, 장면 길이, 밝기만 따로 잰다(2027-01-03. 대표가 속도가 빠르다고 함). 나머지는 같다
BASE_WON = {**BASE, "장면당": 5.2, "밝기": (30, 92), "말빠르기": (5.2, 6.8)}
def floor(e, T, mv, lum, size):
    BASE = BASE_WON if e.get("corner") == "돈" else globals()["BASE"]
    f = []; I = e["items"] + [e["end"]]; n = sum(len(p["bg"]) for p in I); say = re.sub(r"[^가-힣]", "", "".join(s for p in I for s in p["say"])); sp = len(say) / max(1, T - 1.2); pn = sum(1 for p in e["items"] for q in p.get("panel", [])); br = size * 8 / T / 1e6; a, b = float(np.median(mv[:60])), float(np.median(mv)); v = dict(장면당=round(T / n, 1), 첫_움직임=round(a, 2), 움직임=round(b, 2), 밝기=round(lum), 말빠르기=round(sp, 1), 비트레이트=round(br, 1), 그림=pn)
    if T / n > BASE["장면당"]: f.append(f"기준보다 장면이 느리게 바뀐다: 한 장면 {T / n:.1f}초({BASE["장면당"]:.0f}초 안). 배경을 더 넣는다")
    if a < BASE["첫움직임"]: f.append(f"첫 2초가 기준보다 멈춰 있다({a:.2f}). 움직이는 사람이 나오는 배경으로 바꾼다")
    if b < BASE["움직임"]: f.append(f"전체 움직임이 기준보다 적다({b:.2f})")
    if not BASE["밝기"][0] <= lum <= BASE["밝기"][1]: f.append(f"화면 밝기 {lum:.0f}, 기준은 {BASE["밝기"][0]}~92")
    if not BASE["말빠르기"][0] <= sp <= BASE["말빠르기"][1]: f.append(f"말 빠르기 1초 {sp:.1f}자, 기준은 {BASE["말빠르기"][0]}~{BASE["말빠르기"][1]}")
    if br < BASE["비트레이트"]: f.append(f"화질이 기준보다 낮다({br:.1f}Mbps)")
    if pn < BASE["그림"]: f.append(f"표, 막대, 공식 화면이 {pn}개뿐이다. 셋은 있어야 한다")
    if not any("rows" in q or "bars" in q or "line" in q for p in e["items"] for q in p.get("panel", [])): f.append("순위 줄이나 막대가 하나도 없다")
    if not re.search(r"\d", " ".join(e["items"][0]["head"] + [l for c in e["items"][0]["cap"] for l in c] + [str(x) for q in e["items"][0].get("panel", []) for r in q.get("rows", []) + q.get("bars", []) + ([["", q["big"]]] if "big" in q else []) for x in r[1:4]])): f.append("첫 대목에 숫자가 없다")
    return f, v
def words(e):
    f = []; T = texts(e)
    for k, v in T.items():
        if not v.strip(): f.append(f"글이 비었다: {k}")
    lim = dict(threads=480, ig=1500, tt=1500, ttitle=85, fbtitle=60, yt제목=45, fb=1500)
    f += [f"글이 길다: {k} {len(T[k])}자(최대 {n})" for k, n in lim.items() if len(T[k]) > n]
    f += [f"해시태그가 여섯 개 이상: {k}" for k in T if T[k].count("#") > 5]
    a = "\n".join(T.values()) + "\n" + "\n".join(screen(e)) + "\n".join(s for p in e["items"] + [e["end"]] for s in p["say"])
    f += [f"해를 가리키는 말은 연도로: {w}" for w in YEAR if w in a] + [f"사업 이름과 연락처를 뺀다: {w}" for w in BIZ if w in a] + [f"부풀린 말: {w}" for w in HYPE if w in a and not (w == "100%" and e.get("corner") == "돈" and not re.search(r"100% ?(보장|확실|수익|안전)", a))]
    f += [f"합성 음성 안내가 없다: {k}" for k in ("ig", "fb", "tt", "yt설명") if "합성 음성" not in T[k]]
    first = {k: re.split(r"[\n.?]", T[k].strip())[0] for k in ("ig", "fb", "threads", "tt", "yt설명")}; K = list(first)
    f += [f"첫 문장이 닮았다: {x}, {y}" for i, x in enumerate(K) for y in K[i + 1:] if difflib.SequenceMatcher(None, first[x], first[y]).ratio() > .72]
    return f
# 돈 소식(corner "돈", 계정 '내 돈에 생긴 일')에만 더 막는 말. 규칙 문서 claude/규칙_내돈에생긴일.md 2절과 5절
MONEY = ("사세요", "파세요", "담으세요", "매수하세요", "매도하세요", "지금 사", "지금이 기회", "저점 매수", "추천주", "추천 종목", "급등주", "대장주", "수혜주", "목표가", "목표주가", "목표 주가", "떡상", "떡락", "폭등", "폭락", "수익 보장", "원금 보장", "돈 버는", "돈이 되는", "부자 되는", "리딩방", "오픈채팅", "멤버십", "HD현대", "현대중공업", "현대미포", "HD한국조선", "대통령", "여당", "야당", "민주당", "국민의힘", "사상자", "전사")
def money(e):
    if e.get("corner") != "돈": return []
    T = texts(e); a = "\n".join(T.values()) + "\n" + "\n".join(screen(e)) + "\n".join(s for p in e["items"] + [e["end"]] for s in p["say"]); f = [f"돈 소식에서 쓰지 않는 말: {w}" for w in MONEY if w in a]
    f += [f"권유가 아니라는 문장이 없다: {k}" for k in ("ig", "fb", "tt", "yt설명") if not re.search(r"권하는 (글|영상)이 아닙니다|권하지 않습니다", T[k])]
    if not any("권하" in x or "권유" in x for x in e["end"].get("foot", [])): f.append("끝 화면에 투자 권유가 아니라는 줄이 없다")
    if "전망" in a and len({x for x in re.findall(r"[가-힣A-Za-z]+(?:증권|은행|연구원|경제연구소|투자|캐피털)", a)}) < 3: f.append("전망을 다루면 기관 이름을 셋 이상 적는다")
    if not re.search(r"\d+만 원|\d+억", "\n".join(screen(e))): f.append("내 돈으로 바꾼 값(몇만 원, 몇억)이 화면에 없다")
    return f
def numbers(e):
    """화면과 글에 적은 수가 모두 facts에 있는지. facts는 [적은 수나 이름, 근거 한 줄, 주소] 줄이다"""
    F_ = e.get("facts", []); N = lambda t: {x.strip(",.") for x in re.findall(r"\d[\d,.]*", t)}; ok = set()
    for r in F_: ok |= N(r[0]) | N(r[1])
    ok |= N(e["day"]) | {str(r[0]) for p in e["items"] for q in p.get("panel", []) for r in q.get("rows", [])}
    a = "\n".join(screen(e) + [v for v in texts(e).values()]); miss = sorted(N(a) - ok, key=len)
    f = [] if F_ else ["facts가 비었다"]; f += [f"근거 줄이 없는 수: {miss}"] if miss else []
    f += [f"주소가 없는 근거: {r[0]}" for r in F_ if len(r) < 3 or not (str(r[2]).startswith("http") or (r[2] == "계산" and "=" in r[1]))]
    return f
def widths(e):
    f = []
    for p in e["items"]:
        for q in p.get("panel", []):
            if "title" in q and tw(q["title"], F("B", 42)) > R - L: f.append(f"표 제목이 길다: {q['title']}")
            for r in q.get("rows", []):
                x = (L + 96 if str(r[0]) else L + 28) + tw(r[1], F("B", 56)) + (20 + tw(r[2], F("S", 38)) if r[2] else 0)
                if x + 22 > R - 28 - tw(r[3], F("K", 62)): f.append(f"표 글자가 겹친다: {r[1]} {r[2]} {r[3]}")
            for r in q.get("bars", []):
                if L + 28 + tw(r[0], F("B", 56)) + 24 > R - 28 - tw(r[1], F("K", 60)): f.append(f"막대 글자가 겹친다: {r[0]} {r[1]}")
            if len(q.get("rows") or q.get("bars") or []) > 4: f.append("표는 네 줄까지")
    return f
def repeat(e):
    f, w = [], []; n = re.sub(r"\D", "", e["id"]); mine = {(b[0] if isinstance(b, list) else b) for p in e["items"] + [e["end"]] for b in p["bg"]} - {0}; h = " ".join(" ".join(p["head"]) for p in e["items"]); t = e["yt"]["title"]
    import datetime as D
    day = lambda s: D.date(2000 + int(s[:2]), int(s[2:4]), int(s[4:6])); reserve = e["id"][0] != "n"
    for q in sorted((H / "data").glob("[nrm]*.json")):
        if q.stem == e["id"]: continue
        x = json.loads(q.read_text()); m = re.sub(r"\D", "", x["id"])
        if not reserve and len(m) == 6 and not 0 <= (day(n) - day(m)).days <= 14: continue
        b = {(c[0] if isinstance(c, list) else c) for p in x["items"] + [x["end"]] for c in p["bg"]} & mine
        if b: w.append(f"{x['id']}와 같은 배경 {sorted(b)}")
        if b & {(c[0] if isinstance(c, list) else c) for c in e["items"][0]["bg"][:1]}: f.append(f"첫 장면 배경이 {x['id']}에서 쓴 것이다")
        if difflib.SequenceMatcher(None, t, x.get("yt", {}).get("title", "")).ratio() > .62 or difflib.SequenceMatcher(None, h, " ".join(" ".join(p["head"]) for p in x["items"])).ratio() > .6: f.append(f"{x['id']}와 소재나 제목이 닮았다")
    return f, w
def video(e):
    f, w, info = [], [], {}; v = H / "pub" / f"{e['id']}.mp4"; j = v.with_suffix(".jpg")
    if not v.exists() or not j.exists(): return ["완성 파일이 없다"], w, info
    P = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(v)], capture_output=True, text=True).stdout); vs = next(s for s in P["streams"] if s["codec_type"] == "video"); T = float(P["format"]["duration"]); info["길이"] = round(T, 1); lo, hi = LEN[e.get("kind", "셋")]
    if (vs["width"], vs["height"]) != (1080, 1920): f.append("크기가 1080x1920이 아니다")
    if not lo <= T <= hi: f.append(f"길이 {T:.1f}초, {lo}~{hi}초 밖")
    if Image.open(j).size != (1080, 1920): f.append("표지 크기")
    if v.stat().st_mtime < (H / "data" / f"{e['id']}.json").stat().st_mtime - 1: w.append("자료를 고친 뒤에 다시 만들지 않았다. 화면이나 대본을 고쳤으면 build부터 다시")
    c = cv2.VideoCapture(str(v)); fps = c.get(5); N = int(c.get(7)); prev = None; still = 0; S = []; k = 0
    shots = []
    try: marks = [x + .9 for p in news.timing(e, e.get("who", "n"))[0] for x in p[1]]
    except FileNotFoundError: marks = [T * (i + .5) / 12 for i in range(12)]  # 다른 자리에서 만든 편은 말소리 자료가 없어 고르게 뽑는다
    marks = sorted({round(min(m, T - .2), 2) for m in marks})
    mv, lu0, pg = [], [], None
    while True:
        ok, a = c.read()
        if not ok: break
        t = k / fps; g1 = cv2.resize(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), (108, 192), interpolation=cv2.INTER_AREA).astype(np.float32); lu0.append(float(g1.mean())); mv += [] if pg is None else [float(np.abs(g1 - pg).mean())]; pg = g1
        if k % 15 == 0:
            g = cv2.resize(a, (108, 192)).astype(np.float32); m = float(g.mean())
            if m < 10: f.append(f"{t:.1f}초 화면이 너무 어둡다")
            if prev is not None: still = still + 1 if float(np.abs(g - prev).mean()) < .15 else 0
            if still == 4: f.append(f"{t:.1f}초 화면이 멈췄다")
            prev = g
        if marks and t >= marks[0]: shots.append(Image.fromarray(a[..., ::-1]).resize((270, 480), Image.LANCZOS)); marks.pop(0)
        k += 1
    ff, info["기준과 견준 값"] = floor(e, T, np.array(mv), float(np.mean(lu0)), v.stat().st_size); f += ff
    (H / "qa").mkdir(exist_ok=True); n = 6; o = Image.new("RGB", (n * 276, 486 * -(-len(shots) // n)), "white"); [o.paste(s, (i % n * 276, i // n * 486)) for i, s in enumerate(shots)]; o.save(H / "qa" / f"{e['id']}.jpg", quality=88)
    import pyloudnorm as pl
    with tempfile.TemporaryDirectory() as d:
        g = f"{d}/a.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(v), "-ac", "1", g], check=True); x, sr = sf.read(g); lu = pl.Meter(sr).integrated_loudness(x); pk = 20 * np.log10(np.abs(x).max() + 1e-9); X = np.abs(np.fft.rfft(x)) ** 2; fr = np.fft.rfftfreq(len(x), 1 / sr); low = X[fr < 120].sum() / X.sum() * 100; info.update(음량=round(lu, 1), 최고=round(pk, 1), 저음=round(low, 1))
        if not -18.6 <= lu <= -14.4: f.append(f"음량 {lu:.1f}")
        if pk > -.6: f.append(f"최고 음량 {pk:.1f}dB")
        if low > 25: f.append(f"120Hz 아래가 {low:.0f}%")
        from faster_whisper import WhisperModel
        from voice import model
        a16 = np.frombuffer(subprocess.run(["ffmpeg", "-v", "quiet", "-i", str(v), "-ar", "16000", "-ac", "1", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
        q, _ = WhisperModel(model("mobiuslabsgmbh/faster-whisper-large-v3-turbo", "mobiuslabsgmbh/faster-whisper-large-v3-turbo"), device="cpu", compute_type="int8", cpu_threads=2).transcribe(a16, language="ko", beam_size=3, word_timestamps=True); W = [y for s in q for y in (s.words or [])]
    hear = "".join(y.word for y in W).strip(); info["들린 말"] = hear; z = lambda t: re.sub(r"[^가-힣]", "", t); say = [s for p in e["items"] + [e["end"]] for s in p["say"]]; ratio = difflib.SequenceMatcher(None, z(" ".join(say)), z(hear), autojunk=False).ratio(); info["대본과 닮은 정도"] = round(ratio, 2)
    if ratio < .74: f.append(f"받아쓴 말이 대본과 다르다({ratio:.2f})")
    if "구독" not in hear[-60:] or "팔로" not in hear[-60:]: f.append("끝에 구독, 팔로우 말이 들리지 않는다")
    gap = max([(b.start - a.end, a.end) for a, b in zip(W, W[1:])] or [(0, 0)]); info["가장 긴 쉼"] = round(gap[0], 2)
    if gap[0] > .95: f.append(f"{gap[1]:.1f}초에 {gap[0]:.1f}초 쉰다")
    if W and W[0].start > .8: f.append("첫 말이 늦다")
    return f, w, info
def remote(e, ref):
    f = []
    for x in ("mp4", "jpg"):
        u = f"https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/{ref}/lunch/pub/{e['id']}.{x}"; b = subprocess.run(["curl", "-sSfL", u], capture_output=True).stdout
        if b != (H / "pub" / f"{e['id']}.{x}").read_bytes(): f.append(f"저장소 파일이 내 파일과 다르다: {x}")
    return f
if __name__ == "__main__":
    e = json.loads(pathlib.Path(sys.argv[1]).read_text()); fail = news.check(e) + words(e) + money(e) + numbers(e) + widths(e); a, warn = repeat(e); fail += a; b, w, info = video(e); fail += b; warn += w
    if len(sys.argv) > 2: fail += remote(e, sys.argv[2]); info["커밋"] = sys.argv[2]
    (H / "qa").mkdir(exist_ok=True); (H / "qa" / f"{e['id']}.json").write_text(json.dumps(dict(통과=not fail, 걸린_것=fail, 살필_것=warn, **info), ensure_ascii=False, indent=1))
    print("통과" if not fail else "걸림"); [print(" 고칠 것:", x) for x in fail]; [print(" 살필 것:", x) for x in warn]; print(json.dumps(info, ensure_ascii=False)); sys.exit(1 if fail else 0)
