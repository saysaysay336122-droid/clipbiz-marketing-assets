"""2판 갱신 내용(updates_v2.json)에 3판 문안, 이미지, 영상, 시각 조정을 얹어 updates_v3.json 을 만든다.
시각: 클립비즈 유튜브 18:10 -> 16:10, 홍책사 일요일 유튜브 20:00 -> 16:07, 클립비즈 스레드 10:17 -> 08:47.
"""
import copy, json, re, sys
from pathlib import Path

D = Path(__file__).parent
sys.path.insert(0, str(D))
from meta import RAW

u2 = json.loads((D / "updates_v2.json").read_text(encoding="utf-8"))
spec = json.loads((D / "cards_v3_spec.json").read_text(encoding="utf-8"))
CH = (D / "changed_v3.txt").read_text().split()
ids = {}
for line in (D / "ids_v2.txt").read_text().split("\n"):
    if line.strip():
        k, kind, cid, old, uuid, new = line.split()
        ids[(kind, cid)] = (new, uuid)

REP = {
    "HC01": [("친구 띠와 간지, 생년 숫자만 보면 10초 만에 맞혀요.", "친구 띠와 간지, 생년 끝자리와 띠만 알면 10초 만에 맞혀요."),
             ("끝자리는 천간, 12로 나눈 나머지는 띠예요. 1990년생은 경오년, 2027년은 정미년.",
              "끝자리는 천간, 띠는 간지의 뒷글자예요. 1990년생 말띠는 경오년, 2027년 양띠 해는 정미년.")],
    "HC03": [("사주는 기록된 시각에서 한 시간을 빼서 봐요.", "사주는 기록된 시각에서 한 시간을 빼서 봐요. 끝나는 날 새벽 2시대는 두 번 있었어요.")],
    "HC06": [("중동지예요. 팥죽 먹는 해예요.", "중동지예요. 풍속대로라면 팥죽 먹는 해예요."),
             ("생일만 넣으면 무료 풀이를 먼저 볼 수 있어요. https://hongchaksa.kr/2027?ref=thhc06",
              "생일만 넣으면 2027 정미년 요약을 무료로 먼저 볼 수 있어요. https://hongchaksa.kr/2027?ref=thhc06")],
    "HC07": [("2027 양띠 해와 합이 되는 띠는 돼지, 토끼, 말이에요.\n\n",
              "2027 양띠 해와 합이 되는 띠는 돼지, 토끼, 말이에요.\n6살 차이 충은 성향이 대비된다는 뜻이지 안 맞는다는 뜻은 아니에요.\n\n")],
    "HC08": [("타로에 이 질문을 하면 답이 흐려져요.", "타로에 '연락 올까요'라고 물으면 답이 흐려져요."),
             ("'연락 올까요' 대신 '이 관계에서 내가 놓친 건 뭘까'.", "대신 '이 관계에서 내가 놓친 건 뭘까'로 물어보세요.")],
    "HC09": [("같은 띠라도 일간이 다르면 성향이 달라요.", "사주에서는 같은 띠라도 일간이 다르면 성향을 다르게 읽어요.")],
    "HC10": [("부모님도 가물가물한 내 태어난 시, 찾아볼 곳이 있어요.", "부모님도 가물가물한 내 태어난 시, 출생신고서에 적혀 있어요."),
             ("생시는 출생증명서, 산모수첩, 부모님 기억에서 찾아보세요.",
              "생시는 법원 출생신고서 열람, 산모수첩, 부모님 기억에서 찾아보세요. 출생신고서는 등록기준지 관할 법원에 청구하고, 30년 보존이에요.")],
    "AC04": [("중증장애인 1명은 2명으로, ", "중증장애인 1명은 2명으로(월 60시간 미만은 제외), ")],
    "MC02": [("안전인증 없는 중고 프레스, 팔아도 써도 법 위반입니다.", "안전인증 대상인데 인증이 없는 중고 프레스, 팔아도 써도 법 위반입니다.")],
}
YT = {"MC02": "인증 대상 중고 프레스, 인증 없으면 팔아도 써도 위반",
      "AC04": "중증장애인 1명은 2명, 단 월 60시간 미만은 예외"}
MUST = {("HC07", "th"), ("HC07", "yt"), ("HC06", "yt"), ("HC10", "yt"), ("HC08", "yt"), ("HC09", "yt"), ("HC01", "yt")}


def retime(p, hhmm):
    d = p["publicationDate"]["dateTime"][:10]
    p["publicationDate"]["dateTime"] = f"{d}T{hhmm}:00"
    for x in p.get("descendants", []):
        if "publicationDate" in x:
            x["publicationDate"]["dateTime"] = f"{d}T{hhmm}:00"


HITS = set()
out = []
for k, kind, cid, blog, p in u2:
    p = copy.deepcopy(p)
    changed = cid in CH
    moved = False
    if kind == "yt":
        retime(p, "16:10" if blog == "7638337" else "16:07")
        moved = True
    if kind == "th" and blog == "7638337":
        retime(p, "08:47")
        moved = True
    if not (changed or moved):
        continue
    if changed:
        for a, b in REP.get(cid, []):
            hit = False
            if a in p["text"]:
                p["text"] = p["text"].replace(a, b); hit = True
            for x in p.get("descendants", []):
                if a in x.get("text", ""):
                    x["text"] = x["text"].replace(a, b); hit = True
            if hit:
                HITS.add((cid, a))
        if kind == "yt":
            p["media"] = [f"{RAW}/short/{cid}_v3_short.mp4"]
            if cid in YT:
                p["youtubeData"]["title"] = YT[cid]
                assert len(YT[cid]) <= 40
        else:
            n = len(spec[cid]["slides"])
            p["media"] = [f"{RAW}/out/{cid}_v3_{i}.png" for i in range(1, n + 1)]
    pid, uuid = ids[(kind, cid)]
    out.append({"k": k, "kind": kind, "cid": cid, "blog": blog, "id": pid, "uuid": uuid, "changed": changed, "info": p})

# 금지 기호, 표현 검사
BAD = "·・‧∙•…—–※!→←✔✅★☆"
WORDS = ["결론부터", "핵심은", "지금 바로", "혁신", "솔루션", "시너지", "최적", "인사이트", "보장", "확정", "최초", "실화", "놓치지 마세요", "총정리"]
emo = re.compile("[\U0001F300-\U0001FAFF☀-➿]")
bad = 0
for o in out:
    texts = [o["info"]["text"], o["info"].get("firstCommentText", ""), o["info"].get("youtubeData", {}).get("title", "")]
    texts += [x.get("text", "") for x in o["info"].get("descendants", [])]
    for t in texts:
        for ch in BAD:
            if ch in t:
                bad += 1; print("기호", o["cid"], o["kind"], repr(ch))
        for w in WORDS:
            if w in t:
                bad += 1; print("표현", o["cid"], o["kind"], w)
        if emo.search(t):
            bad += 1; print("이모지", o["cid"], o["kind"])
miss = [(c, a[:25]) for c, L in REP.items() for a, _ in L if (c, a) not in HITS]
if miss:
    raise SystemExit(f"바꿀 문장 못 찾음 {miss}")
(D / "updates_v3.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(out), "건", sum(o["changed"] for o in out), "내용 변경", "금지 검사", bad)
