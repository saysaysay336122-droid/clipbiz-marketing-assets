"""예약에 넣을 글 꾸러미를 찍는다. Metricool createScheduledPost의 date와 info에 그대로 넣는다. blogId 7638337
사용: python3 post.py 270112            표 편(11:20, 스레드 11:50)
      python3 post.py t270111 [커밋]     목소리 편 넷(07:40 인스타, 페이스북, 스레드와 19:20 유튜브). 합성 음성이라 인스타와 유튜브의 AI 표시를 켠다. 자료에 "real": true가 있으면(대표가 직접 읽은 편) 표시와 합성 음성 문장을 뺀다. 커밋 번호를 붙이면 그 번호 주소로 적는다"""
import json, sys, pathlib
def packs(e, ref="main"):
    RAW = f"https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/{ref}/lunch/pub/"; i = e["id"]; voice = i[0] in "tn"; ai = voice and not e.get("real"); cut = lambda t: t if ai else t.replace(" 읽는 목소리는 합성 음성입니다.", ""); n = i.lstrip("tn"); d = f"20{n[:2]}-{n[2:4]}-{n[4:]}"; A, B = ("07:40", "07:40") if voice else ("11:20", "11:50")
    b = lambda t, w, tx, **k: (f"{d}T{t}:00+09:00", dict(autoPublish=True, draft=False, text=cut(tx), providers=[dict(network=w)], publicationDate=dict(dateTime=f"{d}T{t}:00", timezone="Asia/Seoul"), **k))
    v = dict(media=[RAW + i + ".mp4"], videoThumbnailUrl=RAW + i + ".jpg", mediaAltText=[e["alt"]])
    yt = [b("19:20", "youtube", e["yt"]["text"], firstCommentText=e["yt"]["q"], youtubeData=dict(title=e["yt"]["title"], type="short", privacy="public", category="EDUCATION", madeForKids=False, isAiGeneratedContent=ai, tags=e["yt"]["tags"]), **v)] if voice else []
    return [b(A, "instagram", e["ig"], instagramData=dict(type="REEL", showReelOnFeed=True, isAiGenerated=ai), **v), b(A, "facebook", e["fb"], facebookData=dict(type="REEL", title=e["fbtitle"]), firstCommentText=e.get("fbc") or e.get("fbq", ""), **v), b(B, "threads", e["threads"], threadsData=dict(isAiGenerated=False))] + yt
if __name__ == "__main__":
    ids = [x for x in sys.argv[1:] if x.lstrip("tn").isdigit() and len(x.lstrip("tn")) == 6]; ref = ([x for x in sys.argv[1:] if x not in ids] or ["main"])[0]
    for i in ids:
        for d, x in packs(json.loads((pathlib.Path(__file__).parent / "data" / f"{i}.json").read_text()), ref): print(d); print(json.dumps(x, ensure_ascii=False))
