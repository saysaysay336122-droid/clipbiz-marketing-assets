# 2026-12-27 성장 전략 묶음의 예약 글. 낭독 6편(새 글), 순위표 v8 7편(영상 교체), 스레드 순위 글 7편(교체)
import json, sys, copy
from pathlib import Path
H = Path(__file__).resolve().parent
sys.path[:0] = [str(H), str(H.parent / "261224"), str(H.parent / "261224c"), str(H.parent / "261221")]
import tables6, tables7, tables4
B = json.load(open(H / "before.json")); RAW = "https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/main/w/261227/pub/"
NOTE = "홍책사는 가상인물, 재미와 자기 성찰을 위한 풀이예요."
def find(dt, net): return next(p for p in B if p["publicationDate"]["dateTime"].startswith(dt) and any(x["network"] == net for x in p["providers"]) and (p.get("instagramData") or {}).get("type") != "STORY" or (net == "story" and p["publicationDate"]["dateTime"].startswith(dt)))
R = {
 "R1_firstmonth": dict(t="2027년 좋은 달이 가장 먼저 오는 띠는? 늦은 띠부터 차례로", b="9월 용띠부터 2월 말띠, 돼지띠까지 열두 띠가 모두 나와요. 내 띠와 짝이거나 같은 편인 달을 세어 순서를 매겼어요.", h="내 달이 오기 전에 미뤄 둔 약속 하나만 먼저 잡기.", s="새 달력 거는 날, 가족 띠별로 동그라미 쳐 보세요.", q="우리 집에서 제일 먼저 좋은 달이 오는 사람은 누구예요?", ht="#좋은달", tag=["2027운세", "정미년", "띠별운세", "좋은달", "2027년띠운세", "홍책사"]),
 "R2_hard2026": dict(t="2026년에 제일 고생한 띠 넷, 1위는 본인만 몰라요", b="2026년 병오년 글자와 부딪히거나 겹친 순서예요. 4위 토끼띠, 3위 소띠, 2위 쥐띠, 그리고 1위.", h="고생했다는 말, 오늘은 나한테 먼저 하기.", s="올해 애쓴 가족한테 말 대신 이 영상을 보내 보세요.", q="올해 제일 고생한 사람, 우리 집에서는 누구예요?", ht="#한해마무리", tag=["2026년", "병오년", "띠별운세", "말띠", "쥐띠", "홍책사"]),
 "R3_apart": dict(t="가끔 봐야 더 애틋한 부모 자식 띠 여섯 쌍, 우리 집은?", b="쥐띠와 말띠, 소띠와 양띠, 호랑이띠와 원숭이띠, 토끼띠와 닭띠, 용띠와 개띠, 뱀띠와 돼지띠. 열두 띠에서 마주 보는 자리라 만나면 말이 많아져요.", h="이틀만 있다 오고, 사흘 뒤에 먼저 전화하기.", s="여섯 쌍에 들었다면 부모님께 먼저 보내 드리세요.", q="우리 집은 몇째 쌍이에요?", ht="#부모자식띠", tag=["부모자식띠", "띠궁합", "가족띠", "2027운세", "띠별운세", "홍책사"]),
 "R4_store": dict(t="환갑 지나서 곳간이 차는 띠 넷, 1위가 의외예요", b="소, 개, 용, 양은 사주에서 거둔 것을 넣어 두는 곳간 글자예요. 순서는 2027년과 가까운 쪽부터 매겼어요. 다른 띠도 태어난 날이나 시에 이 글자가 있을 수 있어요.", h="새해엔 통장 하나에 내 꿈 이름 붙이기.", s="올해 환갑 맞는 67년생 가족한테 보내 보세요.", q="네 띠 가운데 우리 집에 몇 명 있어요?", ht="#말년복", tag=["말년복", "환갑", "양띠", "띠별운세", "2027운세", "홍책사"]),
 "R5_turnaway": dict(t="참다 참다 한 번에 돌아서는 띠 넷, 1위는 누굴까요?", b="화를 안 내는 토끼띠, 말없이 단톡방에서 사라진 뱀띠. 띠마다 전해 오는 성격으로 쓴 재미 순위예요.", h="말이 짧아진 소띠한테는 오늘 밥 한 끼 사기.", s="요즘 답장이 짧아진 그 사람한테 보내 보세요.", q="제일 오래 참아 본 건 몇 년이에요?", ht="#소띠", tag=["소띠", "띠별성격", "뱀띠", "토끼띠", "띠별운세", "홍책사"]),
 "R6_lent": dict(t="빌려준 돈 달라는 말 못 하는 띠 넷, 1위는 누굴까요?", b="4위 말띠는 빌려준 걸 잊어버리고, 3위 양띠는 그 집 앞을 두 번 지나가요. 띠마다 전해 오는 성격으로 쓴 재미 순위예요.", h="빌려 달라는 말을 들으면 하룻밤 자고 대답하기.", s="늘 퍼 주는 우리 집 그분한테 보내 보세요.", q="빌려준 돈, 그냥 잊어버린 적 있어요?", ht="#돼지띠", tag=["돼지띠", "띠별성격", "양띠", "말띠", "띠별운세", "홍책사"]),
}
DT = {"R1_firstmonth": "2026-12-29", "R2_hard2026": "2026-12-31", "R3_apart": "2027-01-02", "R4_store": "2027-01-05", "R5_turnaway": "2027-01-07", "R6_lent": "2027-01-09"}
def cap(r): return f"{r['t']}\n\n{r['b']}\n\n홍책사 한 수: {r['h']}\n\n{r['s']}\n\n내 생일로 보는 2027 흐름은 hongchaksa.kr/2027\n\n{NOTE}\n\n{r['ht']} #2027운세 #홍책사"
J = []
for k, r in R.items():
    d = DT[k]; code = "r" + k[1] + d[5:].replace("-", ""); base = dict(autoPublish=True, draft=False, publicationDate=dict(dateTime=f"{d}T20:00:00", timezone="Asia/Seoul"), videoThumbnailUrl=RAW + f"{k}_cover.jpg", shortener=False, hasNotReadNotes=False, text=cap(r))
    J.append(dict(key=k + "_yt", op="create", date=f"{d}T20:00:00+09:00", info=dict(base, media=[RAW + f"{k}_y.mp4"], providers=[dict(network="youtube")], firstCommentText=f"{r['q']} 저녁마다 순위를 하나씩 올려요. 구독해 두면 찾기 쉬워요.",
             youtubeData=dict(title=r["t"], type="short", privacy="public", category="ENTERTAINMENT", tags=r["tag"], madeForKids=False, isAiGeneratedContent=True))))
    fb = dict(type="REEL", title=r["t"]); ig = dict(autoPublish=True, type="REEL", showReelOnFeed=True, isAiGenerated=True); alt = f"홍책사가 {r['t'].split(',')[0].split('?')[0]} 이야기를 띠 그림과 함께 읽어 주는 영상."
    if d in ("2027-01-02", "2027-01-05", "2027-01-09"):
        o = find(f"{d}T20:00", "instagram"); assert [x["network"] for x in o["providers"]] == ["instagram"], d
        J.append(dict(key=k + "_ig", op="update", id=str(o["id"]), uuid=o["uuid"], info=dict(base, media=[RAW + f"{k}_f.mp4"], providers=[dict(network="instagram"), dict(network="facebook")], mediaAltText=[alt], firstCommentText=f"{r['q']} 내 생일로 보기 hongchaksa.kr/2027?ref={code}f", facebookData=fb, instagramData=ig)))
    else:
        J.append(dict(key=k + "_fb", op="create", date=f"{d}T20:00:00+09:00", info=dict(base, media=[RAW + f"{k}_f.mp4"], providers=[dict(network="facebook")], mediaAltText=[alt], firstCommentText=f"{r['q']} 내 생일로 보기 hongchaksa.kr/2027?ref={code}f", facebookData=fb)))
# 20:30 스토리(01-02만 이미 있음)
st = next(p for p in B if p["publicationDate"]["dateTime"].startswith("2027-01-02T20:30")); J.append(dict(key="R3_story", op="update", id=str(st["id"]), uuid=st["uuid"], info=dict(autoPublish=True, draft=False, publicationDate=st["publicationDate"], text="", firstCommentText="", media=[RAW + "R3_apart_f.mp4"], providers=[dict(network=x["network"]) for x in st["providers"]], shortener=False, hasNotReadNotes=False, facebookData=dict(type="STORY"), instagramData=dict(autoPublish=True, type="STORY", isAiGenerated=True))))
# 순위표 v8: 영상과 표지만 교체. 12-29는 내용도 새로
V = {"S01_jandays": "2026-12-29", "S02_janmoney": "2026-12-31", "S03_week0104": "2027-01-03", "S04_helper": "2027-01-09", "S05_move": "2027-01-11", "S06_late": "2027-01-16", "S07_work": "2027-01-19"}
KEEP = ("text", "firstCommentText", "publicationDate", "mediaAltText", "shortener", "hasNotReadNotes")
for k, d in V.items():
    o = next(p for p in B if p["publicationDate"]["dateTime"].startswith(f"{d}T17:17")); i = {q: o[q] for q in KEEP if q in o}; i.update(autoPublish=True, draft=False, media=[RAW + f"{k}.mp4"], videoThumbnailUrl=RAW + f"{k}_cover.jpg", providers=[dict(network=x["network"]) for x in o["providers"]], youtubeData={q: v for q, v in o["youtubeData"].items()}, facebookData=o["facebookData"])
    if k == "S01_jandays":
        t = "2027년 1월, 띠별 좋은 날과 쉬어 갈 날"
        i["text"] = f"{t}\n\n쥐띠는 10일과 22일, 소띠는 9일과 21일처럼 내 띠와 짝이 되는 날을 좋은 날로 적었어요. 쉬어 갈 날은 내 띠와 마주 보는 날이라, 큰 결정만 하루 미루면 돼요.\n\n홍책사 한 수: 좋은 날엔 미룬 전화 한 통.\n\n새 달력 걸 때 가족 띠를 찾아 동그라미 쳐 두세요.\n\n내 생일로 보는 2027 흐름은 hongchaksa.kr/2027\n\n1월생과 입춘 전 2월생은 앞 해 띠로 봐요.\n\n{NOTE}\n\n#1월운세 #2027운세 #홍책사"
        i["firstCommentText"] = "1월에 제일 중요한 날은 며칠이에요?"; i["youtubeData"] = dict(i["youtubeData"], title=t, tags=["1월운세", "좋은날", "2027운세", "띠별운세", "일진", "홍책사"]); i["facebookData"] = dict(type="REEL", title=t)
    J.append(dict(key=k, op="update", id=str(o["id"]), uuid=o["uuid"], info=i))
# 스레드: 순위 글로 교체
rows = lambda e: [r[0] for r in e["rows"]]
TH = [("2026-12-28T21:10", "2027년 재물운이 좋은 띠 순위예요.", rows(tables6.BY["B_2027_money"]), "우리 집 지갑 담당은 몇 위예요?", "들어오고 나가는 돈이 잘 보이는 순서로 매겼어요. 버는 금액을 정해 주는 순위는 아니에요.", "thr1228"),
      ("2027-01-04T21:10", "2027년 자식 덕 보는 띠 순위예요.", rows(tables6.BY["H_2027_child"]), "부모님은 몇 위예요?", "부모님 띠로 봐요. 순위가 낮으면 이번 주에 전화 한 통 더 드리면 돼요.", "thr0104"),
      ("2027-01-06T21:10", "2027년 이사 운 들어오는 띠 순위예요.", rows(tables6.BY["F_2027_move"]), "올해 옮길 것 같은 사람은 몇 위예요?", "올해 글자와 마주 보는 소띠를 자리가 움직이는 1위로 봤어요.", "thr0106"),
      ("2027-01-08T21:10", "2027년 일복 터지는 띠 순위예요.", rows(tables4.BY["N0105_workluck"]), "내가 1위면 축하예요, 위로예요?", "올해 불이 쇠 띠를 다듬는다고 봐서 원숭이띠와 닭띠가 앞이에요.", "thr0108"),
      ("2027-01-11T21:10", "2027년 문서운이 좋은 띠 순위예요.", rows(tables6.BY["K_2027_papers"]), "계약이나 시험 앞둔 사람은 몇 위예요?", "집 계약, 자격증, 합격을 문서로 봐요. 올해 불이 흙 띠를 길러 준다고 풀어요.", "thr0111"),
      ("2027-01-13T21:10", "말년복 타고난 띠 순위예요.", rows(tables7.BY["Q01_late"]), "우리 부모님은 몇 위예요?", "개, 양, 소, 용은 거둔 것을 넣어 두는 곳간 글자라 앞에 뒀어요.", "thr0113")]
for dt, a, z, q, why, ref in TH:
    o = next(p for p in B if p["publicationDate"]["dateTime"].startswith(dt) and p["providers"][0]["network"] == "threads"); n = [f"{i + 1} {x}" for i, x in enumerate(z)]; body = f"{a}\n{', '.join(n[:4])}\n{', '.join(n[4:8])}\n{', '.join(n[8:])}\n{q}\n#운세"
    td = dict(replyControl="EVERYONE", type="POST", shareAsInstagramStory=False, isAiGenerated=False)
    J.append(dict(key="TH" + dt[5:10], op="update", id=str(o["id"]), uuid=o["uuid"], old=o["text"], info=dict(autoPublish=True, draft=False, publicationDate=o["publicationDate"], text=body, firstCommentText="", providers=[dict(network="threads")], shortener=False, hasNotReadNotes=False, threadsData=td,
             descendants=[dict(text=f"{why}\n내 생일로 보는 2027 흐름은 여기서 봐요. https://hongchaksa.kr/2027?ref={ref}\n재미와 자기 성찰을 위한 풀이예요.", providers=[dict(network="threads")], autoPublish=True, draft=False, threadsData=td, publicationDate=o["publicationDate"])])))
json.dump(J, open(H / "posts8.json", "w"), ensure_ascii=False, indent=1)
bad = "·・‧∙•→←↑↓…—–✓✔★☆※!✨"; ban = ["결론부터", "핵심은", "단순히", "특히 주목", "종합적으로", "이러한 관점", "시사점", "매우 중요", "효과적", "혁신", "획기적", "최적", "강력한", "한 단계 더", "솔루션", "시너지", "인사이트", "완벽 가이드", "총정리", "놓치지", "지금 바로"]
for j in J:
    s = json.dumps(j["info"], ensure_ascii=False)
    for c in bad:
        if c in s: print("기호", j["key"], c)
    for c in ban:
        if c in s: print("표현", j["key"], c)
    if j["key"].startswith("TH"): print(j["key"], len(j["info"]["text"].replace("#운세", "").strip())); print(j["info"]["text"])
    if "youtubeData" in j["info"]: assert len(j["info"]["youtubeData"]["title"]) <= 100
print(len(J), [(j["key"], j["op"]) for j in J])
