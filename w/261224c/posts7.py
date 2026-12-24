# 2026-12-24 저녁 교체분 글. 글 틀은 w/261219b/posts3.py와 같다. 결과: posts7.json(새 24편), titles7.json(제목만 고칠 10편)
import json, sys
from pathlib import Path
H = Path(__file__).resolve().parent
sys.path[:0] = [str(H), str(H.parent / "261219b"), str(H.parents[1] / "tools"), str(H.parent / "261213")]
from tables7 import EP
import posts3
from posts3 import BAD, WORDS
posts3.RAW = "https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/main/w/261224c/pub/"
_l = posts3.lines
NOTE = "1월생과 입춘 전 2월생은 앞 해 띠로 봐요."


def lines(e):
    if e["kind"] == "half":
        return ["상반기: " + ", ".join(r[0] for r in e["rows"][:6]), "하반기: " + ", ".join(r[0] for r in e["rows"][6:])]
    return [] if e["id"] == "Q09_gold" else _l(e)


posts3.lines = lines
ALL = {p["id"]: p for p in json.load(open(H / "before.json"))}
YT = {p["publicationDate"]["dateTime"][:10]: p for p in ALL.values() if p["b"] == "hcs" and "youtube" in [q["network"] for q in p["providers"]] and not p["draft"]}


TG = {"Q05": ["부부궁합", "띠궁합"], "Q06": ["띠별운세", "상반기운세"], "Q09": ["출생연도", "늦복"], "Q11": ["음력생일", "말년복"], "Q12": ["띠별운세", "띠순위"], "Q14": ["띠별운세", "재물복"],
      "Q15": ["오행", "띠별성격"], "Q17": ["부부궁합", "끝자리운세"], "Q22": ["새학기", "공부운"], "Q24": ["인연운", "띠별운세"]}


def mk(e):
    d = posts3.post(e, "yt")
    for q in ("shortener", "hasNotReadNotes", "descendants"): d.pop(q, None)
    d["firstCommentText"] = d["firstCommentText"].replace("261219", "261224")
    if e["id"][:3] in ("Q06", "Q12", "Q14", "Q15", "Q24"): d["text"] = d["text"].replace("\n\n홍책사는 가상인물", f"\n\n{NOTE}\n\n홍책사는 가상인물")
    d["youtubeData"]["tags"] = d["youtubeData"]["tags"][:4] + TG.get(e["id"][:3], d["youtubeData"]["tags"][4:6])
    d["providers"] = [{"network": "facebook"}, {"network": "youtube"}]
    d["facebookData"] = {"type": "REEL", "title": e["title"]}
    d["publicationDate"] = {"dateTime": e["date"] + "T17:17:00", "timezone": "Asia/Seoul"}
    return d


T10 = {"2026-12-26": "2027년 재물운이 좋은 띠 순위, 내 띠는 몇 위일까요?",
       "2026-12-30": "태어난 달로 보는 말년복 순위, 우리 부모님은 몇 위?",
       "2027-01-03": "1월 4일부터 10일, 이번 주 운이 좋은 띠 순위 | 내 띠는 몇 위?",
       "2027-01-09": "2027년 귀인 만나는 띠 순위, 내 띠는 몇 위일까요?",
       "2027-01-12": "2027년 문서운이 좋은 띠 순위, 집 계약 앞둔 나는 몇 위?",
       "2027-01-17": "1월 18일부터 24일, 이번 주 운이 좋은 띠 순위 | 내 띠는 몇 위?",
       "2027-01-20": "2027년 자식 덕 보는 띠 순위, 우리 부모님은 몇 위?",
       "2027-01-26": "2027년 2월 운이 좋은 띠 순위, 내 띠는 몇 위일까요?",
       "2027-02-14": "밸런타인데이에 고백하기 좋은 띠 순위, 내 띠는 몇 위?",
       "2027-02-22": "2027년 3월 운이 좋은 띠 순위, 내 띠는 몇 위일까요?"}


def keep(p, title):
    d = {k: p[k] for k in ("autoPublish", "draft", "text", "firstCommentText", "media", "mediaAltText", "publicationDate", "youtubeData", "facebookData")}
    if p.get("videoThumbnailUrl"): d["videoThumbnailUrl"] = p["videoThumbnailUrl"]
    d["providers"] = [{"network": q["network"]} for q in p["providers"]]
    d = json.loads(json.dumps(d)); d["youtubeData"]["title"] = title; d["facebookData"]["title"] = title
    return d


if __name__ == "__main__":
    P = {e["id"]: dict(id=str(YT[e["date"]]["id"]), uuid=YT[e["date"]]["uuid"], old=YT[e["date"]]["youtubeData"]["title"], info=mk(e)) for e in EP}
    Q = {k: dict(id=str(YT[k]["id"]), uuid=YT[k]["uuid"], old=YT[k]["youtubeData"]["title"], info=keep(YT[k], t)) for k, t in T10.items()}
    n = 0
    for k, v in {**P, **Q}.items():
        s = json.dumps(v["info"], ensure_ascii=False)
        for m in BAD.findall(v["info"]["text"] + v["info"]["firstCommentText"] + v["info"]["youtubeData"]["title"]): print("기호", k, repr(m)); n += 1
        for w in WORDS:
            if w in s.replace("ENTERTAINMENT", ""): print("표현", k, w); n += 1
        if len(v["info"]["youtubeData"]["title"]) > 60: print("제목 김", k)
    json.dump(P, open(H / "posts7.json", "w"), ensure_ascii=False, indent=1); json.dump(Q, open(H / "titles7.json", "w"), ensure_ascii=False, indent=1)
    ids = {v["id"] for v in {**P, **Q}.values()}
    B = [{k: x for k, x in p.items() if not k.startswith("creator")} for p in ALL.values() if str(p["id"]) in ids]
    json.dump(B, open(H / "backup34.json", "w"), ensure_ascii=False, indent=1)
    print(len(P), len(Q), len(B), "걸림", n)
