# 예약 글(2026-12-20). 글 규칙은 '주간 편성과 보강' 지시문 4-1절, 운영설정 49행(앱 안내).
import json
import re
from tables3 import EP
from tbl import years

RAW = "https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/main/w/261219b/pub/"
APP = {
    "W03_mom_words": "엄마 생신을 앱에 한 번 넣어 두면 올해 흐름을 같이 볼 수 있어요. 안드로이드 플레이 스토어에서 홍책사.",
    "W08_month_shine": "부모님 생신을 저장해 두고 싶다면 플레이 스토어에서 홍책사를 찾아보세요. 안드로이드 앱이에요.",
    "W13_popular": "휴대폰 첫 화면에 두고 오늘 한 줄만 봐도 돼요. 안드로이드는 플레이 스토어에서 홍책사.",
    "W17_wide_feet": "이동하면서 볼 땐 앱이 편해요. 플레이 스토어에서 홍책사(안드로이드).",
}


def lines(ep):
    k = ep["kind"]
    if k in ("rank", "years"):
        rows = ep["rows"] if k == "years" else ep["rows"][:3]
        out = []
        for i, (t, lo, hi) in enumerate(rows):
            ys = ", ".join(f"{y % 100:02d}" for y in years(t, lo, hi))
            out.append((f"{i + 1}위 " if k == "rank" else "") + f"{t}띠 {ys}년생")
        return out
    if k == "rankm":
        return [f"{i + 1}위 {r[0]}: {r[1]}" for i, r in enumerate(ep["rows"][:3])]
    return []


def hcs(ep, ig):
    body = [ep["cap"]]
    ls = lines(ep)
    if ls:
        body.append("\n".join(ls))
    body.append(f"홍책사 한 수: {ep['hansu']}.")
    body.append(ep["send"])
    body.append("내 생일로 보는 2027 흐름은 hongchaksa.kr/2027")
    body.append("1월생과 입춘 전 2월생은 앞 해 띠로 봐요." if ep["kind"] in ("rank", "years") else "")
    body.append("홍책사는 가상인물, 재미와 자기 성찰을 위한 풀이예요.")
    body.append(f"{ep['ht']} #2027운세 #홍책사")
    text = ep["title"] + "\n\n" + "\n\n".join(b for b in body if b)
    key = ep["id"].split("_")[0].lower() + ("i" if ig else "") + "261219"
    if ep["fc"] == "ref":
        fc = f"{ep['q']} 내 생일로 자세히 보기 hongchaksa.kr/2027?ref={key}"
    elif ep["fc"] == "app":
        fc = APP[ep["id"]]
    else:
        fc = ep["q"]
    return text, fc


TAGS = {"year": ["출생연도", "띠별운세", "띠순위"], "month": ["태어난달", "생일운세", "월별운세"],
        "digit": ["끝자리운세", "출생연도", "타고난복"], "family": ["가족띠", "띠궁합", "띠별성격"]}


def post(ep, kind):
    ig = kind == "ig"
    text, fc = hcs(ep, ig)
    f = ep["id"] + ("_ig" if ig else "")
    info = {"autoPublish": True, "draft": False, "text": text, "firstCommentText": fc, "media": [RAW + f + ".mp4"],
            "videoThumbnailUrl": RAW + f + "_cover.jpg", "shortener": False, "hasNotReadNotes": False, "descendants": [],
            "publicationDate": {"dateTime": ep["date"] + ("T20:00:00" if ig else "T17:17:00"), "timezone": "Asia/Seoul"}}
    if ig:
        info["providers"] = [{"network": "instagram"}]
        info["instagramData"] = {"type": "REEL", "showReelOnFeed": True, "isAiGenerated": True}
        info["mediaAltText"] = [f"{ep['title']} 표를 한 줄씩 여는 영상."]
    else:
        x = ep["id"].startswith("X")
        info["providers"] = [{"network": "youtube"}] + ([] if x else [{"network": "facebook"}])
        info["youtubeData"] = {"title": ep["title"], "type": "short", "privacy": "public", "category": "ENTERTAINMENT",
                               "tags": ["2027운세", "정미년", "2027년띠운세", "홍책사"] + TAGS[ep["axis"]], "madeForKids": False,
                               "isAiGeneratedContent": True}
        if not x:
            info["facebookData"] = {"type": "REEL", "title": ep["title"]}
    return info


HT = "\n\n계산 결과는 예상 참고액이고, 최종 인정은 한국장애인고용공단이 합니다."


def utm(site, n):
    return f"https://{site}/?utm_source=metricool&utm_medium=social&utm_campaign=w2701&utm_content={n}"


CLIP = [
    dict(id="C1_missed_0110", date="2027-01-13", title="연계고용 감면 신청, 1월 10일을 놓쳤다면",
         text="연계고용 감면신청서를 1월 10일까지 못 냈어도 올해 안에는 낼 수 있습니다.\n\n부담금은 1월 말까지 먼저 신고하고 납부합니다. 그 뒤 감면이 인정되면 낸 돈 가운데 감면금액만큼 돌려받을 수 있습니다(고용노동부 고시 연계고용에 따른 부담금 감면기준 제5조 제1항). 작년에 계약기간 1년 이상으로 연계고용 도급계약을 맺고 납품받은 회사가 대상입니다.\n\n서류는 도급계약서, 지급 영수증, 거래처 매출 확인 서류, 장애인근로자 확인 서류 네 가지입니다.\n\n예상 감면액 계산 " + utm("ansimclip.kr", "C01") + HT + "\n\n#장애인고용부담금 #연계고용 #안심클립",
         fc="1월에 서류가 몰리는 인사팀 동료에게 보내 주세요. 문의 070-8098-9342, 카카오톡 채널 클립비즈",
         alt="사무실 서류 장면 위로 감면 신청 기한과 서류 네 가지를 설명하는 영상.", tags=["장애인고용부담금", "연계고용", "부담금감면신청", "인사담당자", "안심클립"]),
    dict(id="C2_hiclip_3lines", date="2027-01-18", title="장애인 채용 공고, 이 세 줄 적혀 있나요",
         text="장애인 채용 공고에 지원이 뜸하다면 세 줄부터 확인해 보세요.\n\n출근 시간을 조정할 수 있는지, 건물에 경사로와 엘리베이터가 있는지, 재택이 되는 날이 며칠인지. 적혀 있으면 지원할지 정하기가 쉬워집니다.\n\n하이클립은 공고마다 직무, 근무조건, 지원환경을 함께 적는 채용정보 서비스입니다. 기업 공고 이용료는 2027년 1월 31일까지 받지 않습니다.\n\n" + utm("hiclip.kr", "C02") + "\n\n#장애인채용 #채용공고 #하이클립",
         fc="우리 회사 공고에는 세 줄 가운데 몇 줄이 있나요? 문의 070-8098-9342, 카카오톡 채널 클립비즈",
         alt="사무실에서 일하는 사람들 장면 위로 채용 공고에 적을 세 줄을 보여 주는 영상.", tags=["장애인채용", "채용공고", "인사담당자", "근무조건", "하이클립"]),
    dict(id="C3_market_fee", date="2027-01-22", title="중고설비 3억에 팔면 이용료는 얼마일까요",
         text="중고설비를 3억 원에 팔면 이용료는 100만 원입니다.\n\n클립마켓 이용료는 2027년 1월 1일부터 매각 금액의 1%이고 거래당 100만 원이 한도입니다. 3천만 원에 팔면 30만 원입니다. 판매기업마다 이용료가 붙는 첫 거래 1건은 받지 않고, 구매기업은 이용료가 없습니다(부가가치세 별도).\n\n안 쓰는 설비가 있으면 사진부터 올려 보세요.\n" + utm("clipmarket.kr", "C03") + "\n\n거래 성사 여부와 가격, 조건은 판매기업과 구매기업이 협의해 정합니다.\n\n#중고설비 #유휴자산 #클립마켓",
         fc="공장에 멈춰 선 설비, 지금 몇 대인가요? 문의 070-8098-9342, 카카오톡 채널 클립비즈",
         alt="공장 설비 장면 위로 클립마켓 매각 이용료 1%와 거래당 한도 100만 원을 설명하는 영상.", tags=["중고설비", "중고기계", "유휴자산", "설비매각", "클립마켓"]),
    dict(id="C4_last_week", date="2027-01-25", title="장애인고용부담금 신고, 1월 31일이 일요일입니다",
         text="장애인고용부담금 신고와 납부는 1월 31일까지입니다. 올해는 그날이 일요일이라 결재를 1월 29일 금요일까지 받아 두는 편이 안전합니다.\n\n나눠 낼 수 있는 부담금을 기한 안에 한 번에 내면 부담금액의 3%를 공제받습니다. 나눠 내면 1월, 4월, 7월, 10월 네 번입니다(장애인고용촉진법 시행령 제38조). 나눠 내는 것은 중소기업이거나 부담금이 100만 원 이상일 때 됩니다. 인원은 달마다 16일 이상 고용한 근로자로 셉니다.\n\n우리 회사 예상 부담금 " + utm("ansimclip.kr", "C04") + HT + "\n\n#장애인고용부담금 #부담금신고 #안심클립",
         fc="결재선에 있는 분께 미리 보내 두면 금요일이 편해집니다. 문의 070-8098-9342, 카카오톡 채널 클립비즈",
         alt="회의실과 서류 장면 위로 부담금 신고 마감과 일시납 3% 공제, 분할납부 달을 설명하는 영상.", tags=["장애인고용부담금", "부담금신고", "1월31일", "인사담당자", "안심클립"]),
    dict(id="C5_next_january", date="2027-01-29", title="내년 1월 부담금은 지금 맺는 계약에서 정해집니다",
         text="내년 1월에 낼 장애인고용부담금을 줄이려면 올해 초가 시작할 때입니다.\n\n연계고용 감면은 도급계약 기간이 1년 이상이어야 하고, 도급이 없거나 납품이 끝나지 않은 달은 감면을 산정하지 않습니다(고용노동부 고시 연계고용에 따른 부담금 감면기준 제3조, 제4조). 거래처는 인증받은 장애인 표준사업장이나 장애인 직업재활시설입니다. 감면 한도는 부담금의 90%와 도급액의 50% 가운데 작은 금액입니다.\n\n인쇄, 청소, 사무용품처럼 원래 쓰던 돈부터 살펴보세요.\n" + utm("ansimclip.kr", "C05") + HT + "\n\n#장애인고용부담금 #연계고용 #안심클립",
         fc="올해 구매 계획을 짜는 구매팀에 보내 주세요. 문의 070-8098-9342, 카카오톡 채널 클립비즈",
         alt="계약과 사무실 장면 위로 연계고용 감면 계약기간 1년과 거래처 요건을 설명하는 영상.", tags=["장애인고용부담금", "연계고용", "장애인표준사업장", "구매담당자", "안심클립"]),
]


def clip(c):
    return {"autoPublish": True, "draft": False, "text": c["text"], "firstCommentText": c["fc"], "media": [RAW + c["id"] + ".mp4"],
            "videoThumbnailUrl": RAW + c["id"] + "_cover.jpg", "shortener": False, "hasNotReadNotes": False, "descendants": [],
            "mediaAltText": [c["alt"]], "publicationDate": {"dateTime": c["date"] + "T18:10:00", "timezone": "Asia/Seoul"},
            "providers": [{"network": "youtube"}, {"network": "instagram"}, {"network": "facebook"}],
            "youtubeData": {"title": c["title"], "type": "short", "privacy": "public", "category": "EDUCATION", "tags": c["tags"] + ["클립비즈"],
                            "madeForKids": False, "isAiGeneratedContent": False},
            "instagramData": {"type": "REEL", "showReelOnFeed": True, "isAiGenerated": False},
            "facebookData": {"type": "REEL", "title": c["title"]}}


BAD = re.compile("[\u00b7\u30fb\u2027\u2219\u2022\u2190-\u21ff\u2026\u2014\u2013\u2713\u2714\u2605\u2606\u203b!\u25a0-\u25ff\U0001F300-\U0001FAFF]")
WORDS = ["결론부터", "핵심은", "단순히", "주목할", "종합적으로", "이러한 관점", "시사점", "매우 중요", "효과적으로", "혁신", "획기적", "최적", "강력한", "한 단계 더",
         "솔루션", "시너지", "인사이트", "완벽 가이드", "총정리", "놓치지 마세요", "지금 바로", "보장", "최초", "유일", "압도적", "취업지원", "취업추천", "취업상담", "안전결제",
         "대금 보관", "검수 완료", "AI", "HD현대", "대박", "무조건 부자"]

if __name__ == "__main__":
    allp = {}
    for ep in EP:
        allp[ep["id"] + "|yt"] = ("7637847", post(ep, "yt"))
        if not ep["id"].startswith("X"):
            allp[ep["id"] + "|ig"] = ("7637847", post(ep, "ig"))
    for c in CLIP:
        allp[c["id"] + "|all"] = ("7638337", clip(c))
    json.dump(allp, open("posts3.json", "w"), ensure_ascii=False, indent=1)
    n = 0
    blob = [(k, v[1]["text"] + v[1]["firstCommentText"] + v[1].get("youtubeData", {}).get("title", "")) for k, v in allp.items()]
    import scripts3
    blob += [(e["id"], json.dumps(e, ensure_ascii=False)) for e in EP] + [(k, json.dumps(s, ensure_ascii=False)) for k, s in scripts3.SPECS.items()]
    for k, b in blob:
        for m in BAD.findall(b):
            print("기호", k, repr(m)); n += 1
        for w in WORDS:
            if w in b:
                print("표현", k, w); n += 1
    print(len(allp), "건, 걸림", n, "제목 길이 최대", max(len(v[1]["youtubeData"]["title"]) for v in allp.values() if "youtubeData" in v[1]))
    from collections import Counter
    s = Counter(x.strip() for k, v in allp.items() if k.endswith(("yt", "all")) for x in re.split(r"\n+", v[1]["text"]) if x.strip())
    print([x for x in s.most_common(8)])
    print(allp["W05_hard_times_end|ig"][1]["text"]); print(allp["W05_hard_times_end|ig"][1]["firstCommentText"])
