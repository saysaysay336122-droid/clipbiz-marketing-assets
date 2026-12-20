# 열두 띠 관찰 편 예약 글(2026-12-21)
import json
import sys
sys.path[:0] = ["../261219b", "../261213"]
from tables4 import EP
sys.modules.pop("tables3", None)
import posts3
from posts3 import BAD, WORDS
RAW = "https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/main/w/261221/pub/"
posts3.RAW = RAW
posts3.APP = {"N0119_parcel": "엄마 생신을 앱에 저장해 두면 올해 흐름을 같이 볼 수 있어요. 안드로이드 플레이 스토어에서 홍책사.", "N0131_sebae": "할머니 할아버지 생신을 저장해 두고 싶다면 플레이 스토어에서 홍책사를 찾아보세요. 안드로이드 앱이에요."}
# 날짜: (유튜브와 페이스북 글, 인스타 글). 하나뿐인 날은 그 글을 유튜브와 페이스북으로 고치고 인스타 글은 새로 만든다.
IDS = {"12-29": (465962123,), "12-31": (465962783,), "01-04": (465963053,), "01-05": (465963063,), "01-06": (465963069,), "01-07": (465963081,), "01-08": (465963343,), "01-09": (475552544, 475555719), "01-11": (475552912, 475555726),
       "01-12": (475552923, 475555737), "01-13": (475552936, 475555752), "01-14": (475552946, 475555766), "01-16": (475553476, 475556213), "01-17": (475553487, 475556235), "01-18": (475553505, 475556248), "01-19": (475553519, 475556259),
       "01-20": (475553532, 475556274), "01-22": (475553553, 475556292), "01-23": (475554058, 475556315), "01-24": (475554068, 475556333), "01-25": (475554079, 475556780), "01-26": (475554093, 475556816), "01-27": (475554109, 475556830),
       "01-28": (475554119, 475556839), "01-30": (475554555, 475556868), "01-31": (475554572, 475556884), "02-01": (475554590, 475556900), "02-02": (475577738, 475578112), "02-04": (475577753, 475578133), "02-07": (475577778, 475578177), "02-08": (475577793, 475578197), "02-03": (475554621, 475557340), "02-06": (475577767, 475578154), "02-09": (475555210, 475557419), "02-10": (475555225, 475557429)}


def make():
    out = {}
    for e in EP:
        for kind in ("yt", "ig"):
            d = posts3.post(e, kind)
            for q in ("shortener", "hasNotReadNotes", "descendants"):
                d.pop(q)
            d["text"] = d["text"].replace("홍책사는 가상인물, 재미와", "영상 속 인물과 홍책사는 가상인물, 재미와"); d["firstCommentText"] = d["firstCommentText"].replace("i261219", "i261221").replace("261219", "261221")
            if kind == "yt":
                d["youtubeData"]["tags"] = d["youtubeData"]["tags"][:6]
            out[e["id"] + "|" + kind] = d
    return out


if __name__ == "__main__":
    sys.path.insert(0, "/home/claude/v5")
    from load import L
    by = {x["id"]: x for x in L}; P = make(); res = {}; n = 0
    for e in EP:
        ids = IDS[e["date"][5:]]
        for j, kind in enumerate(("yt", "ig")):
            d = P[e["id"] + "|" + kind]; r = dict(info=d)
            if j < len(ids):
                x = by[ids[j]]; r.update(id=x["id"], uuid=x["uuid"], old=x["publicationDate"]["dateTime"], oldtitle=(x.get("youtubeData") or {}).get("title") or x["text"][:30], nets=[p["network"] for p in x["providers"]])
                assert x["publicationDate"]["dateTime"][:10] == e["date"], (e["id"], x["publicationDate"])
            res[e["id"] + "|" + kind] = r
            s = d["text"] + d["firstCommentText"] + json.dumps(e, ensure_ascii=False)
            for m in BAD.findall(s): print("기호", e["id"], repr(m)); n += 1
            for w in WORDS:
                if w in s: print("표현", e["id"], w); n += 1
    json.dump(res, open("posts_hcs.json", "w"), ensure_ascii=False, indent=1); print(len(res), "걸림", n)
    for k, r in res.items():
        print(k, r.get("id"), r.get("old"), r.get("nets"), r.get("oldtitle"))
    print(res["N0119_parcel|ig"]["info"]["text"]); print(res["N0109_helper|yt"]["info"]["text"]); print(res["N0109_helper|yt"]["info"]["firstCommentText"])
