# 예약 글(2026-12-24). 글 틀은 w/261219b/posts3.py와 같다.
import json, sys
sys.path[:0] = ["../261219b", "../261213"]
from tables6 import EP, BY
import tables3
X1 = tables3.BY["X1_jan_rank"]
import posts3
from posts3 import BAD, WORDS
posts3.RAW = "https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/main/w/261224/pub/"


def mk(e, kind, date=None, time=None, nets=None):
    d = posts3.post(e, kind)
    for q in ("shortener", "hasNotReadNotes", "descendants"):
        d.pop(q)
    if kind == "ig":
        d["text"] = d["text"].replace("홍책사는 가상인물, 재미와", "영상 속 인물과 홍책사는 가상인물, 재미와")
    d["firstCommentText"] = d["firstCommentText"].replace("261219", "261224")
    if kind == "yt":
        d["youtubeData"]["tags"] = d["youtubeData"]["tags"][:6]
        if "facebook" not in [p["network"] for p in d["providers"]]:
            d["providers"].append({"network": "facebook"}); d["facebookData"] = {"type": "REEL", "title": e["title"]}
    if nets:
        d["providers"] = [{"network": n} for n in nets]
        for n, k in (("youtube", "youtubeData"), ("facebook", "facebookData"), ("instagram", "instagramData")):
            if n not in nets: d.pop(k, None)
    if date or time:
        a, b = d["publicationDate"]["dateTime"].split("T"); d["publicationDate"]["dateTime"] = f"{date or a}T{time or b}"
    return d


if __name__ == "__main__":
    P = {e["id"] + "|yt": mk(e, "yt") for e in EP}
    P["A_2027_rank|ig"] = mk(BY["A_2027_rank"], "ig", date="2026-12-26")
    P["D_month_late|ig"] = mk(BY["D_month_late"], "ig", date="2027-01-02")
    P["X1_jan_rank|ig"] = mk(X1, "ig", date="2026-12-24")
    f = mk(X1, "yt", date="2026-12-24", time="20:00:00", nets=["facebook"])
    f["media"] = [f["media"][0].replace("261224", "261219b")]; f["videoThumbnailUrl"] = f["videoThumbnailUrl"].replace("261224", "261219b")
    P["X1_jan_rank|fb"] = f
    n = 0
    for k, d in P.items():
        s = d["text"] + d["firstCommentText"] + json.dumps(BY.get(k.split("|")[0], {}), ensure_ascii=False)
        for m in BAD.findall(s): print("기호", k, repr(m)); n += 1
        for w in WORDS:
            if w in s: print("표현", k, w); n += 1
    json.dump(P, open("posts6.json", "w"), ensure_ascii=False, indent=1); print(len(P), "걸림", n)
    for k in ("A_2027_rank|yt", "X1_jan_rank|ig", "X1_jan_rank|fb", "G_samjae|yt"):
        print("=====", k); print(json.dumps(P[k], ensure_ascii=False, indent=0))
