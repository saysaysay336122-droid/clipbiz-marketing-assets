# 영업 영상 아홉 편 예약 글(2026-12-21). 앞 글의 사실과 고지는 그대로 두고 첫 두 줄, 제목, 가상인물 고지를 바꾼다.
import json
import sys
sys.path.insert(0, "/home/claude/v5")
RAW = "https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/main/w/261221/pub/"
FICT = "영상 속 콩트는 지어낸 이야기이고 인물은 모두 가상인물입니다."
P = dict(
    K02=(465963740, "직원 100명 된 날, 대표만 신났다 | 1월 부담금 신고", "직원이 100명이 된 날, 인사팀장만 웃지 않았습니다.", "대표가 직원 100명을 자랑하다가 1월 부담금 신고 이야기를 듣고 굳는 콩트와 안내.", "우리 회사는 이번 1월에 누가 신고하나요? 문의 070-8098-9342, 카카오톡 채널 클립비즈"),
    K03=(465963759, "2011년에 사서 2011년에 멈춘 기계", "마지막으로 돌린 게 언제냐고 물었더니, 산 해를 다시 말했습니다.", "공장에서 대표가 멈춘 기계를 언제 돌렸는지 묻고 설비팀장이 난감해하는 콩트와 안내.", "우리 공장에서 제일 오래 쉰 기계는 몇 년째인가요? 문의 070-8098-9342, 카카오톡 채널 클립비즈"),
    K04=(465963779, "0.2%p면 없는 거라던 대표님 | 2027 의무고용률 3.3%", "0.2%포인트면 없는 거나 마찬가지라고 하셨습니다. 한 명이었습니다.", "의무고용률이 0.2%포인트 오른다는 말에 안심하던 대표가 한 명 늘어난다는 말에 굳는 콩트와 안내.", "직원 수를 넣으면 몇 명이 나오나요? 문의 070-8098-9342, 카카오톡 채널 클립비즈"),
    K05=(465963794, "채용 공고 올렸다는데 지원자가 0명인 이유", "공고는 분명히 올렸습니다. 사내 게시판에요.", "채용 공고를 사내 게시판에만 올린 인사팀장 콩트와 기업 공고 안내.", "우리 회사 공고는 지금 어디에 올라가 있나요? 문의 070-8098-9342, 카카오톡 채널 클립비즈"),
    C1=(476999264, "감면 신청 마감을 13일에 알았다면 | 부담금 감면 신청", "감면 신청 마감은 1월 10일, 팀장님이 달력을 본 날은 13일입니다.", "감면 신청 마감을 사흘 지나서 안 인사팀장 콩트와 이후 절차 안내.", "1월에 서류가 몰리는 인사팀 동료에게 보내 주세요. 문의 070-8098-9342, 카카오톡 채널 클립비즈"),
    C2=(476999931, "엘리베이터는 있는데 공고에는 없습니다", "엘리베이터는 있습니다. 공고에만 없습니다.", "엘리베이터가 있는지 묻는 전화를 받은 박 대리와 공고를 쓴 팀장의 콩트와 안내.", "우리 회사 공고에는 세 줄 가운데 몇 줄이 있나요? 문의 070-8098-9342, 카카오톡 채널 클립비즈"),
    C3=(476999987, "3억에 팔았는데 이용료 보고 계산기를 의심했다", "1%라기에 계산기를 두드렸는데 100만 원이 안 나옵니다. 계산기는 멀쩡합니다.", "설비를 3억에 파는 대표가 이용료 100만 원을 듣고 계산기를 의심하는 콩트와 안내.", "공장에 멈춰 선 설비, 지금 몇 대인가요? 문의 070-8098-9342, 카카오톡 채널 클립비즈"),
    C4=(476999300, "일주일이나 남은 줄 알았던 팀장님 | 부담금 신고 마감", "일주일이나 남았다던 팀장님이 그날 밤 집에 전화했습니다.", "부담금 신고 마감일이 일요일인 것을 알게 된 인사팀장 콩트와 안내.", "결재선에 있는 분께 미리 보내 두면 금요일이 편해집니다. 문의 070-8098-9342, 카카오톡 채널 클립비즈"),
    C5=(477000057, "부담금 신고 끝난 지 2초 만에 들은 말", "신고를 끝내고 2초쯤 행복했습니다.", "부담금 신고를 끝낸 팀장에게 신입이 내년 것은 지금부터라고 말하는 콩트와 안내.", "올해 구매 계획을 짜는 구매팀에 보내 주세요. 문의 070-8098-9342, 카카오톡 채널 클립비즈"))
DROP = {"K02": "상시 근로자 100명이 넘는 회사라면 1월이 바빠져요.\n\n", "K03": "창고에 쌓아 둔 유휴자재, 올해도 그냥 넘기실 건가요?\n\n", "K05": "새해 채용 계획에 장애인 채용도 들어 있나요?\n\n"}
NAME = dict(K02="K02_levy_report", K03="K03_clipmarket_idle", K04="K04_quota_33", K05="K05_hiclip_free", C1="C1_missed_0110", C2="C2_hiclip_3lines", C3="C3_market_fee", C4="C4_last_week", C5="C5_next_january")


def info(k, L):
    i, title, lead, alt, fc = P[k]; x = next(q for q in L if q["id"] == i); t = x["text"]
    if k in DROP:
        assert DROP[k] in t; t = t.replace(DROP[k], "")
    a, _, tags = t.rpartition("\n\n#"); tags = "#" + tags
    tags = " ".join(tags.split()[:3])
    a = a.replace("신고, 납부해야 합니다", "신고하고 납부해야 합니다")
    text = f"{lead}\n\n{a}\n\n{FICT}\n\n{tags}"
    n = NAME[k]; yd = dict(x["youtubeData"]); yd.update(title=title, isAiGeneratedContent=True)
    return x, {"autoPublish": True, "draft": False, "text": text, "firstCommentText": fc, "media": [RAW + n + ".mp4"], "videoThumbnailUrl": RAW + n + "_cover.jpg", "shortener": False, "hasNotReadNotes": False,
               "descendants": [], "mediaAltText": [alt], "publicationDate": x["publicationDate"], "providers": [{"network": "youtube"}, {"network": "instagram"}, {"network": "facebook"}], "youtubeData": yd,
               "instagramData": {"type": "REEL", "showReelOnFeed": True, "isAiGenerated": True}, "facebookData": {"type": "REEL", "title": title}}


if __name__ == "__main__":
    import io, contextlib
    sys.path[:0] = ["../261219b", "../261213"]
    from load import L
    from posts3 import BAD, WORDS
    out = {}; n = 0
    for k in P:
        x, d = info(k, L); out[k] = dict(id=x["id"], uuid=x["uuid"], info=d); s = d["text"] + d["firstCommentText"] + d["youtubeData"]["title"] + d["mediaAltText"][0]
        for m in BAD.findall(s): print("기호", k, repr(m)); n += 1
        for w in WORDS:
            if w in s: print("표현", k, w); n += 1
        print(k, len(d["youtubeData"]["title"]), d["youtubeData"]["title"])
    json.dump(out, open("posts_ads.json", "w"), ensure_ascii=False, indent=1); print("걸림", n); print(out["K02"]["info"]["text"]); print(out["K04"]["info"]["text"]); print(out["K05"]["info"]["text"])
