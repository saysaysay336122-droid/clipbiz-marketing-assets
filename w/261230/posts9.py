# 2026-12-30 예약 글: 새 편 12, 날짜와 자리 옮기기, 페이스북 링크 줄 시험, 스레드 순위 글, 클립비즈 유튜브 제목
import json, sys, re, subprocess, hashlib
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent / "261227"), str(H.parent / "261224"), str(H.parent / "261224c"), str(H.parent / "261221"), str(H.parent / "261219b")]
import v9, tables6, tables7, tables4
from read_scripts import Y
OUT = Path("/home/claude/work/ops"); OUT.mkdir(exist_ok=True); [f.unlink() for f in OUT.glob("*")]
sha = subprocess.run("git rev-parse HEAD", shell=True, capture_output=True, text=True, cwd=H).stdout.strip(); RAW = f"https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/{sha}/w/261230/pub/"
HC, CB = json.load(open("/home/claude/work/hcs.json")), json.load(open("/home/claude/work/clb.json"))
NOTE = "홍책사는 가상인물, 재미와 자기 성찰을 위한 풀이예요."; YEAR = "1월생과 입춘 전 2월생은 앞 해 띠로 봐요."
KEEP = ("text", "firstCommentText", "media", "videoThumbnailUrl", "mediaAltText", "youtubeData", "facebookData", "instagramData", "threadsData")
def fnd(d, n, L=HC): r = [p for p in L if p["publicationDate"]["dateTime"][5:16] == d and "+".join(x["network"][:2] for x in p["providers"]) == n and (p.get("instagramData") or {}).get("type") != "STORY"]; assert len(r) == 1, (d, n, len(r)); return r[0]
def when(d): y = "2026" if d.startswith("12") else "2027"; return dict(dateTime=f"{y}-{d}:00", timezone="Asia/Seoul")
def keep(o, d=None, nets=None, **kw):
    i = {k: json.loads(json.dumps(o[k])) for k in KEEP if o.get(k) not in (None, [])}; nets = nets or [x["network"] for x in o["providers"]]
    if i.get("mediaAltText") == [None]: i.pop("mediaAltText")
    for n in ("youtube", "facebook", "instagram", "threads"):
        if n not in nets: i.pop(n + "Data", None)
    if "instagramData" in i: i["instagramData"] = {k: v for k, v in i["instagramData"].items() if k in ("type", "showReelOnFeed", "isAiGenerated", "autoPublish")}
    if o.get("descendants"): i["descendants"] = [dict(text=x["text"], providers=[dict(network="threads")], autoPublish=True, draft=False, threadsData=x["threadsData"], publicationDate=when(d) if d else o["publicationDate"]) for x in o["descendants"]]
    i.update(autoPublish=True, draft=False, shortener=False, hasNotReadNotes=False, providers=[dict(network=n) for n in nets], publicationDate=when(d) if d else o["publicationDate"]); i.update(kw); return i
J = []
def upd(key, o, info, brand="7637847"): J.append(dict(key=key, op="update", blog=brand, id=str(o["id"]), uuid=o["uuid"], info=info))
def new(key, info, brand="7637847"): J.append(dict(key=key, op="create", blog=brand, info=info))
def link(ref): return f"생일까지 넣으면 또 달라져요. 무료로 보기 hongchaksa.kr/2027?ref={ref}"
def ycap(rank): return "\n".join(f"{i + 1}위 {z}띠 {', '.join(Y[z].split())}년생" for i, z in enumerate(rank[:3]))
def rankpost(id, d, title, cap, han, send, q, ht, tags, yt=None, three=True):
    ref = "fb" + d[:5].replace("-", ""); body = [f"{title}\n{link(ref)}", cap] + ([ycap(v9.E[id]["rank"])] if three else []) + [f"홍책사 한 수: {han}", send, YEAR, NOTE, f"{ht} #2027운세 #홍책사"]
    return dict(text="\n\n".join(body), firstCommentText=q, media=[RAW + id + ".mp4"], videoThumbnailUrl=RAW + id + "_cover.jpg", autoPublish=True, draft=False, shortener=False, hasNotReadNotes=False, providers=[dict(network="facebook"), dict(network="youtube")], publicationDate=when(d),
        facebookData=dict(type="REEL", title=title), youtubeData=dict(title=yt or title, type="short", privacy="public", category="ENTERTAINMENT", tags=tags, madeForKids=False, isAiGeneratedContent=True))
TM = ["재물운", "이번주운세", "2027운세", "2027년띠운세", "출생연도", "홍책사"]; TW = ["이번주운세", "주간운세", "2027운세", "2027년띠운세", "출생연도", "홍책사"]; TD = ["좋은날", "일진", "2027운세", "띠별운세", "홍책사"]
NM = "버는 금액을 정해 주는 순위는 아니에요."
W = [("M01_money0108", "01-06T20:00", "1월 8일부터 14일, 재물운이 좋은 띠 순위", f"늘 뒤에 있던 소띠가 1위예요. 이레 동안 내 띠의 재물 글자가 드는 날을 세고, 짝이거나 같은 편인 날을 더했어요. {NM}", "들어온 돈은 사흘 두고 쓰기.", "소띠 가족한테 오늘은 먼저 보내 주세요.", "오늘은 이사 운도 재물운도 소띠가 1위예요. 우리 집 소띠는 몇 년생이에요?", "#재물운", TM, "1월 8일부터 14일, 재물운이 좋은 띠 순위 | 1위가 의외예요"),
     ("M02_money0115", "01-13T20:00", "1월 15일부터 21일, 재물운이 좋은 띠 순위", f"1위 토끼띠와 2위 호랑이띠는 재물 글자가 드는 날이 사흘이에요. {NM}", "장바구니에 담고 하루 재우기.", "장 보러 가는 배우자한테 보내 보세요.", "지난주 재물운 순위에서는 몇 위였어요?", "#재물운", TM, "1월 15일부터 21일, 재물운이 좋은 띠 순위 | 내 띠는 몇 위?"),
     ("M03_money0122", "01-20T20:00", "1월 22일부터 28일, 재물운이 좋은 띠 순위", f"1위 돼지띠와 3위 쥐띠는 26일, 27일, 28일에 재물 글자가 들어요. {NM}", "월급이 들어오면 저금부터 먼저 보내기.", "25일이 월급날인 가족한테 보내 보세요.", "월급날 제일 먼저 나가는 돈은 뭐예요?", "#재물운", TM, "1월 22일부터 28일, 재물운이 좋은 띠 순위 | 내 띠는 몇 위?"),
     ("M04_money0129", "01-27T20:00", "1월 29일부터 2월 4일, 재물운이 좋은 띠 순위", f"설 장을 보는 주예요. 1위 뱀띠는 주말을 끼고 나흘 동안 재물 글자가 들어요. {NM}", "설 장보기는 적어 간 것만 사기.", "설 장 같이 보는 형제한테 보내 보세요.", "올해 설 장보기, 누가 맡아요?", "#재물운", TM, "1월 29일부터 2월 4일, 재물운이 좋은 띠 순위 | 내 띠는 몇 위?"),
     ("J06_week0208", "02-07T17:17", "2월 8일부터 14일, 이번 주 운이 좋은 띠 순위", "1위 양띠는 8일과 13일이 편한 날이에요. 일요일마다 한 주 순위를 올려요.", "연휴 끝나는 날은 일찍 눕기.", "연휴 끝나고 출근하는 가족한테 보내 보세요.", "오늘 떡국 몇 그릇 드셨어요? 순위도 같이 남겨 주세요.", "#이번주운세", TW, "2월 8일부터 14일, 이번 주 운이 좋은 띠 순위 | 내 띠는 몇 위?"),
     ("J07_week0215", "02-14T17:17", "2월 15일부터 21일, 이번 주 운이 좋은 띠 순위", "1위 말띠는 16일과 21일이 편한 날이에요. 21일은 정월대보름이에요.", "좋은 날 하루는 나한테 쓰기.", "이번 주에 생일인 가족한테 보내 보세요.", "지난주보다 올랐어요, 내려갔어요?", "#이번주운세", TW, "2월 15일부터 21일, 이번 주 운이 좋은 띠 순위 | 내 띠는 몇 위?"),
     ("J08_week0301", "02-28T17:17", "3월 1일부터 7일, 이번 주 운이 좋은 띠 순위", "1위 뱀띠는 6일과 7일, 주말 이틀이 다 편한 날이에요. 일요일마다 한 주 순위를 올려요.", "3월 첫 주엔 하나만 새로 시작하기.", "새 학기 시작하는 집에 보내 보세요.", "3월에 새로 시작하는 거 있어요?", "#이번주운세", TW, "3월 1일부터 7일, 이번 주 운이 좋은 띠 순위 | 내 띠는 몇 위?")]
for w in W: new(w[0], rankpost(w[0], w[1], *w[2:9], yt=w[9]))
D = [("D02_febdays", "01-30T17:17", "2027년 2월, 띠별 좋은 날과 쉬어 갈 날", "쥐띠는 3일, 15일, 27일, 소띠는 2일, 14일, 26일처럼 내 띠와 짝이 되는 날을 좋은 날로 적었어요. 쉬어 갈 날은 내 띠와 마주 보는 날이라, 큰 결정만 하루 미루면 돼요.", "좋은 날엔 미룬 전화 한 통.", "2월 달력에 가족 띠를 찾아 동그라미 쳐 두세요.", "2월에 제일 중요한 날은 며칠이에요?", "#2월운세", ["2월운세"] + TD),
     ("D03_mardays", "02-26T20:00", "2027년 3월, 띠별 좋은 날과 쉬어 갈 날", "쥐띠는 11일과 23일, 소띠는 10일과 22일처럼 내 띠와 짝이 되는 날을 좋은 날로 적었어요. 쉬어 갈 날은 내 띠와 마주 보는 날이라, 큰 결정만 하루 미루면 돼요.", "좋은 날 하루는 약속 없이 비워 두기.", "3월 달력에 가족 띠를 찾아 동그라미 쳐 두세요.", "3월에 잡아 둔 약속, 며칠이에요?", "#3월운세", ["3월운세"] + TD),
     ("C01_moneymonth", "01-15T17:17", "2027년 띠별 재물운 좋은 달과 지갑 지킬 달", "좋은 달은 내 띠의 재물 글자가 드는 달, 지갑 지킬 달은 나와 같은 기운이 들어와 나눠 쓸 일이 많은 달이에요. 쥐띠와 돼지띠는 5월, 6월이 좋고 11월, 12월에는 지갑을 지켜요.\n\n달은 절기로 나눠서 그 달 초 며칠은 앞 달로 봐요. 버는 금액을 정해 주는 표는 아니에요.", "지갑 지킬 달엔 큰 결제 하루만 미루기.", "가계부 같이 쓰는 배우자한테 보내 보세요.", "우리 집은 누구 달부터 챙겨야 해요?", "#재물운", ["재물운", "2027년재물운", "2027운세", "띠별운세", "2027년띠운세", "홍책사"])]
for w in D: new(w[0], rankpost(w[0], w[1], *w[2:], three=False))
# 풍습 편
WAY = "온 김에 소원도 하나, 홍책사 안 가상 절 일수사\n1. hongchaksa.kr 열기\n2. 첫 화면을 내려 일수사 누르기\n3. 소원 한 줄 적고 태우기, 무료"
FK = {"nail": dict(d="01-12T20:00", old="01-12T20:00", h="손톱 아무 데나 버리지 말라던 말, 이 녀석 때문이래요.", b="집주인이 버린 손톱과 발톱을 오래 주워 먹은 쥐가 주인과 똑같은 사람으로 변했다는 옛이야기예요. 식구들도 못 알아봐서 진짜가 쫓겨났고, 고양이를 데려와서야 쥐인 게 들통났대요.\n\n머리카락 하나, 손톱 하나도 부모님께 받은 거라 소중히 하라는 뜻이 담겨 있대요.", s="옛이야기는 한국민족문화대백과 '쥐둔갑 설화'를 참고했어요.", tag="#옛날이야기 #손톱 #홍책사", q="밤에 손톱 깎다가 혼나 본 분 계세요?", r="nl0112", yt="손톱 아무 데나 버리지 말라던 이유, 쥐가 내가 된대요 | 옛말 풀이", yk=["옛날이야기", "속담", "손톱", "전래동화", "세시풍속", "일수사", "홍책사"], alt="어둠 속에서 이쪽을 보는 쥐와 노란 눈의 검은 고양이, 불 켜진 한옥 창호지 문이 이어지는 영상. 손톱을 아무 데나 버리지 말라던 옛말 이야기."),
      "sill": dict(d="01-17T20:00", old="01-17T20:00", h="문지방 밟지 말라던 말, 왜 그랬을까요?", b="옛사람들은 대문을 사람 얼굴에 빗댔대요. 그러면 맨 아래 문지방은 얼굴의 턱이라, 이름도 문턱이 됐고요. 문턱을 밟는 건 부모님 머리를 밟는 것과 같다고 여겨서 그렇게 조심했대요.\n\n오늘 집에 들어갈 땐 반 발짝만 더 크게, 들어가서는 부모님께 전화도 한 통 드려 보세요.", s="한국민속대백과사전 '문지방' 항목을 참고했어요.", tag="#옛말 #문지방 #홍책사", q="문지방 밟았다가 혼나 본 분 계세요?", r="sl0117", yt="문지방 밟지 말라던 이유, 문턱은 얼굴의 턱이래요 | 옛말 풀이", yk=["옛말", "문지방", "문턱", "속담", "세시풍속", "일수사", "홍책사"], alt="한옥 대문과 나무 문턱, 밤에 불 켜진 창호지 문이 이어지는 영상. 문지방을 밟지 말라던 옛말의 까닭.")}
for k, f in FK.items():
    o = fnd(f["old"], "in"); text = f"{f['h']}\n\n{f['b']}\n\n{WAY}\n\n{f['s']}\n{NOTE}\n{f['tag']}"; base = dict(media=[RAW + k + "2027.mp4"], videoThumbnailUrl=RAW + k + "2027_cover.jpg", autoPublish=True, draft=False, shortener=False, hasNotReadNotes=False, publicationDate=when(f["d"])); way = lambda n: f"{f['q']} 일수사 가는 길은 hongchaksa.kr/?ref={f['r']}{n} 첫 화면을 조금 내리면 있어요."
    upd(k + "_igfb", o, dict(base, text=text, firstCommentText=way("f"), mediaAltText=[f["alt"]], providers=[dict(network="facebook"), dict(network="instagram")], facebookData=dict(type="REEL", title=f["h"].rstrip(".")), instagramData=dict(autoPublish=True, type="REEL", showReelOnFeed=True, isAiGenerated=True)))
    new(k + "_yt", dict(base, text=text.split("\n\n", 1)[1], firstCommentText=way("y"), providers=[dict(network="youtube")], youtubeData=dict(title=f["yt"], type="short", privacy="public", category="ENTERTAINMENT", tags=f["yk"], madeForKids=False, isAiGeneratedContent=True)))
# 날짜와 자리 옮기기
def rep(o, a, b): assert a in o["text"], a; return o["text"].replace(a, b)
o = fnd("02-04T17:17", "fa+yo"); upd("ipchun_fb", o, keep(o, "02-04T08:10", ["facebook"], text=rep(o, "입춘 시각부터 사주로는 양띠 해가 시작돼요.", "오늘 오전 10시 46분이에요. 이 시각부터 사주로는 양띠 해가 시작돼요.").replace("부모님께 오늘 저녁 안부로 보내 보세요.", "부모님께 오늘 아침 안부로 보내 보세요.")))
o = fnd("02-04T20:00", "in"); upd("ipchun_ig", o, keep(o, "02-04T08:10", text=rep(o, "입춘 시각부터 사주로는 양띠 해가 시작돼요.", "오늘 오전 10시 46분이에요. 이 시각부터 사주로는 양띠 해가 시작돼요.").replace("부모님께 오늘 저녁 안부로 보내 보세요.", "부모님께 오늘 아침 안부로 보내 보세요.")))
o = fnd("02-07T17:17", "fa+yo"); upd("yut_fbyt", o, keep(o, "02-04T17:17")); o = fnd("02-07T20:00", "in"); upd("yut_ig", o, keep(o, "02-06T20:00"))
o = fnd("02-06T20:00", "in"); upd("drive_ig", o, keep(o, "02-04T20:00"))
o = fnd("02-02T20:00", "in"); upd("feast_ig", o, keep(o, "02-07T20:00"))
o = fnd("02-14T17:17", "fa+yo"); upd("val_fb", o, keep(o, "02-14T08:10", ["facebook"])); y = keep(o, "02-14T18:20", ["youtube"]); new("val_yt", y)
o = fnd("02-14T20:00", "in"); upd("val_ig", o, keep(o, "02-14T08:10"))
o = fnd("02-28T17:17", "fa+yo"); upd("age_fbyt", o, keep(o, "03-01T17:17"))
o = fnd("03-01T17:17", "fa+yo"); upd("study_fbyt", o, keep(o, "02-27T20:00", text=rep(o, "내일 개학하는 손주네 집에", "다음 주에 개학하는 손주네 집에")))
o = fnd("01-15T17:17", "fa+yo"); upd("goodmonth_fbyt", o, keep(o, "01-15T20:00"))
# 인스타 직언: 알아봐 주는 말로 여는 닭띠, 개띠를 앞당김
nr, nd = fnd("01-20T20:00", "in"), fnd("01-28T20:00", "in"); st = {p["publicationDate"]["dateTime"][5:16]: p for p in HC if (p.get("instagramData") or {}).get("type") == "STORY"}
for key, o, n, s, t in (("rooster", fnd("12-30T20:00", "fa+in"), nr, st["12-30T20:30"], "닭띠분들, 남들이 놓친 거 내가 다 챙겼죠?"), ("dog", fnd("01-01T20:00", "fa+in"), nd, st["01-01T20:30"], "개띠분들, 한번 내 편이면 끝까지 챙겼죠?")):
    i = keep(n, o["publicationDate"]["dateTime"][5:16], ["facebook", "instagram"]); i["facebookData"] = dict(type="REEL", title=t); upd(key + "_igfb", o, i)
    upd(key + "_story", s, dict(autoPublish=True, draft=False, publicationDate=s["publicationDate"], text="", firstCommentText="", media=n["media"], providers=[dict(network=x["network"]) for x in s["providers"]], shortener=False, hasNotReadNotes=False, facebookData=dict(type="STORY"), instagramData=dict(autoPublish=True, type="STORY", isAiGenerated=True)))
o = fnd("01-12T20:00", "in"); upd("study12_ig", nr, keep(o, "01-20T20:00")); od = fnd("01-01T20:00", "fa+in"); upd("dog_old_draft", nd, dict(keep(od, "01-28T20:00", ["instagram"]), draft=True))
o = fnd("01-17T20:00", "in"); new("start_ig", keep(o, "02-02T20:00"))
# 페이스북 링크 줄 시험: 01-01~01-10
for d in ("01-01T17:17", "01-02T17:17", "01-03T17:17", "01-03T18:20", "01-04T17:17", "01-05T17:17", "01-06T17:17", "01-07T17:17", "01-08T17:17", "01-09T17:17", "01-10T17:17"):
    o = fnd(d, "fa+yo"); t = o["text"]; z = "내 생일로 보는 2027 흐름은 hongchaksa.kr/2027\n\n"; assert z in t, d; a, b = t.replace(z, "").split("\n", 1); ref = "fb" + d[:5].replace("-", "") + ("b" if d.endswith("18:20") else ""); upd("link" + d[:5] + ("b" if d.endswith("18:20") else ""), o, keep(o, text=f"{a}\n{link(ref)}\n{b}"))
# 스레드 순위 글
TDt = dict(replyControl="EVERYONE", type="POST", shareAsInstagramStory=False, isAiGenerated=False); rk = lambda e: [r[0] for r in e["rows"]]
R3 = v9.E
TH = [("01-26T12:30", "2027년 2월 운이 좋은 띠 순위예요.", rk(tables4.BY["N0203_feb"]), "우리 집 1등은 누구예요?", "2월은 호랑이의 달이라, 호랑이와 짝인 돼지띠를 1위로 봤어요."), ("01-31T21:10", "내일부터 한 주, 설날까지 운이 좋은 띠 순위예요.", rk(tables7.BY["Q07_week0201"]), "설에 모이는 가족 중에 누가 제일 위예요?", "이레 동안 내 띠와 짝이거나 같은 편인 날을 세어 순서를 매겼어요."),
      ("02-02T12:30", "2027년 2월 재물운이 좋은 띠 순위예요.", rk(tables6.BY["M_feb_money"]), "세뱃돈 담당은 몇 위예요?", "2월은 나무의 달이라 쇠 띠인 닭띠와 원숭이띠에게 재물 자리예요. 버는 금액을 정해 주는 순위는 아니에요."), ("02-08T21:10", "이번 주, 운이 좋은 띠 순위예요.", R3["J06_week0208"]["rank"], "연휴 끝나고 나는 몇 위예요?", "2월 8일부터 14일까지, 내 띠와 짝이거나 같은 편인 날을 세었어요."),
      ("02-15T21:10", "이번 주, 말띠가 1위로 올라왔어요.", R3["J07_week0215"]["rank"], "나는 올랐어요, 내려갔어요?", "2월 15일부터 21일까지, 내 띠와 짝이거나 같은 편인 날을 세었어요."), ("02-22T21:10", "2027년 3월 운이 좋은 띠 순위예요.", "개 양 돼지 호랑이 용 토끼 뱀 소 말 원숭이 쥐 닭".split(), "3월에 새로 시작하는 사람은 몇 위예요?", "3월은 토끼의 달이라, 토끼와 짝인 개띠를 1위로 봤어요."), ("02-25T12:30", "2027년 3월 재물운이 좋은 띠 순위예요.", rk(tables7.BY["Q20_marmoney"]), "오늘 월급날인 사람은 몇 위예요?", "3월은 나무의 달이라 쇠 띠에게 재물 자리예요. 버는 금액을 정해 주는 순위는 아니에요."), ("02-28T21:10", "내일부터 한 주, 뱀띠가 1위예요.", R3["J08_week0301"]["rank"], "3월 첫 주, 나는 몇 위예요?", "3월 1일부터 7일까지, 내 띠와 짝이거나 같은 편인 날을 세었어요.")]
for d, a, z, q, why in TH:
    o = fnd(d, "th"); assert len(z) == 12; n = [f"{i + 1} {x}" for i, x in enumerate(z)]; ref = "thr" + d[:5].replace("-", "")
    upd("th" + d[:5], o, dict(autoPublish=True, draft=False, publicationDate=when(d), text=f"{a}\n{', '.join(n[:4])}\n{', '.join(n[4:8])}\n{', '.join(n[8:])}\n{q}\n#운세", firstCommentText="", providers=[dict(network="threads")], shortener=False, hasNotReadNotes=False, threadsData=TDt,
        descendants=[dict(text=f"{why}\n내 생일로 보는 2027 흐름은 여기서 봐요. https://hongchaksa.kr/2027?ref={ref}\n재미와 자기 성찰을 위한 풀이예요.", providers=[dict(network="threads")], autoPublish=True, draft=False, threadsData=TDt, publicationDate=when(d))]))
# 클립비즈 유튜브 제목
YT = {"12-31T18:10": "장애인고용부담금은 어디에 쓰일까, 다른 회사 장려금으로 갑니다", "01-04T18:10": "연계고용 감면액, 같은 2억 거래인데 회사마다 다른 이유 | 장애인고용부담금", "01-05T18:10": "근로지원인 서비스, 업무를 돕는 사람을 회사가 뽑아야 할까 | 장애인 채용", "01-06T18:10": "중고설비 매각, 같은 기계인데 누구는 제값 받고 누구는 깎이는 이유", "01-07T18:10": "연계고용 6개월 계약은 장애인고용부담금 감면이 안 됩니다", "01-08T18:10": "장애인고용부담금, 장애인 직원이 0명인 달은 최저임금만큼 냅니다", "01-11T18:10": "장애인 채용 전 의학적 검사, 법으로 금지입니다", "01-12T18:10": "장애인 채용 공고의 '운전면허 필수', 혹시 습관인가요",
      "01-13T18:10": "연계고용 감면 신청 마감을 13일에 알았다면 | 장애인고용부담금", "01-15T18:10": "매년 1월 1억 2천이 사라지는 회사 | 장애인고용부담금", "01-18T18:10": "엘리베이터는 있는데 공고에는 없습니다 | 장애인 채용 공고", "01-22T18:10": "중고설비 3억에 팔고 이용료 보고 계산기를 의심했다 | 클립마켓", "01-25T18:10": "일주일이나 남은 줄 알았던 팀장님 | 장애인고용부담금 신고 마감", "01-29T18:10": "부담금 신고 끝난 지 2초 만에 들은 말 | 장애인고용부담금, 연계고용"}
for d, t in YT.items():
    o = next(p for p in CB if p["publicationDate"]["dateTime"][5:16] == d and any(x["network"] == "youtube" for x in p["providers"])); i = keep(o); i["youtubeData"]["title"] = t; assert len(t) <= 70; upd("cb" + d[:5], o, i, "7638337")
bad = "·・‧∙•→←↑↓…—–✓✔★☆※!✨"; ban = ["결론부터", "핵심은", "단순히", "특히 주목", "종합적으로", "이러한 관점", "시사점", "매우 중요", "효과적", "혁신", "획기적", "최적", "강력한", "한 단계 더", "솔루션", "시너지", "인사이트", "완벽 가이드", "총정리", "놓치지", "지금 바로"]
b0 = b1 = 0
for j in J:
    s = json.dumps(j["info"], ensure_ascii=False); f = [c for c in bad if c in s]; g = [w for w in ban if w in s]; b0 += len(f); b1 += len(g)
    if f or g: print("검사", j["key"], f, g)
    t = json.dumps(j["info"], ensure_ascii=False, indent=2); t += "\n" * max(0, 2100 - len(t)); p = OUT / f"{j['key']}.json"; p.write_text(t, encoding="utf-8"); j["sha"] = hashlib.sha256(p.read_bytes()).hexdigest(); j["file"] = str(p); j["len"] = len(t)
json.dump(J, open("/home/claude/work/ops9.json", "w"), ensure_ascii=False, indent=1); print(len(J), "건, 기호", b0, "표현", b1)
