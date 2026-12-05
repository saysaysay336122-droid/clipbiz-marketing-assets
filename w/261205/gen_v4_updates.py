"""4판: 예약된 20편 52건의 문안, 이미지, 영상, 유튜브 제목을 새 주제로 바꾼다. 시각은 3판 그대로.
기반 payload: 3판에서 바뀐 건은 updates_v3.json, 나머지는 updates_v2.json. id와 uuid는 ids_v3.txt.
"""
import copy, json, re, sys
from pathlib import Path

D = Path(__file__).parent
sys.path.insert(0, str(D))
from meta import RAW

spec = json.loads((D / "cards_v4_spec.json").read_text(encoding="utf-8"))
M = json.loads((D / "cards_v4_meta.json").read_text(encoding="utf-8"))

base = {}
for k, kind, cid, blog, p in json.loads((D / "updates_v2.json").read_text(encoding="utf-8")):
    base[(kind, cid)] = (k, blog, p)
for o in json.loads((D / "updates_v3.json").read_text(encoding="utf-8")):
    base[(o["kind"], o["cid"])] = (o["k"], o["blog"], o["info"])

ids = {}
for line in (D / "ids_v3.txt").read_text().split("\n"):
    if line.strip():
        f = line.split()
        ids[(f[1], f[2])] = (f[4], f[3])  # 현재 id, uuid

LEGAL = "계산 결과는 예상 참고액이고, 최종 인정은 한국장애인고용공단이 합니다."
CONTACT = "문의 070-8098-9342, clipbiz@clipbiz.kr, 카카오톡 채널 클립비즈"
HC_VIRT = "홍책사는 가상인물이에요. 재미와 자기 성찰을 위한 풀이예요."
B2B = {"AC": ("안심클립", "ansimclip.kr", "예상 감면액은 ansimclip.kr 에서 계산해 볼 수 있습니다. 프로필 링크로도 들어갈 수 있습니다."),
       "IC": ("하이클립", "hiclip.kr", "hiclip.kr 에서 자세히 볼 수 있습니다. 프로필 링크로도 들어갈 수 있습니다."),
       "MC": ("클립마켓", "clipmarket.kr", "clipmarket.kr 에서 자세히 볼 수 있습니다. 프로필 링크로도 들어갈 수 있습니다.")}


def hc_free(path):
    if path == "/gunghap":
        return "두 사람 생일만 넣으면 궁합 결과를 무료로 먼저 볼 수 있어요."
    return "생일만 넣으면 2027 정미년 요약을 무료로 먼저 볼 수 있어요."


def texts(cid, kind):
    m = M[cid]
    b1, b2 = m["body"]
    tags = m["tags"].split()
    if cid.startswith("HC"):
        path = m["path"]
        if kind == "igfb":
            return (f"{m['nh']}\n\n{b1}\n{b2}\n\n저장해 두고 필요할 때 꺼내 보세요. {m['send']}\n\n"
                    f"hongchaksa.kr{path} 에서 {hc_free(path)} 프로필 링크로도 들어갈 수 있어요.\n\n{HC_VIRT}\n\n{m['tags']}")
        if kind == "th":
            return f"{m['nh']}\n{b1}\n\n{m['fc']}"
        return (f"{m['nh']}\n\n{b1}\n{b2}\n\nhttps://hongchaksa.kr{path}?ref=yt{cid.lower()}\n\n{HC_VIRT}\n\n#홍책사 #사주 #2027운세")
    name, site, line = B2B[cid[:2]]
    legal = f"\n{LEGAL}" if cid.startswith("AC") else ""
    if kind == "igfb":
        return (f"{m['nh']}\n\n{b1}\n{b2}\n\n저장해 두고 필요할 때 꺼내 보세요. {m['send']}\n\n"
                f"{line}{legal}\n{CONTACT}\n\n{m['tags']}")
    if kind == "th":
        return f"{m['nh']}\n{b1}\n\n{m['fc']}"
    url = f"https://{site}/?utm_source=youtube&utm_medium=social&utm_campaign=w2612&utm_content={cid.lower()}"
    return f"{m['nh']}\n\n{b1}\n{b2}\n\n{url}{legal}\n{CONTACT}\n\n{' '.join(tags[:3])}"


def reply(cid):
    m = M[cid]
    if cid.startswith("HC"):
        return f"{hc_free(m['path'])} https://hongchaksa.kr{m['path']}?ref=th{cid.lower()}\n재미와 자기 성찰을 위한 풀이예요."
    name, site, _ = B2B[cid[:2]]
    t = f"{name}에서 자세히 보기: https://{site}/?utm_source=threads&utm_medium=social&utm_campaign=w2612&utm_content={cid.lower()}"
    return t + (f"\n{LEGAL}" if cid.startswith("AC") else "")


out = []
for (kind, cid), (k, blog, p) in sorted(base.items(), key=lambda x: (x[1][2]["publicationDate"]["dateTime"], x[0])):
    p = copy.deepcopy(p)
    m = M[cid]
    p["text"] = texts(cid, kind)
    n = len(spec[cid]["slides"])
    if kind == "yt":
        p["media"] = [f"{RAW}/short/{cid}_v4_short.mp4"]
        assert m.get("yt"), cid
        assert len(m["yt"]) <= 40, (cid, len(m["yt"]))
        p["youtubeData"]["title"] = m["yt"]
        p["youtubeData"]["tags"] = [t.lstrip("#") for t in m["tags"].split()]
    else:
        p["media"] = [f"{RAW}/out/{cid}_v4_{i}.png" for i in range(1, n + 1)]
        p["mediaAltText"] = []
    if kind == "igfb":
        p["firstCommentText"] = m["fc"]
    if kind == "th":
        assert len(p["text"]) <= 500, (cid, len(p["text"]))
        d = p["descendants"][0]
        d["text"] = reply(cid)
        d["media"] = []
        p["descendants"] = [d]
    pid, uuid = ids[(kind, cid)]
    out.append({"k": k, "kind": kind, "cid": cid, "blog": blog, "id": pid, "uuid": uuid, "info": p})

BAD = "·・‧∙•…—–※!→←✔✅★☆"
WORDS = ["결론부터", "핵심은", "지금 바로", "혁신", "솔루션", "시너지", "최적", "인사이트", "보장", "확정", "최초", "실화",
         "놓치지 마세요", "총정리", "단순히", "반드시", "무조건", "확실히", "취업지원", "취업추천", "취업상담", "안전결제", "대금 보관", "검수 완료"]
emo = re.compile("[\U0001F300-\U0001FAFF☀-➿]")
bad = 0
for o in out:
    i = o["info"]
    ts = [i["text"], i.get("firstCommentText", ""), i.get("youtubeData", {}).get("title", "")] + [x["text"] for x in i.get("descendants", [])]
    for t in ts:
        for ch in BAD:
            if ch in t:
                bad += 1; print("기호", o["cid"], o["kind"], repr(ch))
        for w in WORDS:
            if w in t:
                bad += 1; print("표현", o["cid"], o["kind"], w)
        if emo.search(t):
            bad += 1; print("이모지", o["cid"], o["kind"])
    if o["cid"].startswith("HC") and o["kind"] != "th" and "재미와 자기 성찰을 위한 풀이예요" not in i["text"]:
        bad += 1; print("홍책사 고지 없음", o["cid"], o["kind"])
    if o["cid"].startswith("AC") and o["kind"] != "th" and LEGAL not in i["text"]:
        bad += 1; print("안심 고지 없음", o["cid"], o["kind"])
(D / "updates_v4.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(out), "건", "금지 검사", bad)
