"""예약에 넣을 글 꾸러미 세 개(인스타, 페이스북, 스레드)를 찍는다. 사용: python3 post.py 270112 (Metricool createScheduledPost의 date와 info에 그대로 넣는다. blogId 7638337)"""
import json, sys, pathlib
RAW = "https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/main/lunch/pub/"
def packs(e):
    i = e["id"]; d = f"20{i[:2]}-{i[2:4]}-{i[4:]}"; b = lambda t, n, tx, **k: (f"{d}T{t}:00+09:00", dict(autoPublish=True, draft=False, text=tx, providers=[dict(network=n)], publicationDate=dict(dateTime=f"{d}T{t}:00", timezone="Asia/Seoul"), **k))
    v = dict(media=[RAW + i + ".mp4"], videoThumbnailUrl=RAW + i + ".jpg", mediaAltText=[e["alt"]])
    return [b("11:20", "instagram", e["ig"], instagramData=dict(type="REEL", showReelOnFeed=True, isAiGenerated=False), **v), b("11:20", "facebook", e["fb"], facebookData=dict(type="REEL", title=e["fbtitle"]), firstCommentText=e.get("fbq", ""), **v), b("11:50", "threads", e["threads"], threadsData=dict(isAiGenerated=False))]
if __name__ == "__main__":
    for i in sys.argv[1:]:
        for d, x in packs(json.loads((pathlib.Path(__file__).parent / "data" / f"{i}.json").read_text())): print(d); print(json.dumps(x, ensure_ascii=False))
