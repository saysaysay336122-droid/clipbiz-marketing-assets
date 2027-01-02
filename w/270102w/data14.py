"""v14 표의 내용(2027-01-02). 순위, 날짜, 생년은 앞서 만든 표의 자료를 그대로 불러온다(다시 적지 않는다). MAP은 모아보기 번호."""
import sys, pathlib, io, contextlib
from datetime import date
H = pathlib.Path(__file__).resolve().parent; R = H.parent
sys.path[:0] = [str(H), str(R / "270102"), str(R / "270101"), str(R / "261230"), str(R / "261224"), str(R / "261224c"), str(H / "tmp")]
with contextlib.redirect_stdout(io.StringIO()):
    import calc9 as C, week as K
    from data13 import E as A, Y5, COL, IN, TT, Z
    from data12 import E as B, score
    import tables3 as T3, tables4 as T4, tables6 as T6, tables7 as T7
T = {}; MAP = {}; TH = ["navy", "green", "wine", "plum", "brown"]; _n = [0]
S = lambda s: s.replace("올해 불", "2027년 불").replace("올해와", "2027년과").replace("올해로", "2027년으로").replace("올해", "2027년").replace("내년", "2028년")
def add(k, idx, kind, l1, l2, foot, why, th="paper", **kw):
    if th == "night": th = TH[_n[0] % 5]; _n[0] += 1
    assert k not in T; T[k] = dict(kind=kind, th=th, l1=l1, l2=l2, foot=S(foot), why=S(why).replace("(미)", "").replace("미(未)", "양").replace("자(子)", "쥐").replace("묘(卯)", "토끼").replace("인(寅)", "호랑이").replace("정(丁)", "불"), mus=kw.pop("mus", "AC"[len(T) % 2]), **kw); MAP[k] = idx
def rk(k, idx, l1, l2, order, foot, why, th="night", **kw): assert sorted(order) == sorted(TT), k; add(k, idx, "rank", l1, l2, foot, why, th, rows=[(z + "띠", Y5[z][:4]) for z in order], **kw)
o = lambda e: [r[0] if isinstance(r, tuple) else r for r in e["rows"]]
bz = lambda e: dict(foot=e["hansu"], why=e["basis"])
W7 = "이레 동안 내 띠와 짝이거나 같은 편인 날을 셌어요"; M7 = "이레 동안 내 띠의 재물 글자가 드는 날을 셌어요. 금액 이야기는 아니에요"
mr = lambda y, m, d: [r[2] for r in C.money(date(y, m, d))]; lr = lambda y, m, d: [r[3] for r in C.luck(date(y, m, d))]
a = lambda k: (A[k]["l1"], A[k]["l2"]); ak = lambda k: dict(foot=A[k]["foot"], why=A[k]["why"]); b = lambda k: (B[k]["l1"], B[k]["l2"]); bk = lambda k: dict(foot=B[k]["foot"], why=B[k]["why"])
kv = lambda e: [(x[0] + "띠" if x[0] in TT else x[0], *x[1:]) for x in e["rows"]]
# 1월
rk("T01_helper", [1, 35], "2027년 귀인", "만나는 띠 순위", "말 돼지 토끼 뱀 양 호랑이 원숭이 닭 용 쥐 개 소".split(), "순위가 낮으면 내가 먼저 귀인", "2027년 글자 양과 짝, 같은 편, 같은 방향 순서예요")
YS = list(range(1948, 1990))
add("T02_score", [3, 0], "grid", "2027년 붉은 양의 해", "우리 식구는 몇 점?", "제일 낮은 사람은 밥값 면제", "띠와 태어난 해 글자를 견준 재미 점수예요", cols=6, f0=32, n0="B", f1=62, n1="K", gap=4, cells=[(f"{y % 100}년생", str(score(y)), score(y) >= 90) for y in YS])
add("T03_days1", [8, 29, 30], "kv", *a("A01_days1"), rows=kv(A["A01_days1"]), x=345, s1=70, **ak("A01_days1"))
rk("T04_week0104", [13, 14], "1월 4일부터 10일", "운이 좋은 띠 순위", o(T6.BY["J1_week0104"]), "새해 첫 주는 반만 채워도 돼요", W7)
def son(k, idx, e, foot): add(k, idx, "kv", *b(e), foot, B[e]["why"], rows=[(x, y) for x, y in B[e]["rows"]], x=450, s0=104, n0="K", s1=66)
son("T05_son1", [15, 12], "N01_son1", "주말은 16일, 17일뿐이에요")
add("T06_jan16", [20, 52, 96], "grid", *a("A02_jan16"), cols=4, f0=60, f1=40, cells=A["A02_jan16"]["cells"], **ak("A02_jan16"))
rk("T07_start", [25, 57], *a("U0104_start"), A["U0104_start"]["rows"], **ak("U0104_start"))
rk("T08_janmoney", [24], "1월 재물운", "좋은 띠 순위", o(T6.BY["E_jan_money"]), "새해 첫 지출은 하루만 참기", "1월은 쇠를 넣어 둔 흙의 달, 불 띠와 나무 띠에게 재물이에요", "paper")
rk("T09_2027", [26], "2027년 운이 좋은", "띠 순위", o(T6.BY["A_2027_rank"]), "낮은 순위도 생일 보면 달라요", "2027년 글자 양과 짝, 같은 편, 같은 방향 순서예요", "paper")
add("T10_helperdigit", [32, 49, 281], "dig", "나를 도와주는 띠", "태어난 해 끝자리로", rows=A["A03_helper"]["rows"], **ak("A03_helper"))
rk("T11_child", [36, 71], *a("U0105_child"), A["U0105_child"]["rows"], **ak("U0105_child"))
add("T12_samjae", [37], "st", "2027년 삼재", "끝나는 띠는?", rows=[(x, y) for x, y in T6.BY["G_samjae"]["rows"]], s0=78, s1=66, foot="마지막 해엔 묵은 짐부터 정리", why="세 띠씩 3년을 지난다는 민속이에요. 나쁜 해라는 뜻은 아니에요")
DA = (246, 241, 228), (40, 38, 42), (30, 78, 142), (184, 40, 34), (222, 164, 44)
add("T13_color", [43, 73, 283], "sw", "나는 무슨 색 띠?", "태어난 해 끝자리로", rows=[(r[0], r[1], r[2], DA[i]) for i, r in enumerate(A["A04_color"]["rows"])], **ak("A04_color"))
rk("T14_hard", [47], "2027년 마음고생", "끝나는 띠 순위", o(T3.BY["W05_hard_times_end"]), "끝났다고 소리 내서 말하기", "토끼, 돼지, 양은 민속에서 말하는 삼재가 2027년으로 끝나요", "paper")
rk("T15_move", [48, 79], "2027년 이사 운", "들어오는 띠 순위", o(T6.BY["F_2027_move"]), "옮기기 전에 버리는 게 먼저", "2027년과 마주 보는 소띠, 역마가 든 뱀띠부터예요")
rk("T16_money0108", [51, 59], "1월 8일부터 14일", "재물운 좋은 띠", mr(2027, 1, 8), "들어온 돈은 사흘 두고 쓰기", M7, "paper", url=1, sub=2)
add("T17_two", [54, 82, 285], "two", *a("A05_two"), **{x: A["A05_two"][x] for x in ("ha", "hb", "a", "b")}, **ak("A05_two"))
add("T18_half", [58, 81], "half", *a("U0107_half"), **{x: [(z[0] + "띠", z[1]) for z in A["U0107_half"][x]] if x in "ab" else A["U0107_half"][x] for x in ("ha", "hb", "a", "b")}, **ak("U0107_half"), th="night")
add("T19_month1", [66, 107, 287], "kyv", *a("A08_month1"), rows=[(z + "띠", Y5[z][:4], m) for z, m in A["A08_month1"]["rows"]], **ak("A08_month1"))
rk("T20_work", [70, 91], "2027년 일복", "터지는 띠 순위", o(T4.BY["N0105_workluck"]), "1위는 휴가부터 잡아 두세요", "2027년 불이 쇠 띠를 다듬어요. 그다음은 양과 가까운 순서")
add("T21_cash", [76, 128, 290], "two", *a("A07_cash"), **{x: A["A07_cash"][x] for x in ("ha", "hb", "a", "b")}, **ak("A07_cash"))
rk("T22_late", [80, 103], "말년복", "타고난 띠 순위", o(T7.BY["Q01_late"]), **bz(T7.BY["Q01_late"]))
NM = {1: "한 닢", 2: "두 닢", 3: "세 닢", 4: "네 닢", 5: "다섯 닢"}
add("T23_coin", [88, 115, 292], "grid", "2027년 내 재물운", "엽전 몇 닢일까?", cols=6, f0=46, n0="K", f1=36, n1="S", gap=8, cells=[(z[0][:2], NM[z[1]], z[1] == 5) for z in A["A09_coin"]["cells"]], foot="한 닢이면 밥은 얻어먹기", why="태어난 해에서 찾으세요. 띠와 끝자리로 매긴 재미 점수예요")
rk("T24_week0111", [92, 93], *a("U0110_week"), A["U0110_week"]["rows"], **ak("U0110_week"), sub=1)
rk("T25_joy", [100, 153, 295], *a("A06_joy"), A["A06_joy"]["rows"], **ak("A06_joy"), th="paper")
rp = lambda k, idx, l1, l2, rows, foot, why, th="night", kind="rankp": add(k, idx, kind, l1, l2, foot, why, th, rows=rows)
rp("T26_rise", [104, 144], *b("N11_rise"), [(x + "띠", y) for x, y in B["N11_rise"]["rows"]], **bk("N11_rise"))
add("T27_slow", [110, 161, 297], "dig", *a("A10_slow"), rows=A["A10_slow"]["rows"], **ak("A10_slow"))
rp("T28_monthlate", [111], "태어난 달로 보는", "말년복 순위", T6.BY["D_month_late"]["rows"], "말년복은 오늘 안부에서 시작해요", "1, 4, 7, 10월은 곳간 달, 그다음은 거두는 계절 순서예요", "paper")
rk("T29_papers", [112, 159], *b("N12_papers"), B["N12_papers"]["rows"], **bk("N12_papers"))
add("T30_jan1", [119], "st", "1월생은 내 띠가", "다를 수 있어요", rows=[("87년 1월생", "호랑이띠로 봐요", "달력으로는 토끼띠"), ("97년 1월생", "쥐띠로 봐요", "달력으로는 소띠"), ("00년 1월생", "토끼띠로 봐요", "달력으로는 용띠")], s0=66, n0="K", s1=84, s2=46, foot="가족 중 1월생, 띠부터 다시 보기", why="사주는 1월 1일이 아니라 입춘(2월 4일 무렵)에 해가 바뀌어요")
rk("T31_food", [120, 184], *b("N13_food"), B["N13_food"]["rows"], **bk("N13_food"))
rk("T32_money0115", [122, 129], "1월 15일부터 21일", "재물운 좋은 띠", mr(2027, 1, 15), "지갑은 얇게, 영수증은 모으기", M7, "paper", url=1, sub=2)
rp("T33_monthhelper", [125], "태어난 달로 보는", "2027년 귀인 순위", T3.BY["X3_birth_month"]["rows"], "귀인은 먼저 연락하는 쪽에 와요", "2027년 양과 짝, 같은 편, 같은 방향인 달부터예요", "paper")
add("T34_pair", [126, 206], "st", *b("N14_pair"), rows=B["N14_pair"]["rows"], s0=66, s1=56, **bk("N14_pair"), th="night")
cm = []
for i, z in enumerate(C.Z):
    MZ = {m: m % 12 for m in range(2, 13)}; cm.append((z + "띠", " ".join(f"{m}월" for m, q in MZ.items() if C.EL_Z[q] == C.CAI[C.EL_Z[i]]), " ".join(f"{m}월" for m, q in MZ.items() if C.EL_Z[q] == C.EL_Z[i])))
add("T35_moneymonth", [133, 199], "days", "2027년 재물운", "좋은 달, 지킬 달", rows=cm, head=[("좋은 달", 322, "lm"), ("지갑 지킬 달", 640, "lm")], foot="지킬 달엔 큰 지출만 미루기", why="달 글자가 내 띠의 재물이면 좋은 달, 나와 같으면 지킬 달", url=1, small=1, th="night")
Y3 = lambda z: "  ".join(Y5[z][:3]) + "년생"
add("T36_parents", [134], "st", "부모님이 이 띠라면", "2027년 자식 덕", rows=[("돼지띠", "47  59  71년생"), ("토끼띠", "51  63  75년생"), ("말띠", "54  66  78년생")], s0=92, s1=96, foot="생신엔 선물보다 전화 한 통", why="2027년 양과 같은 편인 돼지와 토끼, 짝인 말이에요")
add("T37_days2", [139, 136, 137], "kv", *a("A13_days2"), rows=kv(A["A13_days2"]), x=345, s1=70, **ak("A13_days2"))
add("T38_avoid", [142], "kyv", "2027년 큰 결정은", "이 달만 쉬어 가요", rows=[(z + "띠", Y5[z][:4], m) for z, m in zip(TT, "6월 7월 8월 9월 10월 11월 12월 10월 2월 3월 4월 5월".split())], foot="나머지 열한 달은 편하게", why="내 띠와 마주 보거나 걸리는 달이에요. 하루만 미뤄도 돼요")
add("T39_bestday", [143, 165], "kv", *b("N16_bestday"), rows=kv(B["N16_bestday"]), x=345, s1=68, **bk("N16_bestday"), th="night")
add("T40_lump", [149], "st", "2027년 목돈 챙길", "기회가 보이는 띠", rows=[("쥐띠", "48  60  72  84", "96, 08년생도 쥐띠예요"), ("돼지띠", "47  59  71  83", "95, 07년생도 돼지띠예요")], s0=110, s1=116, s2=50, foot="기회는 보여도 큰돈은 두 번 확인", why="물 띠에게 2027년 불은 재물 글자예요. 금액 이야기는 아니에요")
rk("T41_week0118", [150, 151], *a("U0117_week"), A["U0117_week"]["rows"], **ak("U0117_week"), sub=1)
add("T42_digit27", [158, 170], "kv", "끝자리로 보는", "나의 2027년", rows=B["N18_digit"]["rows"], x=300, s0=96, n0="K", s1=70, s2=40, **bk("N18_digit"), th="night")
add("T43_kids", [164, 190], "grid", "2027년 붉은 양의 해", "자녀 손주는 몇 점?", cols=6, f0=34, n0="B", f1=66, n1="K", gap=6, cells=B["N19_kids"]["cells"], **bk("N19_kids"))
add("T44_party", [169, 241], "kv", *b("N20_party"), rows=B["N20_party"]["rows"], x=360, s0=90, s1=74, s2=40, **bk("N20_party"), th="night")
rk("T45_money0122", [172, 179], "1월 22일부터 28일", "재물운 좋은 띠", mr(2027, 1, 22), "25일 월급날, 나갈 돈부터 떼기", M7, "paper", url=1, sub=2)
add("T46_baby", [176], "st", "2027년 1월생 아기", "사주로는 말띠예요", rows=[("말띠", "2월 4일 오전 10시 45분까지", "1월 1일부터 태어난 아기"), ("양띠", "2월 4일 오전 10시 46분부터", "입춘부터 태어난 아기"), ("설날 기준", "2월 7일부터 양띠", "집에서는 이렇게 보기도 해요")], s0=80, s1=58, s2=44, foot="띠를 물으면 어느 기준인지 함께", why="사주는 입춘을 새해 첫날로 봐요")
rk("T47_moon", [177, 178], *b("N21_moon"), B["N21_moon"]["rows"], **bk("N21_moon"), th="navy")
add("T48_month2", [183, 209], "kv", *b("N22_month"), rows=kv(B["N22_month"]), x=420, s1=70, **bk("N22_month"), th="night")
CL = {"흰색": DA[0], "빨강": DA[3], "검정": DA[1], "초록": (38, 110, 78), "노랑": DA[4]}
add("T49_luckcolor", [189, 222], "color", *b("N23_color"), rows=[(r[0] + "띠", r[1], CL[r[1]], r[3]) for r in B["N23_color"]["rows"]], **bk("N23_color"))
rk("T50_week0125", [193, 194], "1월 25일부터 31일", "운이 좋은 띠 순위", o(T6.BY["J4_week0125"]), "한 달 버틴 나한테 밥 한 번", W7, sub=1)
add("T51_tail", [198, 232], "dig", *b("N25_tail"), rows=B["N25_tail"]["rows"], **bk("N25_tail"))
rk("T52_feb", [203, 204], *b("N26_feb"), B["N26_feb"]["rows"], **bk("N26_feb"))
rp("T53_couple", [208, 236], *b("N27_couple"), B["N27_couple"]["rows"], **bk("N27_couple"), kind="pairs")
rk("T54_money0129", [211, 215], "1월 29일부터 2월 4일", "재물운 좋은 띠", mr(2027, 1, 29), "장보기 전에 냉장고부터 열기", M7, "paper", url=1, sub=2)
son("T55_son2", [214, 220], "N28_son2", "6일은 설 전날, 길부터 확인")
def good(k, idx, y, m, foot, th="paper"): g = C.good(y, m); add(k, idx, "days", f"{y}년 {m}월", "내 띠 좋은 날", foot, "좋은 날은 내 띠와 짝인 날, 쉬어 갈 날은 마주 보는 날이에요", th, rows=[(z + "띠", " ".join(map(str, g[z][0])), " ".join(map(str, g[z][1]))) for z in C.Z], head=[("좋은 날", 322, "lm"), ("쉬어 갈 날", 652, "lm")], url=1)
good("T56_febdays", [224, 217], 2027, 2, "약속은 좋은 날에, 집안일은 쉬는 날에")
add("T57_smile", [219, 225], "grid", "2027년 웃을 일 많은", "출생연도 열여덟", cols=3, f0=68, f1=42, cells=B["N29_smile"]["cells"], **bk("N29_smile"))
# 2월
rk("T58_week0201", [230, 231], "2월 1일부터 7일", "운이 좋은 띠 순위", o(T7.BY["Q07_week0201"]), "장보기는 하루 먼저가 이겨요", W7, sub=1)
rk("T59_seol", [234, 235], "2027년 설에 반가운", "소식 듣는 띠 순위", o(T7.BY["Q08_seol"]), **bz(T7.BY["Q08_seol"]), th="paper")
rk("T60_febmoney", [238, 239], "2027년 2월", "재물운 좋은 띠", o(T6.BY["M_feb_money"]), "세뱃돈은 봉투부터 준비하기", "2월은 나무의 달, 쇠 띠에게 나무는 재물이에요")
rk("T61_money0205", [242, 248, 249], *a("C1_money0205"), A["C1_money0205"]["rows"], **ak("C1_money0205"), th="paper", sub=2)
add("T62_gold", [245, 246], "gold", "늦게 갈수록 피는", "출생연도 열둘", rows=[(z + "띠", Y5[z][:5], f"{T7.GOLDY[z] % 100:02d}") for z in TT], **bz(T7.BY["Q09_gold"]), th="night")
add("T63_ipchun", [250, 252], "st", "오늘 입춘", "대문에 이 글 붙여요", rows=T4.BY["N0204_ipchun"]["rows"], s0=54, s1=66, foot="붙이는 김에 현관 정리도 같이", why="입춘은 사주에서 한 해가 시작되는 날이에요")
add("T64_yut", [255, 256], "st", "설날 윷놀이 팀", "같은 편 띠끼리", rows=[(x, S(y).replace("2027년 유리해요", "제일 유리해요")) for x, y in T4.BY["N0207_yut"]["rows"]], s0=80, s1=64, foot="지는 팀이 설거지, 웃으면서", why="세 띠가 한 편을 이루는 삼합이에요", th="night")
WC = [DA[0], DA[3], DA[1], (34, 46, 96), DA[3], (38, 110, 78), (38, 110, 78), (118, 30, 48), (206, 182, 142), DA[4], DA[3], DA[0]]
add("T65_wear", [261, 259, 260], "color", *a("B02_wear"), rows=[(r[0] + "띠", r[1], WC[i]) for i, r in enumerate(A["B02_wear"]["rows"])], **ak("B02_wear"))
add("T66_wish", [264, 272], "kv", "설날 단톡방에", "띠별 덕담 한 줄", rows=list(zip([z + "띠" for z in TT], "말 한마디로 복 짓는 한 해 되세요|바뀌는 판에서 더 단단해지세요|꾸준함이 빛 보는 한 해 되세요|미뤄 둔 일, 2027년엔 꼭 이루세요|내 일부터 챙기는 한 해 되세요|좋은 흐름을 함께 타는 한 해 되세요|든든한 짝과 함께 달리세요|내 띠의 해, 하나만 크게 이루세요|재주가 제값 받는 한 해 되세요|정리한 만큼 복이 드는 한 해 되세요|따뜻한 말이 더 멀리 가는 한 해 되세요|좋은 사람이 모이는 한 해 되세요".split("|"))), x=325, s0=54, s1=44, foot="복 많이 받으세요 뒤에 이 한 줄", why="2027 띠별 한 줄을 덕담으로 바꿨어요")
add("T67_food", [266, 276, 277], "kv", *a("B03_food"), rows=[(r[0] + "띠", r[1]) for r in A["B03_food"]["rows"]], x=420, s1=72, **ak("B03_food"))
rk("T68_parent", [271, 270], "자식이 먼저 챙기는", "부모님 띠 순위", o(T7.BY["Q10_parent"]), **bz(T7.BY["Q10_parent"]))
rk("T69_week0208", [278, 279], "2월 8일부터 14일", "운이 좋은 띠 순위", lr(2027, 2, 8), "연휴 다음 날은 반만 하기", W7, url=1, sub=1)
add("T70_partner", [282], "kv", "내 띠의 짝꿍 띠", "가족 중에 있을까?", rows=T4.BY["N0208_partner"]["rows"], x=325, s0=54, s1=46, foot="짝꿍 띠한테는 부탁도 쉽게", why="열두 띠가 둘씩 짝을 이루는 육합이에요", th="night")
add("T71_days3", [286, 289], "kv", *a("D1_days0210"), rows=kv(A["D1_days0210"]), x=345, s1=70, **ak("D1_days0210"))
add("T72_hour", [291], "kv", "태어난 시간으로 보는", "겉과 속", rows=[(x.replace("~", ""), y) for x, y in T4.BY["N0210_hour"]["rows"]], x=420, s0=46, s1=46, foot="태어난 시는 엄마가 제일 잘 알아요", why="적힌 시각부터 두 시간씩이에요. 한국은 30분 늦춰 봐요", th="night")
rk("T73_money0212", [294, 299], *a("C2_money0212"), A["C2_money0212"]["rows"], **ak("C2_money0212"), th="paper", sub=2)
add("T74_feb16", [296, 300], "grid", *a("G1_feb16"), cols=4, f0=60, f1=40, cells=A["G1_feb16"]["cells"], **ak("G1_feb16"))
add("T75_momdaughter", [302], "st", "엄마와 딸이 이 짝이면", "평생 친구처럼", rows=[(x.replace(" +", ","), y) for x, y in T3.BY["W02_mom_daughter"]["rows"]], s0=66, s1=56, foot="이번 주말, 엄마랑 커피 한 잔", why="띠 여섯 쌍의 짝이에요. 엄마와 딸 자리는 바뀌어도 같아요", th="night")
rk("T76_people", [304], "인복", "타고난 띠 순위", o(T7.BY["Q13_people"]), **bz(T7.BY["Q13_people"]), th="paper")
rk("T77_confess", [306], "오늘 고백하기 좋은", "띠 순위", o(T3.BY["W04_valentine"]), "12위도 초콜릿 하나면 뒤집어요", "2월 14일은 쥐의 날, 쥐와 짝이고 같은 편인 순서예요", "wine")
rk("T78_week0215", [308], "2월 15일부터 21일", "운이 좋은 띠 순위", lr(2027, 2, 15), "월급날 앞엔 약속 하나만", W7, url=1, sub=1)
add("T79_double", [309], "rankp", "재물복 타고난 띠", "달까지 맞으면 겹복", rows=T7.BY["Q14_double"]["rows"], s1=62, x=560, **bz(T7.BY["Q14_double"]))
add("T80_five", [311], "st", "내 띠는", "무슨 기운일까?", rows=T7.BY["Q15_five"]["rows"], s0=66, s1=66, **bz(T7.BY["Q15_five"]), th="night")
add("T81_school", [314], "st", "2027년 3월 입학", "우리 아이는 무슨 띠?", rows=T3.BY["W07_school"]["rows"], s0=60, s1=68, foot="이름표는 아이 손으로 쓰게 하기", why="초등학교는 만 6세가 된 다음 해 3월에 입학해요")
rk("T82_money0219", [316, 318], *a("C3_money0219"), A["C3_money0219"]["rows"], **ak("C3_money0219"), th="paper", sub=2)
rk("T83_grow", [317], "자식이 잘 풀리는", "부모 띠 순위", o(T7.BY["Q16_grow"]), **bz(T7.BY["Q16_grow"]))
add("T84_tailpair", [321], "st", "부부 생년 끝자리", "이 둘이면 타고난 짝", rows=T7.BY["Q17_digit"]["rows"], s0=84, n0="K", s1=60, foot=T7.BY["Q17_digit"]["hansu"], why="끝자리는 사주의 하늘 글자, 다섯 칸 떨어지면 합이에요")
add("T85_fullmoon", [324], "st", "내일 정월대보름", "아침에 이 순서대로", rows=T3.BY["W11_daeboreum"]["rows"], s0=58, s1=64, foot="소원은 하나만, 소리 내서", why="대답하면 '내 더위 사 가라' 하는 더위팔기 풍속이에요", th="navy")
rk("T86_week0222", [326], "2월 22일부터 28일", "운이 좋은 띠 순위", o(T7.BY["Q18_week0222"]), "짧은 2월, 미룬 것 하나만 끝내기", W7, sub=1)
rk("T87_mar", [328], "2027년 3월", "운이 좋은 띠 순위", o(T3.BY["W12_march_rank"]), "3월 첫 주엔 새 약속 하나", "3월은 토끼의 달, 토끼와 짝이거나 같은 편부터예요", "paper")
rk("T88_like", [330], "사람이 따르는", "띠 순위", o(T7.BY["Q19_like"]), **bz(T7.BY["Q19_like"]))
add("T89_inlaw", [333], "st", "시어머니와 며느리", "말이 통하는 띠", rows=[(x, S(y).replace("2027년 제일", "2027년에 제일")) for x, y in T3.BY["W14_inlaw_talk"]["rows"]], s0=78, s1=62, foot="반찬 칭찬은 먼저, 조언은 나중", why="세 띠가 한 편을 이루는 삼합, 열두 띠가 네 묶음이에요")
rk("T90_money0226", [335, 337], *a("C4_money0226"), A["C4_money0226"]["rows"], **ak("C4_money0226"), th="paper", sub=2)
rk("T91_marmoney", [336], "2027년 3월", "재물운 좋은 띠", o(T7.BY["Q20_marmoney"]), **bz(T7.BY["Q20_marmoney"]))
add("T92_first", [339, 340], "kyv", *a("O1_first"), rows=[(z + "띠", Y5[z][:4], m) for z, m in A["O1_first"]["rows"]], **ak("O1_first"))
good("T93_mardays", [342], 2027, 3, "개학 주엔 약속 하나만", "night")
add("T94_papers24", [343, 344], "grid", *a("P1_papers24"), cols=4, f0=56, f1=38, cells=A["P1_papers24"]["cells"], **ak("P1_papers24"))
add("T95_study", [346], "rankp", "새 학기 공부운 순위", "우리 손주는 몇 위?", "순위보다 가방부터 같이 싸 주기", "2027년 공부 별(문창)이 닭 글자에 들어요. 그다음은 흙 띠예요", "night", rows=T7.BY["Q22_study"]["rows"], s1=60, x=520)
# 3월
rk("T96_week0301", [347], "3월 1일부터 7일", "운이 좋은 띠 순위", lr(2027, 3, 1), "새 학기 첫 주는 일찍 자기", W7, url=1, sub=1)
add("T97_age", [349], "age", "2027년 우리 가족", "만 나이 한 장", rows=[(z + "띠", [(f"{y % 100:02d}", 2027 - y) for y in range(1960, 2008) if Z(y) == z]) for z in TT], foot="나이 헷갈리면 이 표부터", why="2027년 생일이 지난 뒤의 만 나이예요. 생일 전이면 한 살 빼요")
rk("T98_money0305", [350, 353], *a("C5_money0305"), A["C5_money0305"]["rows"], **ak("C5_money0305"), th="paper")
add("T99_love", [351], "kv", "2027년 좋은 인연", "먼저 오는 띠 순서", rows=T7.BY["Q24_love"]["rows"], x=325, s0=54, s1=46, foot="인연은 약속을 잡아야 와요", why="좋은 인연 별(홍란, 천희)이 드는 달을 3월부터 셌어요", th="wine")
SON = [x for m in (3, 4, 5) for x in K.son(2027, m) if (x[0], x[1]) <= (5, 5)]
add("T100_son3", [352], "kv", "3월부터 어린이날까지", "손 없는 날 열두 번", rows=[(f"{m}월 {d}일 {w}요일", f"음력 {lm}월 {ld}일") for m, d, w, lm, ld, _ in SON], x=590, s0=58, n0="K", s1=46, wk=1, foot="쉬는 날은 3월 7일, 27일, 4월 25일, 5월 5일", why="음력 끝자리 9와 0인 날, 손이 하늘로 올라가 쉰다는 민속", url=1)
for n, (k, i, l, d, f) in enumerate((("T101_week0308", 356, "3월 8일부터 14일", (3, 8), "꽃샘추위엔 따뜻한 밥이 먼저"), ("T102_week0315", 359, "3월 15일부터 21일", (3, 15), "좋은 날엔 창문부터 열기"), ("T103_week0322", 360, "3월 22일부터 28일", (3, 22), "월급날 든 주, 나갈 돈부터"), ("T105_week0329", 362, "3월 29일부터 4월 4일", (3, 29), "꽃구경은 사람 적은 날로"))): rk(k, [i], l, "운이 좋은 띠 순위", lr(2027, *d), f, W7, url=1)
APR = [z for _, _, z in sorted((-C.sc(i, 4), C.BASE.index(z), z) for i, z in enumerate(C.Z))]
rk("T104_apr", [361], "2027년 4월", "운이 좋은 띠 순위", APR, "순위가 낮으면 꽃부터 보고 오기", "4월은 용의 달, 용과 짝이거나 같은 편부터예요", url=1)
good("T106_aprdays", [363], 2027, 4, "봄 약속은 좋은 날 하나면 충분", "night")
for k in ("T06_jan16", "T57_smile", "T74_feb16", "T94_papers24"): T[k]["gold"] = 1
import json
FT = json.load(open(H / "foot.json")) if (H / "foot.json").exists() else {}  # 글에 적힌 한 수와 같게
for k, v in FT.items(): T[k]["foot"] = v
if __name__ == "__main__":
    it = json.load(open("/home/claude/wk3/items.json")); used = [i for v in MAP.values() for i in v]; assert len(used) == len(set(used)); print(len(T), len(used))
# 기념일 표(2027-01-02 저녁 추가)
rk("T107_daeboreum", [], "정월대보름 달 보고", "소원 빌기 좋은 띠", "말 돼지 토끼 뱀 양 닭 원숭이 호랑이 용 개 쥐 소".split(), "소원은 하나만, 소리 내서", "2월 21일은 양의 날, 양과 짝이거나 같은 편인 띠부터예요", "navy")
rk("T109_white", [], "화이트데이에 마음", "받기 좋은 띠 순위", "닭 쥐 원숭이 호랑이 용 뱀 말 돼지 양 소 토끼 개".split(), "12위는 먼저 건네면 1위", "3월 14일은 용의 날, 용과 짝이고 같은 편인 순서예요", "wine")
# 2027-01-02 밤: 잘된 제목(운, 재물운, 날짜, 삼재)으로 새로 만든 표와, 같은 순위에 제목만 고친 표
U = {}
def up(k, kind, l1, l2, foot, why, th, **kw): U[k] = dict(kind=kind, th=th, l1=l1, l2=l2, foot=foot, why=why, mus=kw.pop("mus", "A"), **kw)
def moneyday(a, n):
    o = []
    for i, z in enumerate(C.Z):
        me = C.EL_Z[i]; c = C.CAI[me]; A1 = []; B1 = []
        for d in C.days(a, n):
            k = C.dayidx(d); g, b_ = C.EL_G[k % 10], C.EL_Z[k % 12]; q = C.sc(i, k % 12)
            A1.append((-(2 * (g == c) + 2 * (b_ == c) + (q >= 2) - 3 * (q == -3)), d)); B1.append((-(2 * (g == me) + 2 * (b_ == me) + (q == -3) - 3 * (q >= 2)), d))
        two = sorted(x[1] for x in sorted(A1)[:2]); one = [x[1] for x in sorted(B1) if x[1] not in two][0]; o.append((z + "띠", f"{two[0].day}일 {two[1].day}일", f"{one.day}일"))
    return o
def moneymon(ms):
    """달의 위아래 글자에 내 띠의 재물이 몇 번 드는지(정미년 달 글자)"""
    G = {2: 8, 3: 9, 4: 0, 5: 1, 6: 2, 7: 3, 8: 4, 9: 5, 10: 6, 11: 7, 12: 8}; r = []
    for i, z in enumerate(C.Z):
        c = C.CAI[C.EL_Z[i]]; p = sum(2 * (C.EL_G[G[m]] == c) + 2 * (C.EL_Z[m % 12] == c) + (C.sc(i, m % 12) >= 2) - (C.sc(i, m % 12) == -3) for m in ms); r.append((-p, C.M27.index(z), z))
    return [x[2] for x in sorted(r)]
def moneyspan(a, n):
    r = []
    for i, z in enumerate(C.Z):
        c = C.CAI[C.EL_Z[i]]; p = 0
        for d in C.days(a, n): k = C.dayidx(d); q = C.sc(i, k % 12); p += 2 * (C.EL_G[k % 10] == c) + 2 * (C.EL_Z[k % 12] == c) + (q >= 2) - (q == -3)
        r.append((-p, C.M27.index(z), z))
    return [x[2] for x in sorted(r)]
yr = lambda order: [(z + "띠", Y5[z][:4]) for z in order]
HD = [("재물운 좋은 날", 366, "lm"), ("지갑 닫을 날", X1_, "rm")] if (X1_ := 942) else 0
up("N1_moneyday1", "md", "1월 재물운 좋은 날", "지갑 닫을 날", "좋은 날 받은 돈은 사흘 두기", "내 띠의 재물 글자가 드는 날이에요. 금액 이야기는 아니에요", "green", rows=moneyday(date(2027, 1, 5), 27), head=HD, nx="내일은 내 띠 제일 좋은 하루")
up("N2_samjae12", "sj", "내 띠 삼재는", "언제 들고 날까?", "마지막 해엔 묵은 짐부터 정리", "세 띠씩 3년을 지난다는 민속이에요. 나쁜 해라는 뜻은 아니에요", "brown", rows=[(z + "띠", Y5[z][:4], {"돼지": "2027년에 끝", "토끼": "2027년에 끝", "양": "2027년에 끝", "호랑이": "2028~2030", "말": "2028~2030", "개": "2028~2030", "뱀": "2031~2033", "닭": "2031~2033", "소": "2031~2033"}.get(z, "2034~2036")) for z in C.Z], nx="내일은 이번 주 운 순위")
up("N3_seolmoney", "rank", "설날 전까지", "재물운 좋은 띠", "세뱃돈은 봉투부터 준비하기", "1월 15일부터 설 전날까지 재물 글자가 드는 날을 셌어요", "wine", rows=yr(moneyspan(date(2027, 1, 15), 23)), nx="내일은 2027년 직장운 순위")
up("N4_half1money", "rank", "2027년 상반기", "재물운 좋은 띠", "번 달에 반은 떼어 두기", "2월부터 7월까지 내 띠의 재물 글자가 드는 달을 셌어요", "navy", rows=yr(moneymon(range(2, 8))), nx="내일은 내 띠 좋은 달 두 번")
up("N5_half2money", "rank", "2027년 하반기", "재물운 좋은 띠", "늦게 오는 돈이 오래 가요", "8월부터 12월까지 내 띠의 재물 글자가 드는 달을 셌어요", "green", rows=yr(moneymon(range(8, 13))), site=1)
up("N6_moneyday2", "md", "2월 재물운 좋은 날", "지갑 닫을 날", "세뱃돈 나가는 날은 빼고 봐요", "내 띠의 재물 글자가 드는 날이에요. 금액 이야기는 아니에요", "paper", rows=moneyday(date(2027, 2, 1), 28), head=HD, nx="토요일엔 2월 내 띠 좋은 날")
def ren(k, src, **kw): U[k] = {**T[src], **kw}
ren("R1_bestday", "T39_bestday", nx="내일은 이번 주 재물운 순위")
ren("R2_month2", "T48_month2", nx="내일은 내 띠 삼재 보는 표")
ren("R3_moneymonth", "T35_moneymonth", url=0, site=1, big=1, th="navy", head=[("좋은 달", 322, "lm"), ("지갑 지킬 달", 694, "lm")])
ren("R4_rise", "T26_rise", l1="작년보다 운이", l2="트이는 띠 순위", nx="내일은 설 전 재물운 순위")
ren("R5_job", "T20_work", l1="2027년 직장운", l2="좋은 띠 순위")
ren("R6_start", "T07_start", l1="2027년 시작운", l2="좋은 띠 순위")
ren("R7_child", "T11_child", l1="2027년 자식운", l2="좋은 띠 순위")
ren("R8_late", "T22_late", l1="말년운이", l2="좋은 띠 순위")
for k_, t_ in dict(R1_bestday="paper", N4_half1money="paper", R2_month2="plum", N2_samjae12="paper", R4_rise="paper", N3_seolmoney="wine", R5_job="paper", R6_start="navy", N5_half2money="green", R7_child="paper", N6_moneyday2="paper", R8_late="wine").items(): U[k_]["th"] = t_
for k_ in ("R1_bestday", "R2_month2", "N6_moneyday2", "N3_seolmoney"): U[k_]["mus"] = "C"
for k_ in [x for x in U if x[0] == "N"]: U[k_ + "_tk"] = {a: b for a, b in U[k_].items() if a not in ("nx", "site")}
# 2027-01-02 밤: 일요일 표. 화면 제목에 '이번 주'를 넣는다
WK = dict(W0104=("T04_week0104", "1월 4일부터 10일"), W0111=("T24_week0111", "1월 11일부터 17일"), W0118=("T41_week0118", "1월 18일부터 24일"), W0125=("T50_week0125", "1월 25일부터 31일"), W0201=("T58_week0201", "2월 1일부터 7일"), W0208=("T69_week0208", "2월 8일부터 14일"), W0215=("T78_week0215", "2월 15일부터 21일"), W0222=("T86_week0222", "2월 22일부터 28일"), W0301=("T96_week0301", "3월 1일부터 7일"), W0308=("T101_week0308", "3월 8일부터 14일"))
for k_, (s_, d_) in WK.items(): ren(k_, s_, l1="이번 주 운 좋은 띠", l2=d_, sub=0 if k_ == "W0104" else 1)  # 01-03 편은 안내가 없는 비교용
