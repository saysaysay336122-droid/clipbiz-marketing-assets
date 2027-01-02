"""우리 집 교통 상황: 집 평면도를 도로 지도처럼 그리고 교통 정보 말투로 집안 사정을 전한다. 한 점은 처음부터 끝까지 쉬지 않고 움직인다.
사용: python3 traffic.py still|build am|seol|night      목소리는 lunch/voice.py로 만든 am/, seol/ 폴더를 쓴다"""
import sys, json, pathlib, subprocess, numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
H = pathlib.Path(__file__).resolve().parent; LU = H.parent.parent / "lunch"; sys.path.insert(0, str(LU))
from three import chain, tempo
W, HH, FPS, SR, SS = 1080, 1920, 30, 48000, 2
F = lambda n, s: ImageFont.truetype(str(LU / "font" / f"Pretendard-{n}.otf"), s)
BG, FLOOR, WALL, FURN, INK = (221, 226, 231), (252, 252, 250), (74, 82, 92), (206, 211, 217), (28, 32, 38); G, Y, RD = (46, 168, 92), (246, 178, 28), (222, 56, 46); NAVY = (36, 56, 150); TEMPO = 1.1
DAY = dict(bg=BG, stripe=BG, shadow=(196, 202, 209), floor=FLOOR, wall=WALL, furn=FURN, fill=(245, 246, 246), room=(136, 144, 154), edge=(255, 255, 255), ink=NAVY, lab=INK, labt=(255, 255, 255), tv=(120, 128, 138))
NIGHT = dict(bg=(17, 21, 31), stripe=(17, 21, 31), shadow=(9, 11, 17), floor=(43, 50, 66), wall=(138, 148, 166), furn=(84, 93, 112), fill=(50, 58, 75), room=(160, 168, 186), edge=(60, 69, 88), ink=(255, 205, 92), lab=(246, 244, 236), labt=INK, tv=(70, 78, 94))
SC = {}
SC["am"] = dict(name=["우리 집 교통 상황", "평일 오전 7시 20분"],
 floor=[(60, 480, 1020, 1290)], rooms=[("안방", 150, 530), ("욕실", 566, 660), ("막내방", 660, 520), ("거실", 120, 1250), ("주방", 962, 1262), ("현관", 952, 866)],
 walls=[((60, 480), (1020, 480)), ((1020, 480), (1020, 770)), ((1020, 850), (1020, 1290)), ((1020, 1290), (60, 1290)), ((60, 1290), (60, 480)), ((400, 480), (400, 700)), ((400, 780), (400, 796)), ((60, 796), (400, 796)), ((600, 480), (600, 740)), ((400, 690), (458, 690)), ((532, 690), (600, 690)), ((600, 740), (698, 740)), ((778, 740), (1020, 740)), ((880, 740), (880, 766)), ((880, 852), (880, 888)), ((720, 888), (1020, 888)), ((560, 1150), (560, 1290))],
 furn=[("bed", 84, 560, 250, 690), ("bath", 412, 492, 440, 640), ("wc", 556, 560, 592, 600), ("bedv", 840, 500, 1000, 620), ("desk", 620, 660, 680, 726), ("sofa", 80, 930, 150, 1190), ("rug", 210, 960, 420, 1160), ("tv", 530, 960, 544, 1120), ("counter", 740, 900, 1006, 950), ("counter", 956, 950, 1006, 1240), ("table", 690, 1060, 850, 1170)],
 roads=[([(300, 742), (400, 744), (495, 746)], RD), ([(495, 560), (495, 746)], RD), ([(495, 746), (600, 792), (738, 808), (1040, 810)], G), ([(900, 640), (738, 650), (738, 808)], Y), ([(495, 746), (440, 870), (320, 920), (180, 920)], G), ([(440, 870), (620, 1000), (900, 1000), (900, 1215), (640, 1215), (620, 1000)], G)],
 still=[("첫째", (495, 572)), ("둘째", (495, 728)), ("할머니", (426, 745)), ("막내", (925, 560))],
 mover=dict(name="아빠", line=3, path=[(1045, 810), (738, 808), (600, 792), (495, 790), (410, 752), (330, 742)], wait=(1120, 810)),
 loop=[(620, 1000), (900, 1000), (900, 1215), (640, 1215)], who="엄마", since="오전 6시부터", spots=[(900, 1000), (640, 1215), (900, 1215), (620, 1000), (240, 910), (330, 742), (738, 660), (980, 810), (200, 1230), (495, 740), (440, 870)],
 cams=[(540, 885, 1), (500, 680, 1.75), (850, 650, 1.6), (720, 780, 1.5), (770, 1080, 1.7), (540, 885, 1)],
 led=[["출근 시간대", "전 구간 혼잡"], ["화장실 앞", "두 명이 밀려 있습니다"], ["안에서 물소리는", "나지 않습니다"], ["막내가 일어났다고", "다섯 번 대답했습니다"], ["이동은", "확인되지 않았습니다"], ["아빠가 차 키를 찾으러", "되돌아오고 있습니다"], ["차 키는", "주머니에 있습니다"], ["주방 방면은", "특이 사항 없습니다"], ["6시부터 한 대가", "계속 다니고 있습니다"], ["엄마입니다"]])
SC["seol"] = dict(name=["큰집 교통 상황", "설날 오전 10시"],
 floor=[(60, 480, 1020, 1290)], rooms=[("큰방", 120, 522), ("화장실", 560, 660), ("작은방", 660, 522), ("거실", 300, 1262), ("주방", 962, 1262), ("현관", 556, 1262)],
 walls=[((60, 480), (1020, 480)), ((1020, 480), (1020, 1290)), ((1020, 1290), (510, 1290)), ((430, 1290), (60, 1290)), ((60, 1290), (60, 480)), ((420, 480), (420, 690)), ((60, 712), (260, 712)), ((340, 712), (420, 712)), ((420, 690), (470, 690)), ((548, 690), (600, 690)), ((600, 480), (600, 712)), ((600, 712), (740, 712)), ((820, 712), (1020, 712)), ((640, 880), (1020, 880)), ((640, 880), (640, 940)), ((640, 1130), (640, 1290))],
 furn=[("chest", 80, 560, 130, 690), ("bath", 432, 492, 458, 640), ("wc", 556, 560, 592, 600), ("rug", 760, 540, 980, 660), ("sofa", 80, 900, 160, 1170), ("tv", 596, 960, 610, 1110), ("table", 290, 1010, 480, 1110), ("counter", 740, 894, 1006, 940), ("counter", 956, 940, 1006, 1240), ("table", 720, 1060, 850, 1160)],
 roads=[([(510, 560), (510, 752), (260, 758)], RD), ([(510, 752), (780, 770), (960, 776)], G), ([(780, 770), (780, 640)], G), ([(470, 1300), (470, 1180), (540, 1000), (510, 752)], Y), ([(210, 800), (210, 1200)], RD), ([(540, 1000), (700, 1000), (900, 1000), (900, 1210), (690, 1210), (700, 1000)], G), ([(300, 900), (560, 900)], G)],
 shoes=(470, 1215, 23), barrier=[(210, 850), (210, 1000), (210, 1150)],
 still=[("고모부", (510, 572)), ("", (510, 726)), ("", (456, 754)), ("", (406, 756)), ("", (356, 757)), ("", (306, 758)), ("", (256, 758)), ("큰아버지", (122, 1030)), ("어른", (300, 900)), ("아이", (430, 900)), ("엄마", (560, 900))], money=[((300, 900), (430, 900)), ((430, 900), (560, 900))],
 loop=[(700, 1000), (900, 1000), (900, 1210), (690, 1210)], who="큰엄마", since="새벽 5시부터", spots=[(900, 1000), (690, 1210), (900, 1210), (700, 1000), (400, 990), (540, 1000), (470, 1170), (220, 760), (780, 660), (510, 760), (230, 1180), (960, 776)],
 cams=[(540, 885, 1), (430, 690, 1.7), (480, 1130, 1.75), (250, 1010, 1.7), (440, 900, 1.9), (790, 1080, 1.7), (540, 885, 1)],
 led=[["설날 오전 10시", "전 구간 혼잡"], ["화장실 앞", "여섯 명이 밀려 있습니다"], ["안에 계신 분은 20분째", "다 됐다고만 합니다"], ["신발 스물세 켤레가 쏟아져", "한 개 차로만 열려 있습니다"], ["소파 구간은", "전면 통제입니다"], ["큰아버지가 주무시는데", "텔레비전을 끄면 깨십니다"], ["세뱃돈은 어른에서", "아이 방면으로 원활합니다"], ["아이에서 엄마 방면은", "더 원활합니다"], ["주방 방면은", "특이 사항 없습니다"], ["새벽 5시부터 한 대가", "계속 다니고 있습니다"], ["큰엄마입니다"]])
SC["am"]["node"] = dict(a=(900, 1215), b=(800, 990), c=(955, 1005), d=(650, 1215), t=(620, 1000), j=(440, 870), p=(495, 746), q=(600, 792), r=(738, 808), e=(975, 810), m=(738, 660), n=(870, 645), l=(240, 905), o=(200, 1228), w=(470, 1240), x=(330, 742), y=(230, 655))
SC["am"]["edge"] = "ab bc ca ad dt tb tj jp pq qr re rm mn jl lo ow wt px xy jw"
SC["seol"]["node"] = dict(a=(900, 1210), b=(800, 990), c=(955, 1000), d=(690, 1210), t=(700, 1000), j=(545, 985), p=(510, 752), q=(260, 758), r=(780, 772), e=(960, 776), m=(780, 645), l=(400, 975), o=(250, 1150), w=(470, 1180), x=(300, 690), y=(230, 600))
SC["seol"]["edge"] = "ab bc ca ad dt tb tj jl jw jp pr re rm lq lo ow pq qx xy lw"
SC["am"]["seg"] = {"첫째": 1, "둘째": 1, "할머니": 1, "막내": 2, "아빠": 3}
SC["seol"]["seg"] = {"고모부": 1, "큰아버지": 3, "어른": 4, "아이": 4, "엄마": 4}
SC["night"] = dict(name=["우리 집 교통 상황", "밤 11시 40분"], night=True, cover=2, floor=SC["am"]["floor"], rooms=SC["am"]["rooms"], walls=SC["am"]["walls"], furn=SC["am"]["furn"] + [("bath", 964, 962, 1000, 1002)],
 roads=[([(1040, 810), (738, 808), (600, 792), (495, 746), (330, 742), (240, 690)], (52, 132, 88)), ([(738, 808), (738, 660), (850, 645)], (52, 132, 88)), ([(495, 746), (440, 870), (620, 1000), (800, 990), (930, 1005)], (52, 132, 88))],
 still=[("아이", (925, 560)), ("엄마", (160, 640)), ("", (200, 590))][:2], seg={"아이": 4, "엄마": 5}, who="아빠",
 legs=[(2, [(1130, 810), (985, 812)], .3), (3, [(985, 812), (738, 808), (600, 792), (495, 746), (440, 870), (620, 1000), (800, 990), (925, 1003)], .62), (4, [(925, 1003), (800, 990), (620, 1000), (440, 870), (495, 746), (600, 792), (738, 808), (738, 660), (845, 645)], .5), (5, [(845, 645), (738, 660), (738, 808), (600, 792), (495, 746), (330, 742), (235, 680)], .85)],
 cams=[(540, 885, 1), (640, 850, 1.2), (880, 790, 1.75), (760, 960, 1.55), (800, 680, 1.65), (470, 720, 1.35), (540, 885, 1)],
 led=[["밤 11시 40분", "운행 차량 한 대"], ["전 구간", "원활합니다"], ["불은 현관에만", "켜져 있습니다"], ["방금 한 대가", "들어왔습니다"], ["신발은 소리 안 나게", "내려놓았습니다"], ["주방에서", "잠시 정차합니다"], ["저녁은 먹었다고 했는데", "밥솥을 엽니다"], ["아이 방 앞에서", "1분째 서 있습니다"], ["이불만 덮어 주고", "나옵니다"], ["이 차량은 내일 아침", "제일 먼저 출발합니다"], ["아빠입니다"]])
def route(c, legs, seed):
    """부엌을 중심으로 집 안을 오간 길. 벽을 뚫지 않고 길목을 따라간다"""
    import heapq
    N, r = c["node"], np.random.default_rng(seed); A = {k: [] for k in N}; [(A[a].append(b), A[b].append(a)) for a, b in c["edge"].split()]; cur = "t"; out = [np.array(N["t"], float)]; K = list("abcd")
    for _ in range(legs):
        go = str(r.choice([k for k in (K if r.random() < .56 else list(N)) if k != cur])); D, B, h = {cur: 0}, {}, [(0, cur)]
        while h:
            d, k = heapq.heappop(h)
            if k == go: break
            for m in A[k]:
                e = d + np.hypot(N[k][0] - N[m][0], N[k][1] - N[m][1])
                if e < D.get(m, 9e9): D[m] = e; B[m] = k; heapq.heappush(h, (e, m))
        way = [go]
        while way[-1] != cur: way.append(B[way[-1]])
        out += [np.array(N[k], float) + r.normal(0, 11, 2) for k in way[-2::-1]]; cur = go
    return out
def smooth(pts, n=6):
    """꺾인 길의 모서리를 둥글게"""
    p = np.array(pts, float)
    for _ in range(3): q = [p[0]]; [q.extend([a * .75 + b * .25, a * .25 + b * .75]) for a, b in zip(p, p[1:])]; q.append(p[-1]); p = np.array(q)
    return p
def dense(p, step=2.0): d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.arange(0, d[-1], step); return np.stack([np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])], 1)
class M:
    def __init__(s, k):
        s.k, s.c = k, SC[k]; c = s.c; T = json.loads((H / k / "timing.json").read_text()); t = .25; s.L = []; s.th = TH = NIGHT if c.get("night") else DAY; s.cut = []; n = len(c["cams"])
        for i in range(n): q = T[str(i)]; l = q["len"] / TEMPO; s.L.append((t, t + l)); s.cut += [t] + [t + x / TEMPO for x in q["cut"]]; t += l + (.3 if i < n - 2 else .62)
        s.T = s.L[-1][1] + 2.4; s.N = int(s.T * FPS); assert len(s.cut) == len(c["led"]), (len(s.cut), len(c["led"]))
        im = Image.new("RGB", (W * SS, HH * SS), TH["bg"]); d = ImageDraw.Draw(im); z = lambda *a: tuple(int(v * SS) for v in a)
        for y in range(-400, 2400, 120): d.line(z(0, y, 1080, y + 300), fill=TH["stripe"], width=26 * SS)
        for r in c["floor"]: d.rectangle(z(r[0] + 8, r[1] + 12, r[2] + 8, r[3] + 12), fill=TH["shadow"]); d.rectangle(z(*r), fill=TH["floor"])
        for f in c["furn"]:
            a = z(*f[1:]); w = 3 * SS; rr = 8 * SS; d.rounded_rectangle(a, rr, outline=TH["furn"], width=w, fill=TH["fill"]); x0, y0, x1, y1 = f[1:]
            if f[0] == "bed": d.rounded_rectangle(z(x0 + 8, y0 + 12, x0 + 44, y1 - 12), rr, outline=TH["furn"], width=w)
            if f[0] == "bedv": d.rounded_rectangle(z(x1 - 44, y0 + 12, x1 - 8, y1 - 12), rr, outline=TH["furn"], width=w)
            if f[0] == "sofa": d.rounded_rectangle(z(x0 + 4, y0 + 4, x0 + 24, y1 - 4), rr, outline=TH["furn"], width=w); d.line(z(x0 + 24, (y0 + y1) / 2, x1, (y0 + y1) / 2), fill=TH["furn"], width=w)
            if f[0] == "counter" and x1 - x0 > 100: [d.ellipse(z(x0 + 24 + 44 * i, y0 + 10, x0 + 54 + 44 * i, y0 + 40), outline=TH["furn"], width=w) for i in range(2)]
            if f[0] == "tv": d.rectangle(a, fill=TH["tv"])
        def road(items):
            nonlocal im, d
            g = np.asarray(im).copy()
            for p, col, w in items: cv2.polylines(g, [np.round(dense(smooth(p), 3) * SS * 8).astype(np.int32)], False, col, w * SS, cv2.LINE_AA, 3)
            im = Image.fromarray(g); d = ImageDraw.Draw(im)
        road([(p, TH["edge"], 42) for p, _ in c["roads"]]); road([(p, col, 28) for p, col in sorted(c["roads"], key=lambda r: {G: 0, Y: 1, RD: 2}.get(r[1], 0))])
        for a, b in c["walls"]: d.line(z(*a, *b), fill=TH["wall"], width=11 * SS); [d.rectangle(z(x - 5.5, y - 5.5, x + 5.5, y + 5.5), fill=TH["wall"]) for x, y in (a, b)]
        if "shoes" in c:
            r = np.random.default_rng(3); cx, cy, n_ = c["shoes"]; cols = [(60, 66, 76), (134, 92, 66), (190, 60, 52), (70, 104, 160), (236, 236, 232), (210, 170, 70)]
            for i in range(n_):
                x, y, an = np.clip(cx + r.normal(0, 66), 392, 612), cy + r.uniform(-66, 62), r.uniform(0, 2 * np.pi); u = np.array([np.cos(an), np.sin(an)]); v = np.array([-u[1], u[0]]); col = cols[i % 6]; dk = tuple(int(q * .62) for q in col)
                for sg in (-1, 1):
                    o = np.array([x, y]) + v * sg * (8.5 + r.uniform(0, 4)) + u * r.uniform(-6, 6); pl = np.array([(-13, -5), (-14, 0), (-13, 5), (-4, 5), (4, 6.6), (11, 5.6), (15, 0), (11, -5.6), (4, -6.6), (-4, -5)]); hole = np.array([(-11, -3), (-11, 3), (-3, 3.4), (-1, 0), (-3, -3.4)])
                    for sh, fc, oc in ((pl, col, (70, 74, 82)), (hole, dk, None)): d.polygon([z(*(o + u * a_ + v * b_)) for a_, b_ in sh], fill=fc, outline=oc, width=2 * SS) if oc else d.polygon([z(*(o + u * a_ + v * b_)) for a_, b_ in sh], fill=fc)
        for x, y in c.get("barrier", []):
            d.rectangle(z(x - 34, y - 11, x + 34, y + 11), fill=(255, 255, 255), outline=INK, width=3 * SS); [d.polygon([tuple(z(x - 30 + 18 * i + a_, y + b_)) for a_, b_ in ((0, 9), (9, 9), (15, -9), (6, -9))], fill=RD) for i in range(3)]
        for n_, x, y in c["rooms"]: d.text(z(x, y), n_, font=F("Bold", 27 * SS), fill=TH["room"], anchor="mm")
        s.map = np.asarray(im).astype(np.float32); s.lab = {}
        if "loop" in c: lp = c["loop"]; s.loop = dense(smooth(lp + [lp[0]]), 1.0); pts = route(c, 58, 8); s.pen = 5
        else: s.leg = [(i, dense(smooth(p), 1.0), u) for i, p, u in c["legs"]]; pts = [p for k, (_, q, _) in enumerate(c["legs"]) for p in (np.array(q, float) + np.random.default_rng(k).normal(0, 5, (len(q), 2)))]; s.pen = 11
        s.tr = dense(smooth(pts), 3.0); s.tr[:, 0] = np.clip(s.tr[:, 0], 78, 1002); s.tr[:, 1] = np.clip(s.tr[:, 1], 498, 1272); s.ink = np.zeros((HH, W), np.float32); s.done = 0
        im = Image.new("RGBA", (W, 250), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((44, 6, 1036, 232), 26, fill=(0, 98, 66, 255)); d.rounded_rectangle((54, 16, 1026, 222), 19, outline=(255, 255, 255, 255), width=6); z1 = 96
        while d.textlength(c["name"][0], font=F("Black", z1)) > 880: z1 -= 2
        d.text((540, 94), c["name"][0], font=F("Black", z1), fill="white", anchor="mm"); d.text((540, 176), c["name"][1], font=F("Bold", 46), fill="white", anchor="mm"); s.sign = np.asarray(im).astype(np.float32); s.leds = [s.led(x) for x in c["led"]]
    def led(s, lines):
        """도로 전광판: 작은 점으로 글자를 낸다"""
        C = 4; w, h = 960 // C, 196 // C; im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im); z = 21 if len(lines) > 1 else 30
        while max(d.textlength(x, font=F("Bold", z)) for x in lines) > w - 10: z -= 1
        ys = [h * .27, h * .73] if len(lines) > 1 else [h / 2]; [d.text((w / 2, y), x, font=F("Bold", z), fill=255, anchor="mm") for x, y in zip(lines, ys)]
        g = (np.asarray(im).astype(np.float32) / 255) ** .8; yy, xx = np.mgrid[0:C, 0:C] - (C - 1) / 2; dot = np.clip(2.5 - np.hypot(yy, xx), 0, 1); on = np.kron(g, dot); off = np.kron(np.ones_like(g), dot) * .10; a = np.maximum(on, off)[..., None] * np.array([255, 190, 58], np.float32); gl = cv2.GaussianBlur(on, (0, 0), 7)[..., None] * np.array([255, 130, 10], np.float32) * .55
        b = np.zeros((236, 1000, 3), np.float32); b[:] = (17, 18, 20); b[20:216, 20:980] += a + gl; b[:6] = b[-6:] = (88, 94, 102); b[:, :6] = b[:, -6:] = (88, 94, 102); return np.clip(b, 0, 255)
    def label(s, n, big=False):
        if (n, big) not in s.lab:
            f = F("Bold", 44 if big else 31); w = int(f.getlength(n)) + (44 if big else 28); h = 68 if big else 48; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=(s.th["ink"] if big else s.th["lab"]) + (255,)); d.text((w / 2, h / 2), n, font=f, fill=INK if big and s.th is NIGHT else s.th["labt"], anchor="mm"); s.lab[(n, big)] = np.asarray(im).astype(np.float32)
        return s.lab[(n, big)]
    @staticmethod
    def paste(f, im, x, y, a=1.0):
        h, w = im.shape[:2]; x, y = int(round(x - w / 2)), int(round(y - h / 2)); x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(HH, y + h)
        if x1 > x0 and y1 > y0: p = im[y0 - y:y1 - y, x0 - x:x1 - x]; al = p[..., 3:] / 255 * a; f[y0:y1, x0:x1] = f[y0:y1, x0:x1] * (1 - al) + p[..., :3] * al
    def cam(s, t):
        C = s.c["cams"]; e = lambda u: (lambda v: v * v * (3 - 2 * v))(float(np.clip(u, 0, 1))); i = max(j for j in range(len(C)) if t >= s.L[j][0] - .4 or j == 0); a = np.array(C[max(0, i - 1)], float); b = np.array(C[i], float); u = e((t - s.L[i][0] + .4) / .75) if i else 1; x, y, z = a + (b - a) * u
        if C[i][2] > 1: z *= 1 + .035 * np.clip((t - s.L[i][0]) / 5, 0, 1)
        return x, y, z
    def frame(s, t):
        x, y, z = s.cam(t); q = z / SS; A = np.float32([[q, 0, 540 - x * z], [0, q, 885 - y * z]]); f = cv2.warpAffine(s.map, A, (W, HH), flags=cv2.INTER_AREA if z < 1.05 else cv2.INTER_LINEAR, borderValue=s.th["bg"]); P = lambda p: (540 + (p[0] - x) * z, 885 + (p[1] - y) * z); end = s.L[-1][0]
        if t > end - .2:  # 지나온 길이 쌓인다
            n = int(len(s.tr) * float(np.clip((t - end + .2) / 2.1, 0, 1)) ** .8)
            while s.done < n - 1: a, b = s.tr[s.done], s.tr[min(n - 1, s.done + 40)]; seg = np.round(s.tr[s.done:min(n, s.done + 41)] * 8).astype(np.int32); tmp = np.zeros((HH, W), np.uint8); cv2.polylines(tmp, [seg], False, 255, s.pen, cv2.LINE_AA, 3); s.ink = 1 - (1 - s.ink) * (1 - tmp.astype(np.float32) / 255 * (.62 if s.pen == 5 else .95)); s.done = min(n - 1, s.done + 40)
            k = s.ink[..., None]; f = f * (1 - k) + np.array(s.th["ink"], np.float32) * k
        if s.th is NIGHT:  # 불빛: 처음에는 현관, 들어온 뒤로는 그 사람을 따라간다
            m = s.at(t); q = P(m if t > s.L[2][0] else (955, 830)); yy, xx = np.mgrid[0:HH, 0:W].astype(np.float32); gl = np.exp(-((xx - q[0]) ** 2 + (yy - q[1]) ** 2) / (2 * (165 * z) ** 2))[..., None]; fin_ = float(np.clip((t - end) / 1.2, 0, 1)); f = f * (.74 + .16 * fin_ + .5 * gl) + np.array([255, 186, 92], np.float32) * gl * .15
        g = float(np.clip((z - 1.15) / .3, 0, 1)); D = [(n, p) for n, p in s.c["still"]]; mv = s.c.get("mover")
        if mv:
            a, b = s.L[mv["line"]]; p = dense(smooth(mv["path"]), 1.0); u = np.clip((t - a + .2) / (b - a), 0, 1); pos = tuple(p[int((len(p) - 1) * u)]) if t > a - .2 else mv["wait"]; D.append((mv["name"], pos)); k = float(np.clip((t - a + .2) / .3, 0, 1)) * float(np.clip((b + .1 - t) / .3, 0, 1)); q = P(pos); rr = (24 + 7 * abs(np.sin(t * 3.2))) * z; cv2.circle(f, (int(q[0] * 16), int(q[1] * 16)), int(rr * 16), (255, 255, 255), 9, cv2.LINE_AA, 4) if k > .5 else None; cv2.circle(f, (int(q[0] * 16), int(q[1] * 16)), int(rr * 16), RD, 5, cv2.LINE_AA, 4) if k > .5 else None
        for i, (p0, p1) in enumerate(s.c.get("money", [])):
            for k in range(5 if i else 3):
                u = (t * (.9 if i else .5) + k / (5 if i else 3)) % 1; px, py = P((p0[0] + (p1[0] - p0[0]) * u, p0[1])); w, h = 11 * z, 6.5 * z; cv2.rectangle(f, (int(px - w), int(py - h)), (int(px + w), int(py + h)), (250, 222, 120), -1, cv2.LINE_AA); cv2.rectangle(f, (int(px - w), int(py - h)), (int(px + w), int(py + h)), (150, 118, 30), 2, cv2.LINE_AA)
        for n, p in D: s.dot(f, P(p), z, INK)
        for n, p in D:
            a, b = s.L[s.c["seg"].get(n, 1)]; w = float(np.clip((t - a + .3) / .25, 0, 1) * np.clip((b + .25 - t) / .25, 0, 1))
            if n and g * w > .02: px, py = P(p); s.paste(f, s.label(n), px, py - 19 * z - 32, g * w)
        m = s.loop[int((t * 165) % (len(s.loop) - 1))] if "loop" in s.c else s.at(t); fin = t > end - .05; px, py = P(m); s.dot(f, (px, py), z * (1.35 if fin else 1), (NAVY if s.th is DAY else (214, 140, 20)) if fin else INK)
        if fin: s.paste(f, s.label(s.c["who"], True), px, py - 70, float(np.clip((t - end + .05) / .2, 0, 1)))
        al = s.sign[..., 3:] / 255; f[222:472] = f[222:472] * (1 - al) + s.sign[..., :3] * al; j = max(0, sum(t >= c - .06 for c in s.cut) - 1); f[1338:1574, 40:1040] = s.leds[j]; return np.clip(f, 0, 255).astype(np.uint8)
    def at(s, t):
        """밤 편: 그 시각에 아빠가 있는 곳"""
        p = s.leg[0][1][0]
        for i, q, u in s.leg:
            a, b = s.L[i]
            if t >= a - .1: k = float(np.clip((t - a + .1) / ((b - a) * u), 0, 1)); k = k * k * (3 - 2 * k); p = q[int((len(q) - 1) * k)]
        return p
    @staticmethod
    def dot(f, p, z, col): c = (int(p[0] * 16), int(p[1] * 16)); k = .72 + .28 * z; cv2.circle(f, (c[0] + 32, c[1] + 64), int(21 * k * 16), (150, 156, 164), -1, cv2.LINE_AA, 4); cv2.circle(f, c, int(21 * k * 16), (255, 255, 255), -1, cv2.LINE_AA, 4); cv2.circle(f, c, int(15.5 * k * 16), col, -1, cv2.LINE_AA, 4)
def audio(m, out):
    import pyloudnorm as pl
    from scipy.signal import butter, sosfiltfilt
    v = np.zeros(int(m.T * SR) + 1); b = np.zeros_like(v)
    for i, (a, _) in enumerate(m.L): x, sr = tempo(H / m.k / f"{i}.wav", TEMPO); x = chain(x, sr); i0 = int(a * SR); k = min(len(x), len(v) - i0); v[i0:i0 + k] += x[:k]
    v = sosfiltfilt(butter(2, [110, 11000], "bp", fs=SR, output="sos"), v); v = np.tanh(v / (np.abs(v).max() * .55)) ; v *= 10 ** ((-16.5 - pl.Meter(SR).integrated_loudness(v)) / 20)
    for n, t, g in [("cue_a", .02, .16)] + [("cue_b" if i % 2 else "cue_a", m.L[i][0] - .28, .1) for i in range(1, len(m.L) - 1)] + [ ("cue_end", m.L[-1][0] + .05, .34)]: x, _ = sf.read(LU / "voice" / f"{n}.flac"); i0 = int(t * SR); k = min(len(x), len(b) - i0); b[i0:i0 + k] += x[:k] * g
    x = v + b; x[-int(.4 * SR):] *= np.linspace(1, 0, int(.4 * SR)); x = np.tanh(x / .86) * .86; sf.write(out, np.stack([x, x], 1), SR, subtype="PCM_24"); X = np.abs(np.fft.rfft(x)) ** 2; fr = np.fft.rfftfreq(len(x), 1 / SR); print("소리", round(m.T, 1), "초, 음량", round(pl.Meter(SR).integrated_loudness(x), 1), "최고", round(20 * np.log10(np.abs(x).max()), 1), "dB, 120Hz 아래", round(X[fr < 120].sum() / X.sum() * 100, 1), "%")
if __name__ == "__main__":
    for k in sys.argv[2:]:
        m = M(k); print(k, "길이", round(m.T, 1))
        if sys.argv[1] == "still":
            o = Image.new("RGB", (4 * 370, 2 * 652), "white"); ts = [.1] + [a + (b - a) * .7 for a, b in m.L[1:-1]] + [m.L[-1][0] + .9, m.T - .1]; ts = ts[:7] + [ts[-1]] if len(ts) > 8 else ts
            for j, t in enumerate(ts): o.paste(Image.fromarray(m.frame(t)).resize((364, 647), Image.LANCZOS), (j % 4 * 370, j // 4 * 652))
            o.save(H / f"still_{k}.jpg", quality=92)
        else:
            a = H / k / "mix.wav"; audio(m, a); out = H / f"traffic_{k}.mp4"; p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostats", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-", "-i", str(a), "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", str(round(m.N / FPS, 3)), "-map_metadata", "-1", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
            for i in range(m.N): p.stdin.write(m.frame(i / FPS).tobytes())
            p.stdin.close(); p.wait(); m2 = M(k); Image.fromarray(m2.frame(m2.L[m2.c.get("cover", 1)][0] + 1.2)).save(H / f"traffic_{k}.jpg", quality=92); print("만듦", out.name, out.stat().st_size // 1024, "KB")
