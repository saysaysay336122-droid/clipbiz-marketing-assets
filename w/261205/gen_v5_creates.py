"""5판: 새 예약 20편 52건(인스타와 페이스북 20, 스레드 20, 유튜브 12)의 createScheduledPost 입력을 만든다.
시각 규칙은 4판과 같다. 클립비즈 IG/FB 10:07, 스레드 08:47, 유튜브 16:10. 홍책사 IG/FB 21:40, 스레드 12:30, 일요일 유튜브 16:07.
"""
import json, re, sys
from pathlib import Path

D = Path(__file__).parent
sys.path.insert(0, str(D))
from meta import RAW

spec = json.loads((D / "cards_v5_spec.json").read_text(encoding="utf-8"))
M = json.loads((D / "cards_v5_meta.json").read_text(encoding="utf-8"))

LEGAL = "계산 결과는 예상 참고액이고, 최종 인정은 한국장애인고용공단이 합니다."
CONTACT = "문의 070-8098-9342, clipbiz@clipbiz.kr, 카카오톡 채널 클립비즈"
HC_VIRT = "홍책사는 가상인물이에요. 재미와 자기 성찰을 위한 풀이예요."
B2B = {"A": ("안심클립", "ansimclip.kr", "예상 감면액은 ansimclip.kr 에서 계산해 볼 수 있습니다. 프로필 링크로도 들어갈 수 있습니다."),
       "I": ("하이클립", "hiclip.kr", "hiclip.kr 에서 자세히 볼 수 있습니다. 프로필 링크로도 들어갈 수 있습니다."),
       "M": ("클립마켓", "clipmarket.kr", "clipmarket.kr 에서 자세히 볼 수 있습니다. 프로필 링크로도 들어갈 수 있습니다.")}
HCB, CBB = 7637847, 7638337
TIME = {("H", "igfb"): "21:40", ("H", "th"): "12:30", ("H", "yt"): "16:07",
        ("B", "igfb"): "10:07", ("B", "th"): "08:47", ("B", "yt"): "16:10"}


def hc_free(path):
    if path == "/gunghap":
        return "두 사람 생일만 넣으면 궁합 결과를 무료로 먼저 볼 수 있어요."
    return "생일만 넣으면 2027 정미년 요약을 무료로 먼저 볼 수 있어요."


def camp(cid):
    return "w2701" if M[cid]["date"].startswith("2027") else "w2612"


def texts(cid, kind):
    m = M[cid]
    b1, b2 = m["body"]
    tags = m["tags"].split()
    if cid.startswith("H"):
        path = m["path"]
        if kind == "igfb":
            return (f"{m['nh']}\n\n{b1}\n{b2}\n\n저장해 두고 필요할 때 꺼내 보세요. {m['send']}\n\n"
                    f"hongchaksa.kr{path} 에서 {hc_free(path)} 프로필 링크로도 들어갈 수 있어요.\n\n{HC_VIRT}\n\n{m['tags']}")
        if kind == "th":
            return f"{m['nh']}\n{b1}\n\n{m['fc']}"
        return f"{m['nh']}\n\n{b1}\n{b2}\n\nhttps://hongchaksa.kr{path}?ref=yt{cid.lower()}\n\n{HC_VIRT}\n\n#홍책사 #사주 #2027운세"
    name, site, line = B2B[cid[0]]
    legal = f"\n{LEGAL}" if cid.startswith("A") else ""
    if kind == "igfb":
        return (f"{m['nh']}\n\n{b1}\n{b2}\n\n저장해 두고 필요할 때 꺼내 보세요. {m['send']}\n\n"
                f"{line}{legal}\n{CONTACT}\n\n{m['tags']}")
    if kind == "th":
        return f"{m['nh']}\n{b1}\n\n{m['fc']}"
    url = f"https://{site}/?utm_source=youtube&utm_medium=social&utm_campaign={camp(cid)}&utm_content={cid.lower()}"
    return f"{m['nh']}\n\n{b1}\n{b2}\n\n{url}{legal}\n{CONTACT}\n\n{' '.join(tags[:3])}"


def reply(cid):
    m = M[cid]
    if cid.startswith("H"):
        return f"{hc_free(m['path'])} https://hongchaksa.kr{m['path']}?ref=th{cid.lower()}\n재미와 자기 성찰을 위한 풀이예요."
    name, site, _ = B2B[cid[0]]
    t = f"{name}에서 자세히 보기: https://{site}/?utm_source=threads&utm_medium=social&utm_campaign={camp(cid)}&utm_content={cid.lower()}"
    return t + (f"\n{LEGAL}" if cid.startswith("A") else "")


out = []
for cid, m in M.items():
    hb = "H" if cid.startswith("H") else "B"
    blog = HCB if hb == "H" else CBB
    n = len(spec[cid]["slides"])
    imgs = [f"{RAW}/out/{cid}_v5_{i}.png" for i in range(1, n + 1)]
    kinds = ["igfb", "th"] + (["yt"] if m.get("yt") else [])
    for kind in kinds:
        when = {"dateTime": f"{m['date']}T{TIME[(hb, kind)]}:00", "timezone": "Asia/Seoul"}
        if kind == "igfb":
            p = {"providers": [{"network": "instagram"}, {"network": "facebook"}], "publicationDate": when,
                 "text": texts(cid, kind), "media": imgs, "firstCommentText": m["fc"], "autoPublish": True, "draft": False,
                 "instagramData": {"type": "POST", "isAiGenerated": False}, "facebookData": {"type": "POST"}, "mediaAltText": []}
        elif kind == "th":
            t = texts(cid, kind)
            assert len(t) <= 500, (cid, len(t))
            p = {"providers": [{"network": "threads"}], "publicationDate": when, "text": t, "media": imgs,
                 "autoPublish": True, "draft": False, "threadsData": {}, "mediaAltText": [],
                 "descendants": [{"text": reply(cid), "media": [], "providers": [{"network": "threads"}], "threadsData": {}}]}
        else:
            assert len(m["yt"]) <= 40, (cid, len(m["yt"]))
            p = {"providers": [{"network": "youtube"}], "publicationDate": when, "text": texts(cid, kind),
                 "media": [f"{RAW}/short/{cid}_v5_short.mp4"], "autoPublish": True, "draft": False,
                 "youtubeData": {"title": m["yt"], "type": "short", "privacy": "public", "madeForKids": False,
                                 "category": "EDUCATION", "tags": [t.lstrip("#") for t in m["tags"].split()],
                                 "isAiGeneratedContent": False}}
        out.append({"kind": kind, "cid": cid, "blog": blog, "info": p})
out.sort(key=lambda o: (o["info"]["publicationDate"]["dateTime"], o["cid"]))

BAD = "·・‧∙•…—–※!→←✔✅★☆"
WORDS = ["결론부터", "핵심은", "지금 바로", "혁신", "솔루션", "시너지", "최적", "인사이트", "보장", "확정", "최초", "실화",
         "놓치지 마세요", "총정리", "단순히", "반드시", "무조건", "확실히", "효과적", "강력한", "취업지원", "취업추천", "취업상담",
         "안전결제", "대금 보관", "검수 완료"]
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
    if o["cid"].startswith("H") and o["kind"] != "th" and "재미와 자기 성찰을 위한 풀이예요" not in i["text"]:
        bad += 1; print("홍책사 고지 없음", o["cid"], o["kind"])
    if o["cid"].startswith("A") and o["kind"] != "th" and LEGAL not in i["text"]:
        bad += 1; print("안심 고지 없음", o["cid"], o["kind"])
(D / "creates_v5.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(out), "건", "금지 검사", bad)
