"""1판 예약 글(calls.json)을 2판 이미지, 영상, 첫 줄, 유튜브 제목으로 바꾼 갱신 내용을 만든다."""
import copy, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from meta import M, RAW
from v2_captions import NH, YT

spec = json.loads(Path(__file__).with_name("cards_v2_spec.json").read_text(encoding="utf-8"))
calls = json.loads(Path(__file__).with_name("calls.json").read_text(encoding="utf-8"))
HC08_OLD = "hongchaksa.kr 에서 생일만 넣으면 무료로 먼저 볼 수 있어요."
HC08_NEW = "hongchaksa.kr 에서 타로 세 장으로 지금 고민을 읽어 볼 수 있어요."
HC08_REPLY_OLD = "생일만 넣으면 무료 풀이를 먼저 볼 수 있어요."
HC08_REPLY_NEW = "홍책사 타로 세 장으로 지금 고민을 읽어 보세요."


def build(k):
    kind, cid, blog, _, p = calls[k]
    p = copy.deepcopy(p)
    old = M[cid]["hook"]
    assert old in p["text"], (k, cid)
    p["text"] = p["text"].replace(old, NH[cid], 1)
    if cid == "MC01":
        p["text"] = p["text"].replace("클립마켓 이용료는 2026년 12월 31일 체결분까지 없습니다.",
                                      "2027년에도 판매기업마다 첫 거래 1건은 면제되고, 구매기업 이용료는 없습니다.")
    if cid == "HC04":
        p["text"] = p["text"].replace("밤 11시 언저리에 태어났다면 꼭 보세요.", "태어난 곳과 해에 따라 몇 분씩 달라져요.")
    if cid == "HC06":
        p["text"] = p["text"].replace("2026년 동지는 12월 22일, 음력 11월 14일이에요.",
                                      "2026년 동지는 12월 22일, 음력 11월 14일이라 중동지예요. 팥죽 먹는 해예요.")
    if cid == "HC08":
        p["text"] = p["text"].replace(HC08_OLD, HC08_NEW)
        for d in p.get("descendants", []):
            d["text"] = d["text"].replace(HC08_REPLY_OLD, HC08_REPLY_NEW)
    if kind == "yt":
        p["media"] = [f"{RAW}/short/{cid}_v2_short.mp4"]
        p["youtubeData"]["title"] = YT[cid]
        assert len(YT[cid]) <= 40
    else:
        n = len(spec[cid]["slides"])
        p["media"] = [f"{RAW}/out/{cid}_v2_{i}.png" for i in range(1, n + 1)]
        p["mediaAltText"] = []
    return kind, cid, blog, p


if __name__ == "__main__":
    out = []
    for k in range(len(calls)):
        kind, cid, blog, p = build(k)
        out.append([k, kind, cid, blog, p])
    Path(__file__).with_name("updates_v2.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    # 금지 기호와 표현 검사
    import re
    bad_chars = "·・‧∙•…—–※!~→←✔★☆"
    bad_words = ["결론부터", "핵심은", "단순히", "특히 주목할", "종합적으로", "매우 중요", "효과적으로", "혁신", "획기적", "최적", "강력한",
                 "솔루션", "시너지", "인사이트", "완벽 가이드", "총정리", "놓치지 마세요", "지금 바로", "보장", "확정", "최초", "실화",
                 "안전결제", "대금 보관", "검수 완료"]
    texts = []
    for k, kind, cid, blog, p in out:
        texts.append((cid, p["text"]))
        texts.append((cid, p.get("firstCommentText", "")))
        texts += [(cid, d["text"]) for d in p.get("descendants", [])]
        if kind == "yt":
            texts.append((cid, p["youtubeData"]["title"]))
    def walk(o):
        if isinstance(o, str):
            yield o
        elif isinstance(o, dict):
            for v in o.values():
                yield from walk(v)
        elif isinstance(o, list):
            for v in o:
                yield from walk(v)
    for cid, c in spec.items():
        texts += [(cid, t) for t in walk(c) if not t.startswith("/home")]
    hits = [(cid, ch) for cid, t in texts for ch in bad_chars if ch in t]
    hits += [(cid, w) for cid, t in texts for w in bad_words if w in t]
    emoji = [(cid, t[:20]) for cid, t in texts if re.search("[\U0001F300-\U0001FAFF☀-➿]", t)]
    print("기호", len([h for h in hits if len(h[1]) == 1]), "표현", len([h for h in hits if len(h[1]) > 1]), "이모지", len(emoji), hits[:10])
    print(len(out))
