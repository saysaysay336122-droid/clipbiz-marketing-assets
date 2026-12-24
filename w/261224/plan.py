# 예약 글 바꿀 계획(2026-12-24)을 파일로 만든다. 각 파일은 Metricool에 넣는 info 전체다.
import json, hashlib, os
S = {r["id"]: r for r in json.load(open("backup_sched_261224.json"))}
P = json.load(open("posts6.json"))
KEEP = ("text", "firstCommentText", "media", "videoThumbnailUrl", "mediaAltText", "providers", "instagramData", "facebookData", "youtubeData", "threadsData")


def old(i, date=None, nets=None, time=None):
    r = S[i]; d = {"autoPublish": True, "draft": False}
    for k in KEEP:
        if r.get(k) not in (None, [], ""): d[k] = json.loads(json.dumps(r[k]))
    d["providers"] = [{"network": p["network"]} for p in r["providers"]]
    if d.get("mediaAltText") == [None]: d.pop("mediaAltText")
    have = nets or [p["network"] for p in r["providers"]]
    if nets: d["providers"] = [{"network": n} for n in nets]
    for n, k in (("youtube", "youtubeData"), ("facebook", "facebookData"), ("instagram", "instagramData"), ("threads", "threadsData")):
        if n not in have: d.pop(k, None)
    for k in ("instagramData",):
        if k in d: d[k] = {a: b for a, b in d[k].items() if a in ("type", "showReelOnFeed", "isAiGenerated", "collaborators")}
    a, b = r["publicationDate"]["dateTime"].split("T")
    d["publicationDate"] = {"dateTime": f"{date or a}T{time or b}", "timezone": "Asia/Seoul"}
    return d


OPS = []  # (이름, 바꿀 번호 또는 None, info)
def op(name, i, d): OPS.append((name, i, d))
YF = ["youtube", "facebook"]
op("1224_A", 465961734, P["A_2027_rank|yt"])
op("1224_X1ig", None, P["X1_jan_rank|ig"])
op("1224_X1fb", None, P["X1_jan_rank|fb"])
st = old(475500529, time="20:30:00"); st["media"] = P["X1_jan_rank|ig"]["media"]; st.pop("videoThumbnailUrl", None); st.pop("mediaAltText", None); op("1224_story", 475500529, st)
x = old(476995847, nets=YF); x["facebookData"] = {"type": "REEL", "title": x["youtubeData"]["title"]}; op("1225_X3", 476995847, x)
op("1226_B", 465961771, P["B_2027_money|yt"]); op("1226_Aig", None, P["A_2027_rank|ig"])
op("1227_J0", 475499801, P["J0_week1228|yt"])
IF = ["instagram", "facebook"]
op("1228_snake", 465962110, old(465962110, nets=IF)); op("1228_G", None, P["G_samjae|yt"])
op("1230_rooster", 465962146, old(465962146, nets=IF)); op("1230_D", None, P["D_month_late|yt"])
op("1231_E", 477288751, P["E_jan_money|yt"])
op("0101_dog", 477241221, old(477241221, nets=IF)); op("0101_one", 465962811, old(465962811, date="2027-01-01", nets=YF))
op("0102_W05", None, old(476997013, date="2027-01-02")); op("0102_Dig", None, P["D_month_late|ig"])
op("0103_J1", 475499810, P["J1_week0104|yt"])
op("0104_janchi", 477276042, old(477299347, date="2027-01-04"))
op("0105_I1", 477276100, P["I1_son_jan|yt"])
op("0108_oneline", 477276261, old(465961771, date="2027-01-08", nets=YF))
op("0107_luck", 476997045, old(476997045, date="2027-01-07")); op("0216_phrase", 477276200, old(477276200, date="2027-02-16"))
op("0110_ox", 465963355, old(465963355, nets=IF)); op("0110_J2", None, P["J2_week0111|yt"])
op("0111_F", 477277881, P["F_2027_move|yt"]); op("0112_K", 477277947, P["K_2027_papers|yt"])
op("0114_couple", 477278038, old(465961734, date="2027-01-14", nets=YF))
op("0117_J3", 477278156, P["J3_week0118|yt"]); op("0122_start", 477299262, old(477278156, date="2027-01-22"))
op("0119_work", 477279708, old(477276100, date="2027-01-19")); op("0120_H", 477299216, P["H_2027_child|yt"])
op("0124_J4", 477279760, P["J4_week0125|yt"]); op("0127_makeup", 477281130, old(477279760, date="2027-01-27"))
op("0126_feb", 477279855, old(477288257, date="2027-01-26")); op("0203_parcel", 477288257, old(477279708, date="2027-02-03"))
op("0128_I2", 477281188, P["I2_son_feb|yt"]); op("0215_listen", 476997013, old(477281188, date="2027-02-15"))
op("0202_M", 477299347, P["M_feb_money|yt"])
os.makedirs("ops", exist_ok=True)
idx = []
for n, i, d in OPS:
    t = json.dumps(d, ensure_ascii=False, indent=1)
    while len(t) < 2300: t = t[:-1] + " " * 100 + "\n}"
    open(f"ops/{n}.json", "w", encoding="utf-8").write(t); json.loads(t)
    h = hashlib.sha256(t.encode()).hexdigest()
    idx.append(dict(name=n, id=i, uuid=S[i]["uuid"] if i else None, when=d["publicationDate"]["dateTime"], nets=[p["network"] for p in d["providers"]], title=(d.get("youtubeData") or d.get("facebookData") or {}).get("title") or d.get("text", "")[:30], sha=h, len=len(t)))
json.dump(idx, open("ops/index.json", "w"), ensure_ascii=False, indent=1)
if __name__ == "__main__":
    for x in idx: print(x["name"], x["id"], x["uuid"], x["when"][5:16], "+".join(n[:2] for n in x["nets"]), x["title"], x["sha"], x["len"])
