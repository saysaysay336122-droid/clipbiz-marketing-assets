# 생년표 v2 예약 글(2026-12-19). python3 posts2.py -> posts2.json
# 글 규칙: 주간 편성 작업 4-1절(캡션 틀, 쓰지 않는 문장, 제목 40자, 첫 댓글 질문 하나, ref 주 2회, 앱 안내 주 2편).
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[0] / "261213"))
from tables2 import EP  # noqa: E402
from tbl import years  # noqa: E402

RAW = "https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/main/w/261219/pub/"
NOTE = "홍책사는 가상인물, 재미와 자기 성찰을 위한 풀이예요."
YT_TAGS = ["2027운세", "띠별운세", "2027신년운세", "정미년", "출생년도", "가족운세", "띠운세", "생년표", "사주", "홍책사"]
APP = {
    "V02_husband": "남편 생일을 한 번 넣어 두면 2027 흐름을 언제든 다시 볼 수 있어요. 안드로이드 폰이면 플레이 스토어에서 홍책사.",
    "V05_siblings": "형제 생일을 생일 수첩에 모아 두면 궁합까지 한 번에 봐요. 구글 플레이에 홍책사 앱이 있어요.",
    "V10_wife": "아내 생일 하나만 넣어 두면 오늘의 운세를 아침마다 열어 볼 수 있어요. 플레이 스토어에서 홍책사를 찾아보세요.",
    "V13_youngest": "막내 생일까지 넣으면 가족 생일 수첩이 다 채워져요. 홍책사 안드로이드 앱에서요.",
    "V15_grandma": "할머니 생일도 생일 수첩에 넣어 둘 수 있어요. 플레이 스토어에 '홍책사'를 치면 나와요.",
    "V20_daughterinlaw": "아들, 며느리 생일을 같이 넣어 두면 두 사람 궁합도 바로 떠요. 안드로이드는 홍책사 앱으로요.",
    "V24_first_job": "자녀 생일로 평생 대운 그래프를 볼 수 있어요. 구글 플레이에서 홍책사를 검색해 보세요.",
    "V26_mom_meetups": "엄마 생일을 넣어 두면 설날에 바로 꺼내 보여 드릴 수 있어요. 플레이 스토어에서 홍책사.",
    "V29_dad_newstart": "아빠 생일로 2027 달마다 한 줄을 볼 수 있어요. 홍책사 앱은 안드로이드 플레이 스토어에 있어요.",
}


def rows_text(ep):
    if ep["kind"] in ("years", "rank"):
        out = []
        for i, r in enumerate(ep["rows"]):
            ys = ", ".join(f"{y % 100:02d}" for y in years(r[0], r[1], r[2]))
            pre = f"{i + 1}위 " if ep["kind"] == "rank" else ""
            out.append(f"{pre}{r[0]}띠 {ys}년생")
        return "\n".join(out)
    return "\n".join(f"{a}: {b}" for a, b in ep["rows"])


def caption(ep):
    h1, h2 = ep["hook"]
    return "\n".join([
        f"{h1}, {h2}.", "", rows_text(ep), "", ep["cap"], f"홍책사 한 수: {ep['hansu']}.", ep["send"], "",
        "내 생일로 보는 2027 흐름 hongchaksa.kr/2027", "", NOTE, "", f"{ep['ht']} #2027운세 #홍책사"])


def first_comment(ep, ig):
    num = ep["id"][1:3]
    if ep["fc"] == "app":
        return APP[ep["id"]]
    if ep["fc"] == "ref":
        ref = f"v{num}{'i' if ig else ''}261219"
        return f"{ep['q']}\n내 생일로 보기 hongchaksa.kr/2027?ref={ref}"
    return ep["q"]


def post(ep, ig):
    eid = ep["id"]
    h1, h2 = ep["hook"]
    date = ep["date"]
    t = "20:00:00" if ig else "17:17:00"
    base = {
        "autoPublish": True, "draft": False, "text": caption(ep),
        "firstCommentText": first_comment(ep, ig),
        "media": [RAW + (f"{eid}_ig.mp4" if ig else f"{eid}.mp4")],
        "videoThumbnailUrl": RAW + (f"{eid}_ig_cover.jpg" if ig else f"{eid}_cover.jpg"),
        "mediaAltText": [f"{h1}, {h2}. 띠별 생년을 표로 보여 주는 영상."],
        "publicationDate": {"dateTime": f"{date}T{t}", "timezone": "Asia/Seoul"},
        "shortener": False,
    }
    if ig:
        base["providers"] = [{"network": "instagram"}]
        base["instagramData"] = {"type": "REEL", "showReelOnFeed": True, "isAiGenerated": True}
    else:
        base["providers"] = [{"network": "youtube"}, {"network": "facebook"}]
        base["facebookData"] = {"type": "REEL", "title": ep["title"]}
        base["youtubeData"] = {"title": ep["title"], "type": "short", "privacy": "public", "madeForKids": False,
                               "isAiGeneratedContent": True, "category": "ENTERTAINMENT", "tags": YT_TAGS}
    return {"id": eid + ("_ig" if ig else ""), "blog": "7637847", "info": base}


if __name__ == "__main__":
    out = [post(e, False) for e in EP] + [post(e, True) for e in EP]
    json.dump(out, open(HERE / "posts2.json", "w"), ensure_ascii=False, indent=1)
    print(len(out))
