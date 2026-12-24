# 홍책사 스레드 순위 글 8편(2026-12-24). 글만, 답글에 근거와 주소. 옛 글 원문은 backup_sched_261224.json에 있다.
import sys, json, re
sys.path[:0] = ["../261219b", "../261213"]
from tables6 import BY
import tables3
from posts3 import BAD, WORDS
def line(rows):
    o = [r[0] for r in rows]
    return "\n".join(", ".join(f"{i+1} {o[i]}" for i in range(a, a + 4)) for a in (0, 4, 8))
W = "이레 동안 내 띠와 짝이거나 같은 편인 날을 세어 순서를 매겼어요. 매주 일요일에 올려요."
Y = "1월생과 입춘 전 2월생은 앞 해 띠로 보세요."
P = [
 (456055352, "6020553304274652773", "2026-12-25", "2027년 1월 운이 좋은 띠 순위예요.", tables3.BY["X1_jan_rank"], "나는 몇 위예요?", "1월은 소의 달이라 소와 짝인 쥐띠가 1위예요. " + Y),
 (456055362, "-8632770056797732636", "2026-12-27", "내일부터 해 넘어갈 때까지, 운이 좋은 띠 순위예요.", BY["J0_week1228"], "연말 약속, 몇 위가 제일 많아요?", W),
 (456055709, "-8481435630391377219", "2026-12-30", "태어난 달로 보는 말년복 순위예요.", None, "부모님은 몇 월생이세요?", "10월은 가을걷이를 곳간에 넣는 달이라 1위로 봐요."),
 (456055735, "3739140841192703384", "2027-01-01", "2027년 운이 좋은 띠 순위예요.", BY["A_2027_rank"], "우리 집 1등은 누구예요?", "2027년은 양의 해라 양과 짝인 말띠가 1위예요. " + Y),
 (456055746, "7205574026136472941", "2027-01-03", "내일부터 한 주, 쥐띠가 8위에서 1위로 올라와요.", BY["J1_week0104"], "나는 올랐어요, 내려갔어요?", W),
 (456056533, "158019130818971660", "2027-01-10", "내일부터 한 주, 말띠가 10위에서 1위로 올라와요.", BY["J2_week0111"], "나는 올랐어요, 내려갔어요?", W),
 (456056914, "-7022261488808476519", "2027-01-17", "내일부터 한 주, 꼴찌였던 소띠가 3위로 올라와요.", BY["J3_week0118"], "지난주랑 몇 계단 차이 나요?", W),
 (456057677, "-4971860948725708791", "2027-01-24", "내일부터 한 주, 11위와 12위가 1위와 2위로 뒤집혀요.", BY["J4_week0125"], "나는 지금 몇 위예요?", W),
]
rk = lambda k, t: [r[0] for r in BY[k]["rows"]].index(t) + 1
assert rk("J0_week1228", "쥐") == 8 and rk("J1_week0104", "쥐") == 1 and rk("J1_week0104", "말") == 10 and rk("J2_week0111", "말") == 1
assert rk("J2_week0111", "소") == 12 and rk("J3_week0118", "소") == 3 and rk("J3_week0118", "원숭이") == 11 and rk("J3_week0118", "닭") == 12 and rk("J4_week0125", "원숭이") == 1 and rk("J4_week0125", "닭") == 2
M = "1위 10월생, 2위 7월생, 3위 1월생\n그다음은 4, 9, 8, 11, 12, 3, 2, 6, 5월생 차례예요."
assert [r[0] for r in BY["D_month_late"]["rows"]] == [f"{m}월생" for m in (10, 7, 1, 4, 9, 8, 11, 12, 3, 2, 6, 5)]
if __name__ == "__main__":
    n = 0
    for i, u, d, h, e, q, b in P:
        t = f"{h}\n{line(e['rows']) if e else M}\n{q}\n#운세"
        r = f"{b}\n생일만 넣으면 2027 정미년 요약을 무료로 먼저 볼 수 있어요. https://hongchaksa.kr/2027?ref=thr{d[5:7]}{d[8:]}\n재미와 자기 성찰을 위한 풀이예요."
        n += len(BAD.findall(t + r)) + sum(w in t + r for w in WORDS)
        td = {"isAiGenerated": False}
        info = {"autoPublish": True, "draft": False, "text": t, "providers": [{"network": "threads"}], "threadsData": td,
                "descendants": [{"autoPublish": True, "draft": False, "text": r, "providers": [{"network": "threads"}], "threadsData": td}],
                "publicationDate": {"dateTime": f"{d}T21:10:00", "timezone": "Asia/Seoul"}}
        print(i, u, len(t)); print(json.dumps(info, ensure_ascii=False, separators=(",", ":")))
    print("걸림", n)
