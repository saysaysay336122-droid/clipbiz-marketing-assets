from note import *
def simple(bg, L, kind='a4', dh=1700, cx=594, cy=1080, w=850, rot=-1.2, tapes=None, font=DAD, pre=1, cap='', col=BK, sw=3, m='one', am='street', zmax=178, seed=1, tint=(1, 1, 1), bright=.96, lh=1.34, key=(0, 0), **kw):
    D = Doc(dh, seed); D.pre = pre; lines(D, L, font=font, zmax=zmax, col=col, sw=sw, lh=lh, **{k: kw.pop(k) for k in ('dt', 'x0', 'hold', 'center') if k in kw}); tapes = tapes if tapes is not None else [(.5, .01, 190, 62, 2, 'mask')]; return dict(bg=bg[0], sheets=[Sheet(D, kind, cx, cy, w, rot, tapes, key=key, seed=seed)], cap=cap, m=m, amb=am, tint=tint, bright=bright, **kw)
def corners(k='clear', w=92, h=190): return [(.06, .03, w, h, 38, k), (.94, .03, w, h, -40, k), (.06, .97, w, h, -36, k), (.94, .97, w, h, 40, k)]
# 가게 문에 붙은 종이
def S13(): return simple(bgfit(7638806, (50, 50), 66), ["오늘 하루 쉽니다", "이발 36년 했습니다", "오늘은 아들이", "제 머리를 깎습니다", "배운 지 두 달 됐습니다", "~내일 모자 쓰고", "열겠습니다"], dh=1830, font=DAD, pre=2, cap='동네 이발소 문에 붙은 종이', last=2)
def S15(): return simple(bgfit(40004821, (50, 46), 78), ["안 찾아가신 시계가", "마흔 개 있습니다", "제일 오래된 건", "1998년입니다", "~늦게 오셔도", "시간은 맞습니다"], dh=1680, font=PA, pre=2, seed=3, rot=1, last=2, tapes=[(.5, .01, 200, 64, -2, 'mask')], cap='시계방 문에 붙은 종이')
def S7(): return simple(bgfit(9453389, (50, 45), 80), ["떡국떡 다 나갔습니다", "우리 집 먹을 것도", "팔았습니다", "집사람은 아직 모릅니다", "~마트 갑니다"], kind='box', dh=1480, font=BR, zmax=200, pre=1, rot=1.4, sw=2, seed=2, tapes=[(.08, .05, 90, 230, 40, 'tan'), (.92, .05, 90, 230, -38, 'tan')], cap='설 대목, 떡집 셔터')
def S4(): return simple(bgfit(10984775, (50, 52), 74, dark=.93), ["오늘 11시에 엽니다", "아들 첫 출근입니다", "하루에 셔츠 이백 장", "다리는 사람이", "~한 장을", "네 번 다렸습니다"], dh=1760, font=HY, pre=2, seed=5, rot=-.8, last=2, tapes=corners(), cap='세탁소 셔터에 붙은 종이', col=NV)
def S2(): return simple(bgfit(33126144, (50, 50), 84), ["2월 6일 쉽니다", "엄마 머리 해 드리러", "갑니다", "20년 해 드렸는데", "한 번도", "~마음에 든다고", "안 하셨습니다"], dh=1830, font=WF, zmax=190, pre=3, seed=6, rot=1.1, tapes=[(.5, .01, 190, 62, 1, 'mask')], cap='설 앞둔 미용실 셔터', last=2)
def S1(): return simple(bgfit(15574746, (46, 66), 58, blur=1.6), ["2월 12일 오전은 쉽니다", "꽃집 딸이 졸업합니다", "남의 꽃다발은", "5분이면 싸는데", "~딸 것은", "사흘째 못 쌌습니다"], dh=1680, font=DM, zmax=190, pre=2, seed=7, rot=-1, tapes=corners(), cap='졸업식 전날, 꽃집 유리문', col=NV, last=2)
def S3():
    def cover(b): h, w = b.shape[:2]; b = b.copy(); m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.int32([(x / 100 * w, y / 100 * h) for x, y in ((19, 15.5), (78, 15.5), (78, 77), (19, 77))])], 255); q = cv2.resize(b, (w // 4, h // 4)).clip(0, 255).astype(np.uint8); q = cv2.inpaint(q, cv2.resize(m, (w // 4, h // 4)), 9, cv2.INPAINT_TELEA); q = cv2.resize(q, (w, h)).astype(np.float32); a = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 8)[..., None]; return b * (1 - a) + q * a
    return simple(bgfit(4226601, (48, 46), 76, cover=cover), ["2월 8일 쉽니다", "우리 집 가족사진", "찍는 날입니다", "31년째 사진마다", "저만 없습니다", "~집사람이 의자를", "하나 더 놨습니다"], dh=1830, font=DAD, pre=3, seed=8, rot=.9, tapes=[(.5, -.012, 74, 130, 3, "mask")], cap='사진관 유리문에 붙은 종이', last=2, bright=.9, tint=(.96, .97, 1))
def S5(): return simple(bgfit(13755412, (50, 56), 82), ["내일 입학식입니다", "1학년 떡볶이는", "물에 씻어 드립니다", "~그냥 달라고 하면", "다 큰 겁니다"], dh=1680, font=PA, pre=2, seed=9, rot=-1.3, tapes=corners(), cap='입학식 전날, 학교 앞 분식집', last=2)
def S6(): return simple(bgfit(12254987, (50, 52), 74, blur=2.2), ["2월 14일 만석입니다", "창가 두 자리는", "제가 잡았습니다", "주방에서 31년", "서서 먹던 사람이", "~앞치마 벗고 앉습니다"], dh=1700, font=HY, pre=3, seed=10, rot=.8, tapes=[(.5, .01, 190, 62, -1, 'mask')], cap='밸런타인데이 전날, 동네 식당', am='night', tint=(1, .97, .9), bright=.84)
def S8(): return simple(bgfit(34540504, (50, 50), 96), ["부럼은 여기서", "깨고 가셔도 됩니다", "망치 있습니다", "이로 깨실 분은", "~2층이 치과입니다"], kind='box', dh=1420, cy=1120, w=800, font=BR, zmax=196, sw=2, pre=2, seed=11, rot=-2, tapes=[], cap='대보름 전날, 시장 견과류 가게', am='street')
def S10(): return simple(bgfit(34055711, (24, 42), 46), ["2월 28일 문 닫습니다", "외상 장부는 버렸습니다", "안 갚으신 분들은", "~길에서 만나면", "인사나 하세요"], dh=1560, font=GRAN, zmax=184, pre=2, seed=12, rot=1.2, tapes=[(.5, .01, 200, 64, 1, 'mask')], cap='28년 된 동네 슈퍼 문', last=2)
def S11(): return simple(bgfit(5557050, (50, 50), 92), ["25일은", "특 포장이 많습니다", "여기서는 보통 드시고", "~집에는", "특 싸 가십니다"], dh=1560, font=BR, zmax=210, sw=3, pre=1, seed=13, rot=-1, tapes=corners(), cap='월급날 국밥집 벽', last=2, am='room', tint=(1, .975, .93))
def S14(): return simple(bgfit(14579397, (50, 50), 88), ["온탕 1도 낮췄습니다", "늘 더 뜨겁게 하라던", "어르신 부탁입니다", "~이번 주부터", "손주랑 오십니다"], dh=1600, font=NEAT, zmax=190, pre=1, seed=14, rot=.7, last=2, tapes=corners(), cap='동네 목욕탕 벽에 붙은 글', am='room', col=NV)
def S16():
    D = Doc(1820, 15); d = D.d; G = (26, 104, 78); d.rectangle((0, 0, 1400, 250), fill=G); spaced(d, (700, 128), "내복약", F(GOB, 130), 46, (255, 255, 255)); y = 380
    for k, v in (("약", "목감기 약"), ("먹는 때", "하루 세 번, 식후 30분"), ("날짜", "사흘 치")): d.text((96, y), k, font=F(GOB, 62), fill=G, anchor='lm'); d.text((380, y), v, font=F(GO, 84), fill=BK, anchor='lm'); y += 150; d.line((96, y - 75, 1304, y - 75), fill=(170, 200, 188), width=3)
    D.t = .9; n = len(D.fol); d.text((96, y + 30), "약사 메모", font=F(GOB, 62), fill=G, anchor='lm'); lines(D, ["엄마한테 전화는", "다 나은 뒤에 하세요", "~여보세요만 해도", "아십니다"], y0=y + 170, font=WF, zmax=190, col=NV, sw=2, lh=1.16, hold=.6, tag='pen')
    return dict(bg=bgfit(4152084, (30, 30), 60)[0], sheets=[Sheet(D, 'flat', 594, 1090, 830, -2.2, seed=15)], cap='감기약 봉투에 적혀 온 말', m='one', amb='room', last=2)
# 승강기, 냉장고
def E1():
    D = Doc(1830, 21); D.pre = 2; lines(D, ["설에 손주 다섯이 옵니다", "미리 죄송합니다  1502호"], y0=190, font=DAD, zmax=164, col=BK, sw=2, lh=1.24, tag='pen'); D.t += .35
    D.hand(110, 690, "저희는 여섯 옵니다  1402호", font=WF, z=146, col=NV, sw=2, dt=.055, gap=.25); D.hand(150, 930, "쌍둥이까지 일곱입니다", font=NEAT, z=138, col=RD, sw=2, dt=.055, gap=.0); D.hand(760, 1080, "1302호", font=NEAT, z=128, col=RD, sw=2, dt=.05, gap=.3); D.t += .8
    D.hand(96, 1370, "저희는 아무도 안 옵니다", font=GRAN, z=168, col=BK, sw=3, dt=.07, gap=.35); D.hand(96, 1590, "다 1층으로 보내세요", font=GRAN, z=168, col=BK, sw=3, dt=.065, gap=0); D.z = 190
    return dict(bg=bgfit(13331893, (50, 52), 92)[0], sheets=[Sheet(D, 'a4', 594, 1085, 860, -.8, corners(), seed=21)], cap='설 전날 아파트 승강기', m='one', amb='lift', bright=.9, last=2, hold=2.8, lo=.93)
def E2():
    D = Doc(1700, 22); D.pre = 4; lines(D, ["저녁마다 같은 곡", "치시는 분께", "늘 같은 데서", "틀리십니다"], y0=180, font=HY, zmax=176, col=BK, sw=2, lh=1.2, tag='pen'); D.t += .55
    D.hand(120, 1010, "죄송합니다", font=WF, z=160, col=NV, sw=2, dt=.06, gap=.05); D.hand(120, 1190, "토요일이 엄마 칠순입니다", font=WF, z=150, col=NV, sw=2, dt=.06, gap=.1); D.t += .8
    D.hand(96, 1480, "어제는 안 틀리셨습니다", font=HY, z=164, col=BK, sw=2, dt=.07, gap=0); D.z = 164
    return dict(bg=bgfit(3964593, (38, 45), 78)[0], sheets=[Sheet(D, 'a4', 594, 1080, 850, 1, [(.5, .01, 200, 64, 2, 'mask')], seed=22)], cap='아파트 승강기에 붙은 쪽지', m='still', amb='lift', bright=.92)
def wipe(polys, sm=9):
    def g(b):
        h, w = b.shape[:2]; m = np.zeros((h, w), np.uint8)
        for p in polys: cv2.fillPoly(m, [np.int32([(x / 100 * w, y / 100 * h) for x, y in p])], 255)
        k = 8; q = cv2.inpaint(cv2.resize(b, (w // k, h // k), interpolation=cv2.INTER_AREA).clip(0, 255).astype(np.uint8), cv2.dilate(cv2.resize(m, (w // k, h // k)), np.ones((5, 5), np.uint8)), 7, cv2.INPAINT_TELEA); q = cv2.GaussianBlur(cv2.resize(q, (w, h), interpolation=cv2.INTER_CUBIC).astype(np.float32), (0, 0), 14); a = cv2.GaussianBlur(cv2.dilate(m, np.ones((15, 15), np.uint8)).astype(np.float32) / 255, (0, 0), sm)[..., None]; r = np.random.default_rng(1).normal(0, 2, (h, w, 1)).astype(np.float32); return b * (1 - a) + (q + r) * a
    return g
def fridge(i, q, c, w, f, cap, last=1, cover=None, dh=1700, kind='old2', seed=23, rot=0, m='one'):
    D = f(Doc(dh, seed)); bg, A3, sz = bgfit(i, c, w, rot, cover=cover); Q = qmap(A3, sz, q); s = Sheet(D, kind, 0, 0, 1, quad=Q, seed=seed, sh=.25); return dict(bg=bg, sheets=[s], cap=cap, m=m, amb='home', last=last, capdark=False, tint=(1.0, .985, .955))
def E6():
    def f(D):
        D.pre = 1; lines(D, ["케이크 손대지 마"], y0=290, font=MOM, zmax=226, col=BK, sw=4, tag='pen'); D.t += .55; D.hand(110, 590, "벌써 먹었는데", font=GIRL, z=218, col=NV, sw=3, gap=.1); D.hand(110, 820, "누구 생일이야?", font=GIRL, z=218, col=NV, sw=3, gap=.15); D.t += .9; D.hand(96, 1160, "너", font=MOM, z=330, col=BK, sw=6, gap=0); D.t += .75; D.hand(96, 1450, "미역국 데워 먹어", font=MOM, z=218, col=BK, sw=4, gap=0); D.z = 218; return D
    return fridge(6975152, ((30.6, 16.4), (88.2, 28.2), (62.5, 85), (8, 71)), (50, 50), 96, f, '우리 집 냉장고 쪽지', last=2, rot=-13, cover=wipe([((50, 1), (68, 1), (68, 16), (50, 16))]))
# 서랍에서 나온 종이
def D1():
    D = Doc(1800, 31); d = D.d; spaced(d, (700, 150), "생활통지표", F(SERB, 120), 30, INKB); d.text((700, 270), "1996학년도 2학기   3학년 2반", font=F(SER, 54), fill=INKB, anchor='mm')
    for y0, h, k in ((350, 640, "학교에서|가정으로"), (1030, 660, "가정에서|학교로")):
        d.rectangle((84, y0, 1316, y0 + h), outline=INKB, width=4); d.line((330, y0, 330, y0 + h), fill=INKB, width=3); [d.text((207, y0 + h / 2 + (j - .5) * 76), q, font=F(SERB, 54), fill=INKB, anchor='mm') for j, q in enumerate(k.split('|'))]
    D.pre = 3; lines(D, ["발표할 때", "목소리가", "작습니다"], x0=380, y0=490, font=NEAT, zmax=170, mx=900, col=NV, sw=2, lh=1.12, tag='pen'); D.t += .75; lines(D, ["걱정 안 합니다", "~집에서는", "제일 큽니다"], x0=380, y0=1175, font=DAD, zmax=176, mx=900, col=BK, sw=3, lh=1.12, hold=.55, tag='pen')
    return dict(bg=bgfit(32796527, (46, 50), 88)[0], sheets=[Sheet(D, 'old', 594, 1100, 850, -1.6, seed=31)], cap='서랍에서 나온 1996년 통지표', m='one', amb='home', capdark=False, last=2)
INKB = (52, 48, 58)
def D2():
    D = Doc(1900, 32); y = 250; D.pre = 2
    for a in ("1998년", "1999년", "2000년"): D.hand(100, y, a + " 12월", font=MOM, z=116, col=(40, 44, 70), sw=1, dt=.03, gap=.0); D.pre += 0; D.t -= .55 if y > 300 else 0; D.hand(640, y, "코트는 내년에", font=MOM, z=142, col=(40, 44, 70), sw=2, dt=.05, gap=.0); y += 200
    D.t += .6; y += 60; D.hand(100, y, "2026년 12월", font=MOM, z=116, col=NV, sw=2, dt=.04, gap=0); y += 190; D.hand(100, y, "딸이 코트 사 옴", font=MOM, z=176, col=NV, sw=3, dt=.06, gap=.05); y += 210; D.hand(100, y, "비싸서 혼냄", font=MOM, z=176, col=NV, sw=3, dt=.06, gap=.1); D.t += .75; y += 210; D.hand(100, y, "입고 노인정 감", font=MOM, z=184, col=NV, sw=3, dt=.06, gap=0); D.z = 184
    return dict(bg=bgfit(12257623, (50, 50), 96)[0], sheets=[Sheet(D, 'lined', 594, 1110, 870, 1.2, seed=32)], cap='엄마 가계부에 해마다 적힌 말', m='still', amb='home')
def D3():
    o = []; t = .4; P = (("1993년 딸", "나를 닮음. 큰일임", 545, 680, -2.5), ("2001년 아들", "얘도 나를 닮음", 640, 1058, 2.2), ("2026년 손녀", "안 닮음. 서운함", 548, 1432, -1.4))
    for i, (a, b, cx, cy, r) in enumerate(P):
        D = Doc(770, 33 + i); D.pre = 2 if i == 0 else 0; D.t = t + (.65 if i == 2 else 0); D.hand(110, 240, a, font=PA, z=170, col=NV, sw=2, dt=.05, gap=0); D.hand(110, 500, b, font=PA, z=196, col=NV, sw=3, dt=.065, gap=.1); t = D.t + .1 if i else 1.5; D.z = 190; o.append(Sheet(D, 'photo', cx, cy + 20, 660, r, seed=33 + i, sh=1.1))
    return dict(bg=bgfit(20543890, (72, 82), 62)[0], sheets=o, cap='아빠가 사진 뒤에 적어 둔 말', m='one', amb='home')
def D4():
    def f():
        D = Doc(1640, 36); D.pre = 2; lines(D, ["미역 한 줌", "고기 적당히", "간장 적당히", "~적당히를 모르겠으면", "그냥 집에 와"], y0=250, x0=110, font=MOM, zmax=196, col=(34, 38, 60), sw=3, lh=1.38, dt=.06, tag='pen'); return D
    return dict(bg=bgfit(39501080, (10, 95), 62)[0], sheets=[Sheet(f(), 'lined', 594, 1110, 840, -2.4, seed=36)], cap='엄마가 적어 준 미역국 끓이는 법', m='one', amb='home', last=2)
def D6():
    D = Doc(1760, 37); d = D.d; D.pre = 3; D.hand(470, 190, "차용증", font=AD, z=210, col=(60, 60, 70), sw=3); D.hand(110, 450, "오백 원 빌림", font=AD, z=170, col=(60, 60, 70), sw=2); D.hand(110, 650, "내일 꼭 갚음", font=AD, z=170, col=(60, 60, 70), sw=2); D.hand(110, 850, "못 갚으면", font=AD, z=170, col=(60, 60, 70), sw=2, gap=0); D.hand(110, 1040, "평생 심부름함", font=AD, z=170, col=(60, 60, 70), sw=2, gap=.1); d.text((1290, 1170), "1998년 5월 3일 동생", font=F(AD, 104), fill=(70, 70, 80), anchor='rm'); D.t += .9; D.hand(110, 1380, "28년 지남", font=DAD, z=176, col=RD, sw=3, gap=.1); D.t += .35; D.hand(110, 1590, "됐고 설에 와", font=DAD, z=200, col=RD, sw=4, gap=0); D.z = 170
    return dict(bg=bgfit(32796527, (52, 46), 80, rot=8)[0], sheets=[Sheet(D, 'crum', 594, 1100, 850, 1.8, seed=37)], cap='서랍에서 나온 동생 차용증', m='one', amb='home', capdark=False)
def D7():
    D = Doc(1800, 38); d = D.d; d.rectangle((0, 0, 1400, 190), fill=(238, 196, 84)); d.text((700, 98), "알림장", font=F(GOB, 110), fill=(60, 48, 30), anchor='mm'); D.pre = 4; lines(D, ["1. 일기 쓰기", "2. 색종이 가져오기", "3. 부모님", "    안아 드리기"], y0=340, font=DH, zmax=180, col=(66, 66, 74), sw=2, lh=1.14, tag='pen'); d.line((84, 1090, 1316, 1090), fill=(150, 130, 90), width=4); d.text((96, 1150), "부모님 확인", font=F(GOB, 52), fill=(110, 90, 50), anchor='lm'); D.t += .6
    lines(D, ["1번 했음. 2번 샀음", "~3번은", "매일 내 주세요"], y0=1290, font=MOM, zmax=180, col=RD, sw=3, lh=1.06, hold=.7, tag='pen'); return dict(bg=bgfit(27432501 if 0 else 20543890, (20, 90), 62)[0], sheets=[Sheet(D, 'lined', 594, 1100, 850, -1.3, seed=38)], cap='1학년 첫 알림장', m='one', amb='home', last=2)
def D8():
    def f(D):
        D.pre = 3; lines(D, ["반찬통 준 거", "큰 통 세 개", "작은 통 다섯 개"], y0=300, font=MOM, zmax=190, col=BK, sw=3, lh=1.2, tag='pen'); D.t += .55; D.hand(96, 1060, "돌아온 거", font=MOM, z=190, col=BK, sw=3, gap=.1); D.t += .7; D.hand(96, 1310, "뚜껑 하나", font=MOM, z=220, col=RD, sw=3, gap=0); D.z = 190; return D
    return dict(bg=bgfit(6312134, (62, 24), 50)[0], sheets=[Sheet(f(Doc(1640, 39)), 'old2', 594, 1100, 830, 1.4, [(.5, .01, 190, 62, -1, 'mask')], seed=39)], cap='엄마 부엌 벽에 붙은 메모', m='one', amb='home', tint=(1, .985, .955))
# 2월 빈 날과 특별한 날
def S17():
    D = Doc(1720, 41); D.t = .3; f = ImageFont.truetype('/home/claude/wk4/font/YujiBoku-Regular.ttf', 300); D.d.text((700, 290), "立春大吉", font=f, fill=(24, 22, 22), anchor='mm'); D.t = .9
    lines(D, ["복이 10시 46분에", "온다는데", "다들 출근합니다", "~문 앞에 두고 가세요"], y0=700, font=PN, zmax=222, col=BK, sw=3, lh=1.13, hold=.75, tag='pen'); return dict(bg=bgfit(40653437, (50, 38), 74)[0], sheets=[Sheet(D, 'old2', 594, 1075, 840, -.9, [(.5, .01, 190, 62, 1, 'mask')], seed=41)], cap='입춘 아침, 우리 집 대문', m='one', amb='street', last=1)
def S18(): return simple(bgfit(6312134, (62, 24), 50), ["3월 3일", "삼겹살 두 줄도 팝니다", "혼자 드실 분은", "~상추 그냥", "가져가세요"], dh=1560, font=HY, zmax=190, pre=2, seed=42, rot=1.1, tapes=corners(), cap='3월 3일, 동네 정육점', last=2, am='room', tint=(1, .90, .88), bright=.9, glow=(.98, .60, .55))
def S19(): return simple(bgfit(31501005, (50, 50), 92), ["이름 몰라도 됩니다", "돌리는 거", "끼우는 거", "그 쪼그만 거", "~어차피", "두 번 오십니다"], kind='box', dh=1800, cy=1100, w=800, font=BR, zmax=200, lh=1.27, pre=1, seed=43, rot=-2.2, sw=3, last=2, tapes=[], cap='동네 철물점에 적힌 글', am='room')
def S20(): return simple(bgfit(39038422, (50, 56), 92), ["놀이터 불은", "열 시에 끕니다", "학원 차가 늦는 날은", "~다 들어가는 거 보고", "끕니다"], dh=1480, cy=930, w=800, font=WF, zmax=196, pre=1, seed=44, rot=-1.4, tapes=[(.085, .015, 170, 60, -4, 'mask'), (.965, .015, 170, 60, 5, 'mask')], cap='아파트 놀이터에 붙은 종이', am='street', last=2, glow=(.46, .52, .70), tint=(.90, .93, 1.0), bright=.80)
def S21(): return simple(bgfit(13061431, (50, 46), 84), ["찾는 책 있으면", "말씀하세요", "여기서 30년 했습니다", "~저도", "못 찾습니다"], dh=1560, font=DAD, zmax=190, pre=2, seed=45, rot=1.3, tapes=[(.5, .01, 200, 64, -2, 'mask')], cap='헌책방 책장에 붙은 종이', am='home', last=2)
SC = {k: v for k, v in list(globals().items()) if k[0] in 'SED' and k[1:].isdigit()}
if __name__ == '__main__': main(SC)
