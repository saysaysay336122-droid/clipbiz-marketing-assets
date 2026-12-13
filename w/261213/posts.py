# 예약 글 만들기(2026-12-13). python3 posts.py -> posts.json (Metricool createScheduledPost 입력)
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scripts import SPECS  # noqa: E402
from tables import TABLES, TT  # noqa: E402
from tbl import years  # noqa: E402

RAW = "https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/main/w/261213/pub/"
HCS_TAGS = "#2027운세 #띠별운세 #신년운세 #정미년 #홍책사"
NOTE = "영상 속 홍책사는 가상인물이에요. 재미와 자기 성찰을 위한 풀이예요."
YT_TAGS = ["2027운세", "띠별운세", "신년운세", "정미년", "2027년운세", "띠운세", "가족운세", "출생년도", "사주", "홍책사"]

SCHED = [
    ("2026-12-19T17:17:00", "T01_parents_children", "fiy"), ("2026-12-20T20:00:00", "A11_dog_parents", "fi"),
    ("2026-12-21T20:00:00", "B07_tiger", "fiy"), ("2026-12-22T17:17:00", "T03_family_money", "fiy"),
    ("2026-12-23T20:00:00", "B08_rat", "fiy"), ("2026-12-24T17:17:00", "T15_couple_pairs", "fiy"),
    ("2026-12-25T20:00:00", "B09_dragon", "fiy"), ("2026-12-26T17:17:00", "T11_all12_oneline", "fiy"),
    ("2026-12-27T20:00:00", "A12_pig_parents", "fi"), ("2026-12-28T20:00:00", "B10_snake", "fiy"),
    ("2026-12-29T17:17:00", "T05_mom_talent", "fiy"), ("2026-12-30T20:00:00", "B11_rooster", "fiy"),
    ("2026-12-31T17:17:00", "T19_grand_children", "fiy"), ("2027-01-01T20:00:00", "B12_dog", "fiy"),
    ("2027-01-02T17:17:00", "T14_all12_tip", "fiy"), ("2027-01-03T20:00:00", "A13_horse_parents", "fi"),
    ("2027-01-04T20:00:00", "T06_dad_role", "fiy"), ("2027-01-05T17:17:00", "T10_goat_family", "fiy"),
    ("2027-01-06T20:00:00", "T08_late_luck", "fiy"), ("2027-01-07T17:17:00", "T02_kids_smile", "fiy"),
    ("2027-01-08T20:00:00", "T22_ox_change", "fiy"), ("2027-01-10T20:00:00", "A14_ox_parents", "fiy"),
    ("2027-01-21T17:17:00", "T18_baby_horse", "fiy"), ("2027-02-05T20:00:00", "T17_seol_wishes", "fiy"),
    ("2026-12-16T18:10:00", "K01_clipmarket_1231", "fiy"), ("2026-12-21T18:10:00", "K02_levy_report", "fiy"),
    ("2026-12-23T18:10:00", "K03_clipmarket_idle", "fiy"), ("2026-12-28T18:10:00", "K04_quota_33", "fiy"),
    ("2026-12-30T18:10:00", "K05_hiclip_free", "fiy"),
]

FIRST = {
    "T01_parents_children": "부모님 생년 찾으셨어요? 우리 집은 몇 띠 부모님이세요?",
    "T03_family_money": "우리 가족 중 쥐띠, 돼지띠 있으세요? 몇 년생인지 남겨 주세요.",
    "T15_couple_pairs": "우리 부부는 짝 띠예요, 아니에요? 두 띠를 남겨 주세요.",
    "T11_all12_oneline": "열두 줄 가운데 우리 집에 제일 와닿는 줄은 몇 번째예요?",
    "T05_mom_talent": "엄마가 요즘 배우고 싶다던 게 있었나요?",
    "T19_grand_children": "할머니 할아버지 생년, 바로 찾으셨어요?",
    "T14_all12_tip": "내 띠 한 수, 벌써 하고 있는 건가요 아직인가요?",
    "T06_dad_role": "아빠 생년 찾으셨어요? 원숭이띠예요, 닭띠예요?",
    "T10_goat_family": "우리 집 양띠는 누구예요? 몇 년생인지 남겨 주세요.",
    "T08_late_luck": "부모님 생년이 표에 있었나요?",
    "T02_kids_smile": "우리 집 자녀는 몇 년생이에요?",
    "T22_ox_change": "소띠 가족, 요즘 이직이나 이사 이야기 하시나요?",
    "T18_baby_horse": "출산 예정일이 1월인가요, 2월인가요?",
    "T17_seol_wishes": "우리 가족 단톡방에는 몇 띠 덕담부터 보낼까요?",
}


def rowtext(tb):
    if tb["kind"] == "years":
        out = []
        seen = set()
        for r in tb["rows"]:
            t = r[0]
            ys = [y for rr in tb["rows"] if rr[0] == t for y in years(t, rr[1], rr[2])]
            if t in seen:
                continue
            seen.add(t)
            out.append(f"{t}띠: " + ", ".join(f"{y % 100:02d}" for y in ys) + "년생")
        return "\n".join(out)
    return "\n".join(f"{a}: {b}" for a, b in tb["rows"])


def table_post(k, ref):
    tb = TABLES[k]
    h1, h2 = tb["hook"]
    text = (f"{h1}, {h2}.\n\n{rowtext(tb)}\n\n{tb['basis']}.\n홍책사 한 수: {tb['hansu']}.\n\n"
            f"찾으셨으면 가족 단톡방에 이 영상 그대로 보내 주세요.\n\n"
            f"내 생일로 보는 2027 흐름\nhongchaksa.kr/2027?ref={ref}\n프로필(채널 이름)을 누르면 바로 가는 링크가 있어요.\n\n{NOTE}\n\n{HCS_TAGS}")
    title = f"{h1} {h2} | 2027 띠별 생년"
    return text, title, FIRST.get(k, ""), f"{h1} {h2}. 띠별 생년을 표로 보여 주는 영상."


def jik_post(k, ref):
    sp = SPECS[k]
    yrs, tti = sp["hook"]
    ls = sp["lines"]
    one = lambda l: l["sub"].replace(chr(10), " ")
    hi = [i for i, l in enumerate(ls) if l.get("label") == "홍책사 한 수"][0]
    yl = [l for l in ls if "2027" in l["sub"]][0]
    text = (f"{yrs} {tti}, {one(ls[0])}\n\n{one(yl)}.\n홍책사 한 수: {one(ls[hi])}.\n\n{one(ls[-1])}.\n\n"
            f"내 생일로 보는 2027 흐름\nhongchaksa.kr/2027?ref={ref}\n프로필(채널 이름)을 누르면 바로 가는 링크가 있어요.\n\n{NOTE}\n\n{HCS_TAGS}")
    title = f"{yrs} {tti} 2027년 한 수 | 홍책사"
    first = f"{tti} 친구 한 명 떠올랐다면, 그분께 이 영상 보내 주세요."
    return text, title, first, f"홍책사가 {yrs} {tti}에게 2027년 한 수를 건네는 영상."


def letter_post(k, ref):
    sp = SPECS[k]
    yrs, who = sp["hook"]
    ls = sp["lines"]
    body = " ".join(l["tts"] for l in ls[1:5])
    text = (f"{yrs} {who}께 이 영상 그대로 보여 드리세요.\n\n{body}\n\n"
            f"부모님 생일로 보는 2027 흐름\nhongchaksa.kr/2027?ref={ref}\n프로필(채널 이름)을 누르면 바로 가는 링크가 있어요.\n\n{NOTE}\n\n{HCS_TAGS}")
    title = f"{yrs} {who}께 보내는 2027 한 수 | 홍책사"
    first = "부모님께 보내 드렸다면, 어떤 답장이 왔는지 남겨 주세요."
    return text, title, first, f"{yrs} {who}께 2027년 한 수를 편지처럼 전하는 영상."


CLIP = {
    "K01_clipmarket_1231": dict(
        text="공장 구석에 멈춰 선 설비, 해를 넘기기 전에 정리해 보세요.\n\n클립마켓은 2026년 12월 31일 체결분까지 이용료가 없어요. 2027년 1월 1일부터는 매각 1%(거래당 100만 원 한도)이고, 구매기업은 이용료가 없어요.\n\n설비 사진 몇 장 찍어 두고 매물로 올려 보세요.\nhttps://clipmarket.kr/?utm_source=metricool&utm_medium=social&utm_campaign=w2612&utm_content=K01\n문의 070-8098-9342, 카카오톡 채널 클립비즈\n\n#클립마켓 #중고설비 #유휴설비 #기업자산매각 #공장정리",
        title="12월 31일 전에 멈춰 선 설비 정리하는 법 | 클립마켓", first="공장에 1년 넘게 안 돌린 설비, 몇 대쯤 있으세요?",
        alt="멈춰 선 선반 기계와 창고 지게차 장면 위로 클립마켓 이용료 안내가 나오는 영상."),
    "K02_levy_report": dict(
        text="상시 근로자 100명이 넘는 회사라면 1월이 바빠져요.\n\n장애인 의무 인원을 채우지 못하면 고용부담금을 1월 말까지 신고, 납부해야 합니다. 연계고용으로 도급을 줬다면 부담금 감면을 함께 신청할 수 있고, 감면 한도는 부담금의 90%와 도급액의 50% 가운데 작은 금액입니다.\n\n우리 회사 예상 감면액, 안심클립에서 1분이면 계산돼요.\nhttps://ansimclip.kr/?utm_source=metricool&utm_medium=social&utm_campaign=w2612&utm_content=K02\n문의 070-8098-9342, 카카오톡 채널 클립비즈\n\n계산 결과는 예상 참고액이고, 최종 인정은 한국장애인고용공단이 합니다.\n\n#안심클립 #장애인고용부담금 #연계고용 #인사담당자 #부담금신고",
        title="직원 100명 넘는 회사, 1월 말 부담금 신고 전에 볼 것 | 안심클립", first="올해 부담금 신고, 담당자분 혼자 준비하고 계신가요?",
        alt="사무실에서 서류를 보는 직원들 장면 위로 부담금 신고와 연계고용 감면 한도를 설명하는 영상."),
    "K03_clipmarket_idle": dict(
        text="창고에 쌓아 둔 유휴자재, 올해도 그냥 넘기실 건가요?\n\n클립마켓은 2026년 12월 31일 체결분까지 이용료가 없어요. 블라인드 입찰로 여러 회사 제안을 한 번에 비교할 수 있고, 대금은 사는 회사가 파는 회사에 직접 보내요.\n\n남은 기간, 매물부터 올려 보세요.\nhttps://clipmarket.kr/?utm_source=metricool&utm_medium=social&utm_campaign=w2612&utm_content=K03\n문의 070-8098-9342, 카카오톡 채널 클립비즈\n\n#클립마켓 #유휴자재 #불용재고 #기업자산매각 #재고정리",
        title="창고 유휴자재, 12월 31일 전에 파는 법 | 클립마켓", first="창고에서 제일 오래 잠자고 있는 자재는 뭐예요?",
        alt="창고와 공장 장면 위로 클립마켓 블라인드 입찰과 이용료 안내가 나오는 영상."),
    "K04_quota_33": dict(
        text="2027년 1월 1일부터 민간 기업 장애인 의무고용률이 3.3%로 올라요.\n\n직원 400명 회사는 의무 인원이 12명에서 13명으로 늘고, 300명 회사는 9명 그대로예요. 소수점 아래는 버리기 때문에 규모에 따라 늘어나는 인원이 다릅니다.\n\n우리 회사 의무 인원과 예상 부담금, 안심클립에서 1분이면 계산돼요.\nhttps://ansimclip.kr/?utm_source=metricool&utm_medium=social&utm_campaign=w2612&utm_content=K04\n문의 070-8098-9342, 카카오톡 채널 클립비즈\n\n계산 결과는 예상 참고액이고, 최종 인정은 한국장애인고용공단이 합니다.\n\n#안심클립 #장애인의무고용률 #고용부담금 #인사담당자 #2027년변경",
        title="2027년 장애인 의무고용률 3.3%, 우리 회사는 몇 명? | 안심클립", first="우리 회사 직원 수로 계산하면 몇 명이 나오나요?",
        alt="사무실 회의 장면 위로 2027년 의무고용률 3.3%와 직원 수별 의무 인원을 보여 주는 영상."),
    "K05_hiclip_free": dict(
        text="새해 채용 계획에 장애인 채용도 들어 있나요?\n\n하이클립은 장애친화 채용정보를 올리는 곳이에요. 직무, 근무조건, 지원 환경을 한 번에 적을 수 있고, 진단명이나 장애유형은 묻지 않아요. 기업 공고 이용료는 2027년 1월 31일까지 받지 않습니다.\n\n기업 회원으로 시작해 보세요.\nhttps://hiclip.kr/?utm_source=metricool&utm_medium=social&utm_campaign=w2612&utm_content=K05\n문의 070-8098-9342, 카카오톡 채널 클립비즈\n\n#하이클립 #장애인채용 #채용공고 #인사담당자 #장애친화",
        title="새해 장애인 채용 공고, 1월 31일까지 이용료 0원 | 하이클립", first="새해 채용 계획, 몇 월쯤 공고를 여시나요?",
        alt="사무실 장면 위로 하이클립 기업 공고 이용료 면제 안내가 나오는 영상."),
}


def build():
    out = []
    for date, k, nets in SCHED:
        ref = k.split("_")[0].lower() + "261213"
        clip = k.startswith("K")
        if clip:
            c = CLIP[k]
            text, title, first, alt = c["text"], c["title"], c["first"], c["alt"]
        elif k.startswith("T"):
            text, title, first, alt = table_post(k, ref)
        elif k.startswith("A"):
            text, title, first, alt = letter_post(k, ref)
        else:
            text, title, first, alt = jik_post(k, ref)
        prov = [{"network": n} for n, c in (("facebook", "f"), ("instagram", "i"), ("youtube", "y")) if c in nets]
        info = {
            "autoPublish": True, "draft": False, "text": text, "firstCommentText": first,
            "media": [RAW + f"{k}.mp4"], "videoThumbnailUrl": RAW + f"{k}_cover.jpg", "mediaAltText": [alt],
            "providers": prov, "publicationDate": {"dateTime": date, "timezone": "Asia/Seoul"}, "shortener": False,
            "facebookData": {"type": "REEL", "title": title.split(" | ")[0]},
            "instagramData": {"type": "REEL", "showReelOnFeed": True, "isAiGenerated": not clip},
        }
        if "y" in nets:
            info["youtubeData"] = {"title": title[:95], "type": "short", "privacy": "public", "madeForKids": False,
                                   "isAiGeneratedContent": not clip, "category": "ENTERTAINMENT" if not clip else "EDUCATION",
                                   "tags": YT_TAGS if not clip else ["클립비즈", "안심클립", "클립마켓", "하이클립", "장애인고용", "인사담당자", "기업"]}
        out.append(dict(id=k, blog="7638337" if clip else "7637847", date=date + "+09:00", info=info))
    return out


if __name__ == "__main__":
    ps = build()
    json.dump(ps, open(Path(__file__).resolve().parent / "posts.json", "w"), ensure_ascii=False, indent=1)
    for p in ps:
        print(p["id"], p["date"], len(p["info"]["text"]), p["info"].get("youtubeData", {}).get("title", "-"))
