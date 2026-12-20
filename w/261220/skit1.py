# 콩트 1 '전사 단톡방에 잘못 보낸 숫자'(안심클립, 2027-01-15)
import json, subprocess
from lib import *  # noqa: F403
from film import film
SID = "K1_allhands"
v = {k: vlen(k)[1] for k in "s1_t1 s1_p1 s1_c1 s1_t2 s1_c2 s1_n1 s1_t3 s1_n2 s1_c3 s1_t4 s1_e1".split()}
t = {}
t["t1"] = 0.0; V = [("s1_t1", 0.12)]
t["p1"] = 0.12 + v["s1_t1"] + 0.2; V.append(("s1_p1", t["p1"] + 0.05))
t["d1"] = t["p1"] + v["s1_p1"] + 0.12
t["x"] = t["d1"] + 0.7; t["d2"] = t["x"] + 0.85
t["ty1"] = t["d2"] + 0.35
t["c1"] = t["ty1"] + 0.7; V.append(("s1_c1", t["c1"] + 0.03))
t["t2"] = t["c1"] + v["s1_c1"] + 0.3; V.append(("s1_t2", t["t2"] + 0.03))
t["c2"] = t["t2"] + v["s1_t2"] + 0.12; V.append(("s1_c2", t["c2"] + 0.03))
t["n1"] = t["c2"] + v["s1_c2"] + 0.5; V.append(("s1_n1", t["n1"] + 0.03))
t["t3"] = t["n1"] + v["s1_n1"] + 0.1; V.append(("s1_t3", t["t3"] + 0.03))
t["n2"] = t["t3"] + v["s1_t3"] + 0.35; V.append(("s1_n2", t["n2"] + 0.03))
t["card"] = t["n2"] + v["s1_n2"] - 0.55
t["c3"] = t["card"] + 1.75; V.append(("s1_c3", t["c3"] + 0.03))
t["t4"] = t["c3"] + v["s1_c3"] + 0.12; V.append(("s1_t4", t["t4"] + 0.03))
t["d4"] = t["t4"] + v["s1_t4"] + 0.35
T_END = round(t["d4"] + 0.95, 3)
E_LEN = 4.6; TOTAL = round(T_END + E_LEN, 2); V.append(("s1_e1", T_END + 0.25))
DEL = "삭제된 메시지입니다"
MS = [
    dict(at=t["t1"], who="me", text="박 대리, 1억 2천 그거 대표님은 아직 모르시지?", cnt=1, dl=t["d1"]),
    dict(at=t["p1"], who="박 대리", text="팀장님, 여기 전사방이에요"),
    dict(at=t["x"], who="me", text="다들 못 보셨죠?", dl=t["d2"]),
    dict(at=t["c1"], who="대표님", text="1억 2천 뭐?", typ=t["ty1"]),
    dict(at=t["t2"], who="me", text="점심값입니다"),
    dict(at=t["c2"], who="대표님", text="점심을 1억 2천어치?"),
    dict(at=t["n1"], who="신입", text="대표님, 그거 장애인고용부담금이에요"),
    dict(at=t["t3"], who="me", text="신입아"),
    dict(at=t["n2"], who="신입", text="원래 사던 걸로 줄일 수 있는지 계산해 봤는데요"),
    dict(at=t["card"], who="신입", card=1),
    dict(at=t["c3"], who="대표님", text="신입,<br>내일 점심은 나랑 먹지"),
    dict(at=t["t4"], who="me", text="저도 갑니다", dl=t["d4"]),
]
C0, C1 = 2.0, t["p1"] + 1.7
KEYS = ["ㅂㅈㄷㄱㅅㅛㅕㅑㅐㅔ", "ㅁㄴㅇㄹㅎㅗㅓㅏㅣ", "ㅋㅌㅊㅍㅠㅜㅡ"]
HTML = """<!doctype html><html><head><meta charset=utf-8><style>
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1920px;background:#DDE4EB;font-family:'Noto Sans CJK KR',sans-serif;position:relative;overflow:hidden;color:#141A21}
.head{position:absolute;left:0;right:0;top:0;height:268px;background:#F5F7F9;z-index:9;border-bottom:2px solid #CDD5DD}
.room{position:absolute;left:64px;top:148px;font-size:50px;font-weight:700;letter-spacing:-1px}
.room b{color:#7A8794;font-weight:500;margin-left:14px}
.fic{position:absolute;left:66px;top:220px;font-size:22px;color:#8A95A0}
.area{position:absolute;left:40px;right:120px;top:268px;height:1160px;overflow:hidden}
.in{position:absolute;left:0;right:0;bottom:26px;display:flex;flex-direction:column}
.row{display:flex;margin-top:26px;align-items:flex-end}
.row.me{justify-content:flex-end}
.av{flex:0 0 100px;width:100px;height:100px;border-radius:38px;color:#fff;font-size:44px;font-weight:700;display:flex;align-items:center;justify-content:center;align-self:flex-start;margin-right:20px}
.nm{font-size:36px;color:#5A6672;margin:0 0 8px 6px;font-weight:500}
.b{font-size:60px;line-height:1.32;padding:26px 36px;border-radius:40px;word-break:keep-all;letter-spacing:-1.2px;max-width:730px;background:#fff;box-shadow:0 2px 8px rgba(0,0,0,.06)}
.o .b{border-top-left-radius:10px}.me .b{background:#CFE2FF;border-top-right-radius:10px}
.b.del{color:#8A95A0;background:#EDF1F5;font-size:52px;box-shadow:none}
.cnt{font-weight:800;color:#E8590C;margin-right:16px;line-height:1;transform-origin:100% 100%}
.dots{display:flex;gap:14px;height:80px;align-items:center}.dots i{width:18px;height:18px;border-radius:50%;background:#8A95A0}
.hook{position:absolute;left:64px;top:400px;font-weight:900;font-size:104px;line-height:1.26;letter-spacing:-4px;color:#141A21}
.hook em{font-style:normal;color:#E8590C}
.cd{background:#fff;border-radius:36px;width:700px;padding:34px 38px;box-shadow:0 4px 16px rgba(0,0,0,.1)}
.cd h4{font-size:44px;letter-spacing:-1px;margin-bottom:22px}
.cd p{display:flex;justify-content:space-between;font-size:40px;color:#46525E;border-top:2px solid #E3E8ED;padding:18px 0}
.cd p b{color:#141A21}.cd .bl{width:290px;height:48px;border-radius:10px;background:#2F80ED;filter:blur(11px);opacity:.75}
.cd small{font-size:28px;color:#7A8794}
.bar{position:absolute;left:0;right:0;top:1428px;height:112px;background:#F5F7F9;border-top:2px solid #CDD5DD;display:flex;align-items:center;padding:0 40px}
.bar div{flex:1;height:76px;border-radius:38px;background:#fff;border:2px solid #D5DCE3;font-size:34px;color:#9AA5AF;display:flex;align-items:center;padding:0 32px}
.kb{position:absolute;left:0;right:0;top:1540px;bottom:0;background:#CBD2D9;padding:16px 10px}
.kb div{display:flex;justify-content:center;gap:10px;margin-bottom:14px}.kb i{font-style:normal;width:94px;height:104px;background:#fff;border-radius:14px;display:flex;align-items:center;justify-content:center;font-size:42px;color:#2A323A}
</style></head><body>
<div class=head><div class=room>전사 공지방<b>248</b></div><div class=fic>등장인물은 가상 인물입니다</div></div>
<div class=area><div class=in id=in></div></div><div id=hk></div>
<div class=bar><div>메시지 입력</div></div><div class=kb>__KB__</div>
<script>
const MS=__MS__,C0=__C0__,C1=__C1__,HE=__HE__,DEL='__DEL__';
const COL={'박 대리':'#7C9CBF','대표님':'#8A6FB0','신입':'#5E9E7A'};
const E=x=>{x=Math.max(0,Math.min(1,x));return 1-Math.pow(1-x,3)};
let last='';
function render(t){let h='',prev=null,off=0;
 for(const m of MS){const typing=m.typ!=null&&t>=m.typ&&t<m.at;if(t<m.at&&!typing)continue;
  const me=m.who==='me',first=m.who!==prev;prev=m.who;const a=typing?1:E((t-m.at)/.16);
  let inner,cls='b';const del=m.dl!=null&&t>=m.dl;
  if(typing){const k=Math.floor(t*5)%3;inner='<div class=dots>'+[0,1,2].map(i=>`<i style="opacity:${i===k?1:.35}"></i>`).join('')+'</div>'}
  else if(m.card){inner='<h4>우리 회사 예상 감면액</h4><p><span>작년 부담금</span><b>120,000,000원</b></p><p><span>예상 감면액</span><span class=bl></span></p><small>예상 참고액입니다</small>';cls='cd'}
  else if(del){inner=DEL;cls='b del'}else inner=m.text;
  let shake='';if(del&&t<m.dl+.2)shake=`translateX(${Math.round(8*Math.sin((t-m.dl)*60))}px)`;
  const sc=m.at===0?1:(.86+.14*a);
  let c='';if(m.cnt&&!del){const p=Math.max(0,Math.min(1,(t-C0)/(C1-C0)));const n=Math.round(248*(1-p*p*(3-2*p)));const s=p>0?64:50;c=n>0?`<span class=cnt style="font-size:${s}px">${n}</span>`:`<span class=cnt style="font-size:40px">모두 읽음</span>`}
  const st=`style="transform:${shake} scale(${sc.toFixed(3)});transform-origin:${me?'100% 100%':'0 100%'};opacity:${a.toFixed(2)}"`;
  if(me)h+=`<div class="row me" ${first?'':'s'}>${c}<div class="${cls}" ${st}>${inner}</div></div>`;
  else h+=`<div class="row o">${first?`<div class=av style="background:${COL[m.who]}">${m.who[0]}</div>`:'<div class=av style="visibility:hidden;height:10px"></div>'}<div>${first?`<div class=nm>${m.who}</div>`:''}<div class="${cls}" ${st}>${inner}</div></div></div>`;
 }
 const o=t<HE?1:Math.max(0,1-(t-HE)/.2);
 const k=o>0?`<div class=hook style="opacity:${o.toFixed(2)}">전사 단톡방에<br><em>잘못 보낸 메시지</em></div>`:'';
 const s=h+k;if(s!==last){document.getElementById('in').innerHTML=h;document.getElementById('hk').innerHTML=k;last=s}return s}
</script></body></html>"""
KB = "".join("<div>" + "".join(f"<i>{c}</i>" for c in r) + "</div>" for r in KEYS)
H_ = (HTML.replace("__KB__", KB).replace("__MS__", json.dumps(MS, ensure_ascii=False)).replace("__C0__", f"{C0}").replace("__C1__", f"{C1:.3f}")
      .replace("__HE__", f"{t['p1'] + 0.2:.3f}").replace("__DEL__", DEL))
body = TMP / f"{SID}_body.mp4"
n = film(H_, T_END, body, TMP / SID)
END = dict(title="안심클립", body="우리 회사 예상 감면액 1분 계산", url="ansimclip.kr",
           small="예상 참고액이며 최종 인정은 한국장애인고용공단이 합니다\n문의 070-8098-9342")
ec = narr.endcard(dict(id=SID, brand="clip", end=END), E_LEN, TMP / f"{SID}_endc.mp4")
lst = TMP / f"{SID}_l.txt"; lst.write_text(f"file '{body}'\nfile '{ec}'\n"); vid = TMP / f"{SID}_v.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
                "-r", "30", "-pix_fmt", "yuv420p", str(vid)], check=True)
ev = [(0.0, "whoosh", 0.8), (0.02, "pop", 0.7)]
x = C0
while x < C1:
    ev.append((x, "tick", 0.6)); x += max(0.16, 0.42 * (1 - (x - C0) / (C1 - C0)))
ev += [(t[k], "pop", 0.7) for k in ("p1", "x", "c1", "t2", "c2", "t3", "n2", "c3", "t4")]
ev += [(t[k], "click", 1.6) for k in ("d1", "d2", "d4")] + [(t[k] + 0.03, "whoosh", 0.3) for k in ("d1", "d2", "d4")]
ev += [(t["n1"], "boom", 0.55), (t["n1"], "pop", 0.8), (t["card"], "ding", 0.8), (T_END, "ding", 0.8), (T_END + 0.35, "logo", 0.5)]
wav = mix(SID, TOTAL, [(0, t["n1"] - 0.45, "comedy", "D"), (t["n1"] + 0.1, T_END, "groove", "C"), (T_END, TOTAL, "office", "C")], V, ev,
          cuts=[(0, 0.35), (t["n1"] - 0.45, t["n1"] + 0.6)])
out = PUB / f"{SID}.mp4"; finish(vid, wav, out); cover(out, 1.0)
print(SID, TOTAL, "shots", n, {k: round(x, 2) for k, x in t.items()}, T_END)
