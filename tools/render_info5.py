"""정보형 캐러셀 렌더러 5판(2026-12-06 디자인 v10). 안쪽 장 글자 키움, 숫자 제목은 큰 숫자, 2장에 표지 사진 띠, 마지막 장 댓글 질문과 저장 안내, 법령 근거는 아래 각주.
정보형 캐러셀 렌더러 4판(2026-12-06 디자인 v8). 표지 사진을 화면 전체에 깔고 아래로 짙어지는 그늘, 큰 제목, 강조 낱말 상자(벤치마크: 인기 정보형 캐러셀 표지).
정보형 캐러셀 렌더러 3판(2026-12-06 디자인 v6). 2판 위에 진행 막대, 본문 대비, 풀이 장 패널, 출처 줄, CTA 단추 폭을 손봤다.
정보형 캐러셀 렌더러 2판. 브랜드마다 고유한 화면 문법을 쓴다.

홍책사(hcs): 먹색 바탕에 한지 섬유 질감, 장마다 큰 한자 바탕 글자(mark), 인주색 낙관 '洪', 금빛 강조와 가는 금선 테.
클립비즈(b2b): 데이터 브리프. 표지는 큰 숫자(stat)와 색 바탕(navy, orange, paper), 본문은 점 격자 종이와 형광펜 강조.

사용법: python3 tools/render_info2.py spec.json 출력폴더 [--short] [ID ...]
카드 키: theme, series, foot, brand(서비스 이름), mark(한자), slides
표지 키: chip, hook, sub, stat(큰 숫자, 선택), hero(사진 경로, 선택), variant(b2b 표지 색: navy, orange, paper)
본문 장 종류: point, table, grid, list, cta (render_info.py 와 같은 키)
출력: <ID>_<tag>_<번호>.png(1080x1350), --short 면 <ID>_<tag>_s<번호>.png(1080x1920). --tag=v3 처럼 판 이름을 줄 수 있다(기본 v2)
"""
import base64
import html
import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
TEX = Path(__file__).resolve().parents[1] / "w" / "261205" / "tex"


def uri(p):
    p = Path(p)
    mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


HANJI = None
DOTS = None


def fmt(s):
    s = html.escape(s or "")
    s = re.sub(r"\*\*(.+?)\*\*", r"<em>\1</em>", s)
    return s.replace("\n", "<br>")


def text_em(line):
    line = line.replace("**", "")
    w = 0.0
    for ch in line:
        if ch in " ,.'":
            w += 0.3
        elif ch.isascii():
            w += 0.62 if ch != "%" else 0.85
        else:
            w += 1.0
    return w * 1.03


def fit(text, avail, cap):
    return min(cap, int(avail / max(text_em(l) for l in text.split("\n"))))


def prog(idx, total, on, off, w=168):
    seg = "".join(f"<span style='flex:1;height:6px;border-radius:3px;background:{on if i < idx else off}'></span>" for i in range(total))
    return f"<span style='display:inline-flex;gap:6px;width:{w}px;vertical-align:middle'>{seg}</span>"


NUM_PATS = [r"\d+(?:\.\d+)?%", r"\d[\d,]*\s?(?:만 원|억 원|원)", r"\d[\d,.]*\s?(?:명|일|시간|초|개월|년|가지|번|배|장|줄|구간|분)"]


def bignum(title):
    t = (title or "").replace("**", "").replace("\n", " ")
    for pat in NUM_PATS:
        found = []
        for m in re.finditer(pat, t):
            g = m.group(0).strip()
            pre = t[max(0, m.start() - 4):m.start()]
            digits = re.sub(r"[^\d]", "", g)
            if g.endswith("년") and len(digits) == 4:
                continue
            if g.endswith("일") and re.search(r"\d+월\s?$", pre):
                continue
            found.append(g)
        if found:
            return found[-1]
    return ""


LAW_RE = re.compile(r"\s?\(([^()]*(?:법|조|고시|시행령|규칙)[^()]*)\)")


def split_law(body):
    notes = LAW_RE.findall(body or "")
    return LAW_RE.sub("", body or ""), notes


def panel(inner_kick, title, body, src, dark):
    if dark:
        box = "background:rgba(217,180,108,.09);border:1.5px solid rgba(217,180,108,.5);border-radius:24px;padding:54px 50px"
        pill = "background:#D9B46C;color:#121A17"
        tcls, srcc = "ttl", "#B4BDB6"
    else:
        box = "background:#FFFFFF;border-left:10px solid #E8590C;border-radius:18px;padding:52px 48px;box-shadow:0 10px 30px rgba(15,42,74,.10)"
        pill = "background:#0F2A4A;color:#FFFFFF"
        tcls, srcc = "ttl b", "#4B5B6D"
    k = (f"<div style='margin-bottom:28px'><span style='display:inline-block;{pill};font-size:30px;font-weight:700;padding:10px 26px;border-radius:999px'>{inner_kick}</span></div>") if inner_kick else ""
    sr = f"<div style='margin-top:30px;padding-top:22px;border-top:1.5px solid {srcc}55;font-size:27px;line-height:1.5;color:{srcc}'>출처 {src}</div>" if src else ""
    return f"<div style='{box}'>{k}<div class='{tcls}' style='font-size:66px'>{title}</div><div class='bdy' style='margin-top:30px'>{body}</div>{sr}</div>"


# ───────────── 홍책사 ─────────────
HCS = dict(bg="#121A17", fg="#F3EEE2", sub="#B4BDB6", gold="#D9B46C", red="#C23B2A", line="rgba(217,180,108,.28)")


def hcs_page(card, s, idx, total, short):
    W, H = (1080, 1920) if short else (1080, 1350)
    c = HCS
    padT, padB, padL, padR = (250, 430, 84, 150) if short else (96, 104, 96, 96)
    avail = W - padL - padR
    mark = card.get("mark", "")
    seal = lambda sz: (f"<div style='width:{sz}px;height:{sz}px;background:{c['red']};border-radius:{int(sz*.14)}px;"
                       f"display:flex;align-items:center;justify-content:center;color:#FBEFE6;font-family:\"Noto Serif CJK KR\";"
                       f"font-weight:900;font-size:{int(sz*.62)}px;line-height:1;box-shadow:inset 0 0 0 {max(2,int(sz*.05))}px rgba(255,240,230,.55)'>洪</div>")
    typ = s["type"]
    base = (f"<div style='position:absolute;inset:0;background:{c['bg']}'></div>"
            f"<div style='position:absolute;inset:0;background:url({HANJI}) center/cover;opacity:1'></div>")
    frame = f"<div style='position:absolute;inset:34px;border:1.5px solid {c['line']};pointer-events:none'></div>"
    wm = (f"<div style='position:absolute;right:-60px;bottom:{'-40' if not short else '120'}px;font-family:\"Noto Serif CJK KR\";font-weight:900;"
          f"font-size:{760 if not short else 820}px;line-height:1;color:{c['gold']};opacity:.05'>{html.escape(mark)}</div>") if mark else ""
    count = f"{prog(idx, total, c['gold'], 'rgba(217,180,108,.22)')}<span style='margin-left:18px'>{idx} / {total}</span>"
    top = (f"<div style='display:flex;justify-content:space-between;align-items:center;font-size:28px;color:{c['sub']};letter-spacing:2px'>"
           f"<span style='display:flex;align-items:center;gap:16px'>{seal(48)}<span>{fmt(card['series'])}</span></span><span>{count}</span></div>")
    foot = f"<div style='font-size:28px;color:{c['sub']}'><b style='color:{c['fg']}'>홍책사</b> hongchaksa.kr</div>"
    kick = (f"<div style='display:flex;align-items:center;gap:18px;margin-bottom:26px'><span style='width:44px;height:3px;background:{c['gold']}'></span>"
            f"<span style='font-size:32px;font-weight:700;color:{c['gold']};letter-spacing:2px'>{fmt(s.get('kicker'))}</span></div>") if s.get("kicker") else ""
    body = ""
    if typ == "cover":
        hero = s.get("hero")
        hfs = fit(s["hook"], avail, 104 if hero else 112)
        stat = (f"<div style='font-family:\"Noto Serif CJK KR\";font-weight:900;font-size:{220 if not short else 240}px;line-height:1;color:{c['gold']};"
                f"letter-spacing:-6px;margin-bottom:26px'>{fmt(s['stat'])}</div>") if s.get("stat") else ""
        if not stat and mark and not hero:
            stat = (f"<div style='width:188px;height:188px;border:3px solid {c['gold']};outline:1.5px solid {c['line']};outline-offset:10px;"
                    f"display:flex;align-items:center;justify-content:center;font-family:\"Noto Serif CJK KR\";font-weight:900;font-size:138px;"
                    f"line-height:1;color:{c['gold']};margin:0 0 54px 10px'>{html.escape(mark)}</div>")
            wm = ""
        chip = (f"<span style='display:inline-block;background:{c['red']};color:#FFF4EC;font-size:30px;font-weight:700;padding:10px 26px;border-radius:999px'>"
                f"{fmt(s['chip'])}</span>")
        if hero:
            hfs = fit(s["hook"], avail, 120)
            ph = (f"<div style='position:absolute;inset:0;background:url({uri(hero)}) center {s.get('pos','40%')}/cover;filter:{'none' if s.get('flat') else 'brightness(%s) saturate(1.08)' % s.get('dim',1.0)}'></div>"
                  f"<div style='position:absolute;inset:0;{'display:none;' if s.get('flat') else ''}background:linear-gradient(to bottom, rgba(18,26,23,.5) 0%, rgba(18,26,23,0) 18%, rgba(18,26,23,0) {40 if s.get('shade') else 44}%, rgba(18,26,23,{.96 if s.get('shade') else .88}) {62 if s.get('shade') else 68}%, {c['bg']} 100%)'></div>"
                  f"<div style='position:absolute;inset:0;{'display:none;' if s.get('flat') else ''}background:url({HANJI}) center/cover;opacity:.18'></div>")
            body = (ph + frame +
                    f"<div style='position:absolute;left:{padL}px;right:{padR}px;top:{padT}px'>{chip}</div>"
                    f"<div class='cov' style='position:absolute;left:{padL}px;right:{padR}px;bottom:{padB + 70}px'>"
                    f"<div class='hook' style='font-size:{hfs}px;text-shadow:0 2px 18px rgba(0,0,0,.35)'>{fmt(s['hook'])}</div>"
                    f"<div class='hsub' style='color:#D6DCD6'>{fmt(s.get('sub'))}</div></div>"
                    f"<div style='position:absolute;left:{padL}px;right:{padR}px;bottom:{padB - 34}px;display:flex;justify-content:space-between;align-items:center'>"
                    f"<span style='display:flex;align-items:center;gap:16px'>{seal(64)}<span style='font-size:30px;color:{c['fg']};font-weight:700'>홍책사</span></span>"
                    f"<span style='font-size:28px;color:{c['sub']}'>{'' if short else '넘겨서 보기'}</span></div>")
            return W, H, base + body
        body = (wm + frame +
                f"<div class='pg' style='padding:{padT}px {padR}px {padB}px {padL}px'>"
                f"<div>{chip}</div>"
                f"<div class='mid'>{stat}<div class='hook' style='font-size:{hfs}px'>{fmt(s['hook'])}</div><div class='hsub'>{fmt(s.get('sub'))}</div></div>"
                f"<div style='display:flex;justify-content:space-between;align-items:center'>"
                f"<span style='display:flex;align-items:center;gap:16px'>{seal(64)}<span style='font-size:30px;color:{c['fg']};font-weight:700'>홍책사</span></span>"
                f"<span style='font-size:28px;color:{c['sub']}'>{'' if short else '넘겨서 보기'}</span></div></div>")
        return W, H, base + body
    if typ == "point" and idx == total - 1:
        inner = panel(fmt(s.get("kicker")), fmt(s["title"]), fmt(s.get("body")), fmt(s.get("src")) if s.get("src") else "", True)
    else:
        inner = slide_inner(s, c, short, kick, dark=True, card=card, idx=idx, total=total)
    body = (wm + frame + f"<div class='pg' style='padding:{padT}px {padR}px {padB}px {padL}px'>{top}<div class='mid'>{inner}</div>{foot}</div>")
    return W, H, base + body


# ───────────── 클립비즈 ─────────────
B2B = dict(navy="#0F2A4A", orange="#E8590C", paper="#F3EFE6", ink="#13243A", sub="#4B5B6D", line="#CBD3DD", white="#FFFFFF")
VAR = {
    "navy": dict(bg=B2B["navy"], fg="#FFFFFF", sub="#C6D3E2", stat="#FF8A3D", em="#FF9C57", chipbg="#E8590C", chipfg="#FFFFFF"),
    "orange": dict(bg=B2B["orange"], fg="#FFFFFF", sub="#FFE3D2", stat="#0F2A4A", em="#0F2A4A", chipbg="#0F2A4A", chipfg="#FFFFFF"),
    "paper": dict(bg=B2B["paper"], fg=B2B["ink"], sub=B2B["sub"], stat=B2B["orange"], em=B2B["orange"], chipbg=B2B["navy"], chipfg="#FFFFFF"),
}


def b2b_page(card, s, idx, total, short):
    W, H = (1080, 1920) if short else (1080, 1350)
    padT, padB, padL, padR = (250, 430, 84, 150) if short else (92, 100, 92, 92)
    avail = W - padL - padR
    typ = s["type"]
    brand = card.get("brand", "")
    if typ in ("cover", "cta"):
        v = VAR[s.get("variant", "navy")] if typ == "cover" else VAR["navy"]
        bg = f"<div style='position:absolute;inset:0;background:{v['bg']}'></div>"
        tag = (f"<span style='display:inline-block;background:{v['chipbg']};color:{v['chipfg']};font-size:30px;font-weight:700;padding:10px 26px;border-radius:10px'>"
               f"{fmt(s.get('chip') or card['series'])}</span>")
        brandline = f"<span style='font-size:30px;font-weight:900;color:{v['fg']};letter-spacing:-.5px'>{html.escape(brand)}</span>"
        if typ == "cover":
            hfs = fit(s["hook"], avail, 96)
            stat = ""
            if s.get("stat"):
                sfs = fit(s["stat"], avail, 300)
                stat = (f"<div style='font-weight:900;font-size:{sfs}px;line-height:.95;color:{v['stat']};letter-spacing:-8px;margin-bottom:34px'>"
                        f"{fmt(s['stat'])}</div>")
            if s.get("hero"):
                v = VAR["navy"]
                hfs = fit(s["hook"], avail, 108)
                if s.get("stat"):
                    sfs = fit(s["stat"], avail, 260)
                    stat = (f"<div style='font-weight:900;font-size:{sfs}px;line-height:.95;color:{v['stat']};letter-spacing:-8px;margin-bottom:30px;text-shadow:0 4px 24px rgba(0,0,0,.35)'>"
                            f"{fmt(s['stat'])}</div>")
                ph = (f"<div style='position:absolute;inset:0;background:url({uri(s['hero'])}) center {s.get('pos','45%')}/cover;filter:{'none' if s.get('flat') else 'brightness(%s)' % s.get('dim',.9)}'></div>"
                      f"<div style='position:absolute;inset:0;{'display:none;' if s.get('flat') else ''}background:linear-gradient(to bottom, rgba(15,42,74,.6) 0%, rgba(15,42,74,0) 20%, rgba(15,42,74,.2) 40%, rgba(15,42,74,.92) 63%, {v['bg']} 100%)'></div>")
                tag = (f"<span style='display:inline-block;background:{v['chipbg']};color:{v['chipfg']};font-size:30px;font-weight:700;padding:10px 26px;border-radius:10px'>"
                       f"{fmt(s.get('chip') or card['series'])}</span>")
                brandline = f"<span style='font-size:30px;font-weight:900;color:{v['fg']};letter-spacing:-.5px'>{html.escape(brand)}</span>"
                body = (ph +
                        f"<div style='position:absolute;left:{padL}px;top:{padT}px'>{tag}</div>"
                        f"<div class='cov' style='position:absolute;left:{padL}px;right:{padR}px;bottom:{padB + 60}px'>{stat}"
                        f"<div class='hook b' style='font-size:{hfs}px;color:{v['fg']};text-shadow:0 2px 18px rgba(0,0,0,.3)'>{fmt(s['hook'])}</div>"
                        f"<div class='hsub' style='color:{v['sub']}'>{fmt(s.get('sub'))}</div></div>"
                        f"<div style='position:absolute;left:{padL}px;right:{padR}px;bottom:{padB - 30}px;display:flex;justify-content:space-between'>{brandline}"
                        f"<span style='font-size:28px;color:{v['sub']}'>{'' if short else '넘겨서 보기'}</span></div>")
                return W, H, body, v
            body = (bg + f"<div class='pg' style='padding:{padT}px {padR}px {padB}px {padL}px'><div>{tag}</div>"
                    f"<div class='mid'>{stat}<div class='hook b' style='font-size:{hfs}px;color:{v['fg']}'>{fmt(s['hook'])}</div>"
                    f"<div class='hsub' style='color:{v['sub']}'>{fmt(s.get('sub'))}</div></div>"
                    f"<div style='display:flex;justify-content:space-between;align-items:center'>{brandline}"
                    f"<span style='font-size:28px;color:{v['sub']}'>{'' if short else '넘겨서 보기'}</span></div></div>")
            return W, H, body, v
        # cta
        legal = f"<div style='margin-top:24px;font-size:26px;line-height:1.5;color:{v['sub']}'>{fmt(s.get('legal'))}</div>" if s.get("legal") else ""
        save = f"<div style='margin-top:40px;font-size:36px;font-weight:700;color:{v['fg']}'>{fmt(s.get('save'))}</div>" if s.get("save") else ""
        body = (bg + f"<div class='pg' style='padding:{padT}px {padR}px {padB}px {padL}px'>"
                f"<div style='display:flex;justify-content:space-between;font-size:28px;color:{v['sub']}'><span>{fmt(card['series'])}</span><span>{idx} / {total}</span></div>"
                f"<div class='mid'><div class='ttl b' style='color:{v['fg']}'>{fmt(s['title'])}</div>"
                f"<div class='bdy' style='color:{v['sub']}'>{fmt(s.get('body'))}</div>"
                f"<div style='display:inline-block;align-self:flex-start;margin-top:44px;background:{B2B['orange']};color:#fff;font-size:46px;font-weight:900;padding:18px 44px;border-radius:14px'>{fmt(s['link'])}</div>"
                f"{askbox(s, v['fg'], 'rgba(255,255,255,.10)', 'rgba(255,255,255,.28)')}{save}{legal}<div style='margin-top:26px;font-size:26px;color:{v['sub']}'>문의 070-8098-9342, 카카오톡 채널 클립비즈</div></div>"
                f"<div>{brandline}</div></div>")
        return W, H, body, v
    v = dict(fg=B2B["ink"], sub=B2B["sub"], em=B2B["ink"])
    bg = (f"<div style='position:absolute;inset:0;background:#F7F8FA'></div><div style='position:absolute;inset:0;background:url({DOTS}) 0 0/1080px auto'></div>"
          f"<div style='position:absolute;right:56px;top:{150 if not short else 290}px;font-weight:900;font-size:220px;color:{B2B['navy']};opacity:.06;letter-spacing:-8px'>{idx:02d}</div>")
    top = (f"<div style='display:flex;justify-content:space-between;align-items:center;font-size:28px;color:{B2B['sub']}'>"
           f"<span style='background:{B2B['navy']};color:#fff;font-weight:700;padding:8px 20px;border-radius:8px'>{html.escape(brand)}</span>"
           f"<span style='display:flex;align-items:center;gap:18px'>{prog(idx, total, B2B['orange'], 'rgba(15,42,74,.14)')}<span>{idx} / {total}</span></span></div>")
    kick = (f"<div style='font-size:32px;font-weight:900;color:{B2B['orange']};margin-bottom:22px;letter-spacing:1px'>{fmt(s.get('kicker'))}</div>") if s.get("kicker") else ""
    if typ == "point" and idx == total - 1:
        pb, pn = split_law(s.get("body"))
        src = "; ".join(([s["src"]] if s.get("src") else []) + pn)
        inner = panel(fmt(s.get("kicker")), fmt(s["title"]), fmt(pb), fmt(src), False)
    else:
        inner = slide_inner(s, dict(fg=B2B["ink"], sub=B2B["sub"], gold=B2B["orange"], line=B2B["line"], head=B2B["navy"]), short, kick, dark=False, card=card, idx=idx, total=total)
    foot = f"<div style='font-size:28px;color:{B2B['sub']}'>{card['foot']}</div>"
    body = bg + f"<div class='pg' style='padding:{padT}px {padR}px {padB}px {padL}px'>{top}<div class='mid'>{inner}</div>{foot}</div>"
    return W, H, body, v


def askbox(s, fg, bg, line):
    if not s.get("ask"):
        return ""
    return (f"<div class='ask' style='margin-top:40px;padding:26px 30px;border-radius:22px;background:{bg};border:1.5px solid {line}'>"
            f"<div style='font-size:28px;font-weight:700;opacity:.8;color:{fg}'>댓글로 알려 주세요</div>"
            f"<div style='margin-top:8px;font-size:38px;font-weight:700;line-height:1.4;color:{fg}'>{fmt(s['ask'])}</div></div>")


def slide_inner(s, c, short, kick, dark, card=None, idx=0, total=0):
    typ = s["type"]
    ttl_cls = "ttl" + ("" if dark else " b")
    if typ == "point":
        body, notes = (s.get("body"), []) if dark else split_law(s.get("body"))
        num = s["big"] if "big" in s else bignum(s.get("title"))
        vis = ""
        if num:
            fam = "font-family:\"Noto Serif CJK KR\";" if dark else ""
            vis = (f"<div class='bign' style='{fam}font-weight:900;font-size:{200 if len(num) <= 4 else (170 if len(num) <= 7 else (140 if len(num) <= 10 else 116))}px;line-height:1;"
                   f"color:{c['gold']};letter-spacing:-6px;margin-bottom:34px'>{html.escape(num)}</div>")
        elif idx == 2 and card and card["slides"][0].get("hero"):
            cov = card["slides"][0]
            vis = (f"<div class='band' style='height:{360 if short else 300}px;border-radius:24px;margin-bottom:46px;"
                   f"background:url({uri(cov['hero'])}) center {cov.get('pos','45%')}/cover;filter:brightness(.92) saturate(1.05);"
                   f"box-shadow:0 12px 36px rgba(0,0,0,.25)'></div>")
        foot = (f"<div class='lawnote' style='margin-top:34px;padding-top:20px;border-top:1.5px solid {c['line']};font-size:27px;line-height:1.5;color:{c['sub']}'>근거 {fmt('; '.join(notes))}</div>") if notes else ""
        bh = fmt(body)
        m = re.match(r"(.+?(?:다|요|죠)\.)(\s|<br>)(.+)", bh, flags=re.S)
        if m and len(m.group(1)) <= 70:
            bh = f"<b class='lead'>{m.group(1)}</b>{m.group(2)}{m.group(3)}"
        tcls = ttl_cls + ("" if vis else " nonum")
        return f"{vis}{kick}<div class='{tcls}'>{fmt(s['title'])}</div><div class='bdy'>{bh}</div>{foot}"
    if typ == "table":
        rows = s["rows"]
        n = len(rows)
        fs = 40 if n <= 6 else (33 if n <= 9 else 30)
        pad = 22 if n <= 6 else (13 if n <= 9 else 9)
        cols = s.get("cols")
        colg = "".join(f"<col style='width:{w}%'>" for w in cols) if cols else ""
        if dark:
            th = "".join(f"<th style='text-align:left;font-size:28px;color:{c['gold']};padding:0 12px 14px 0;border-bottom:2px solid {c['gold']}'>{fmt(h)}</th>" for h in s["head"])
        else:
            th = "".join(f"<th style='text-align:left;font-size:28px;color:#fff;background:{c['head']};padding:14px 12px'>{fmt(h)}</th>" for h in s["head"])
        trs = ""
        for i, r in enumerate(rows):
            zebra = "" if dark or i % 2 == 0 else "background:rgba(15,42,74,.05);"
            tds = "".join(
                f"<td style='{zebra}font-size:{fs}px;line-height:1.35;padding:{pad}px 12px;border-bottom:1.5px solid {c['line']};"
                f"{'font-weight:700;' if j == 0 else ''}{('color:' + c['gold'] + ';') if (dark and j == 0) else ''}'>{fmt(x)}</td>"
                for j, x in enumerate(r))
            trs += f"<tr>{tds}</tr>"
        note = f"<div class='note'>{fmt(s.get('note'))}</div>" if s.get("note") else ""
        return (f"{kick}<div class='{ttl_cls}' style='font-size:{58 if n > 6 else 64}px'>{fmt(s['title'])}</div>"
                f"<table style='width:100%;border-collapse:collapse;margin-top:30px'>{colg}<tr>{th}</tr>{trs}</table>{note}")
    if typ == "grid":
        per = s.get("per", 5)
        gbig = s.get("gbig", 58 if per >= 5 else 52)
        gsm = s.get("gsm", 32)
        border = c["line"]
        cells = "".join(
            f"<div style='border:2px solid {border};border-radius:16px;padding:16px 8px;text-align:center;background:{'rgba(217,180,108,.05)' if dark else '#fff'}'>"
            f"<b style='display:block;font-family:\"Noto Serif CJK KR\";font-size:{gbig}px;font-weight:900;color:{c['gold']};line-height:1.1'>{fmt(a)}</b>"
            f"<span style='display:block;margin-top:8px;font-size:{gsm}px;line-height:1.3'>{fmt(b)}</span></div>" for a, b in s["items"])
        note = f"<div class='note'>{fmt(s.get('note'))}</div>" if s.get("note") else ""
        return (f"{kick}<div class='{ttl_cls}' style='font-size:60px'>{fmt(s['title'])}</div>"
                f"<div style='display:grid;grid-template-columns:repeat({per},1fr);gap:14px;margin-top:32px'>{cells}</div>{note}")
    if typ == "list":
        lis = "".join(
            f"<div style='display:flex;gap:26px;padding:24px 0;border-bottom:1.5px solid {c['line']}'>"
            f"<div style='font-family:\"Noto Serif CJK KR\";font-size:54px;font-weight:900;color:{c['gold']};min-width:56px;line-height:1.05'>{i}</div>"
            f"<div><div style='font-size:42px;font-weight:700;line-height:1.35'>{fmt(h)}</div>"
            f"<div style='margin-top:8px;font-size:33px;line-height:1.5;opacity:.78'>{fmt(d)}</div></div></div>"
            for i, (h, d) in enumerate(s["items"], 1))
        return f"{kick}<div class='{ttl_cls}' style='font-size:60px'>{fmt(s['title'])}</div><div style='margin-top:14px'>{lis}</div>"
    if typ == "cta":
        legal = f"<div style='margin-top:22px;font-size:26px;line-height:1.5;opacity:.75'>{fmt(s.get('legal'))}</div>" if s.get("legal") else ""
        save = f"<div style='margin-top:38px;font-size:36px;line-height:1.5;font-weight:700'>{fmt(s.get('save'))}</div>" if s.get("save") else ""
        return (f"<div class='{ttl_cls}'>{fmt(s['title'])}</div><div class='bdy'>{fmt(s.get('body'))}</div>"
                f"<div style='margin-top:44px'><span style='display:inline-block;background:#C23B2A;color:#FFF4EC;font-size:44px;font-weight:700;padding:18px 42px;border-radius:999px'>{fmt(s['link'])}</span></div>"
                f"{askbox(s, c['fg'], 'rgba(217,180,108,.08)', 'rgba(217,180,108,.4)')}{save}{legal}")
    raise ValueError(typ)


def css(theme, short):
    if theme == "hcs":
        fg, sub, em, head = HCS["fg"], HCS["sub"], HCS["gold"], "'Noto Serif CJK KR'"
        emcss = f"em{{font-style:normal;color:{em}}}"
    else:
        fg, sub, em, head = B2B["ink"], B2B["sub"], B2B["orange"], "'Noto Sans CJK KR'"
        emcss = ("em{font-style:normal;background:linear-gradient(transparent 58%, rgba(232,89,12,.32) 58%);padding:0 4px}"
                 ".v-dark em{background:none;color:inherit}")
    return f"""
    *{{margin:0;padding:0;box-sizing:border-box}}
    body{{position:relative;overflow:hidden;font-family:'Noto Sans CJK KR';color:{fg};word-break:keep-all}}
    .pg{{position:absolute;inset:0;display:flex;flex-direction:column}}
    .mid{{flex:1;display:flex;flex-direction:column;justify-content:center}}
    .hook{{font-family:{head};font-weight:900;line-height:1.2;letter-spacing:-3px;color:{fg}}}
    .hook.b{{font-family:'Noto Sans CJK KR'}}
    .hsub{{margin-top:36px;font-size:40px;line-height:1.5;color:{sub};font-weight:500}}
    .ttl{{font-family:{head};font-size:70px;line-height:1.24;font-weight:900;letter-spacing:-1.5px}}
    .ttl.b{{font-family:'Noto Sans CJK KR'}}
    .bdy{{margin-top:38px;font-size:40px;line-height:1.6;color:{sub}}}
    .note{{margin-top:24px;font-size:29px;line-height:1.5;color:{sub}}}
    {emcss}
    {'.ttl{font-size:90px;line-height:1.22}.bdy{font-size:48px;line-height:1.6;color:#D3D9D3}' if theme == 'hcs' else '.ttl{font-size:84px;line-height:1.24}.bdy{font-size:46px;line-height:1.6;color:#33465C}'}
    .ttl.nonum{{font-size:{98 if theme == 'hcs' else 90}px}} .bdy b.lead{{font-weight:700;color:{fg}}}
    body.tight .ttl{{font-size:76px}} body.tight .bdy{{font-size:42px}} body.tight .bign{{font-size:150px !important}} body.tight .band{{height:220px !important}}
    body.tighter .ttl{{font-size:68px}} body.tighter .bdy{{font-size:39px}} body.tighter .bign, body.tighter .band{{display:none}} body.tighter .ask{{margin-top:26px !important;padding:18px 24px !important}}
    """


def render_one(card, s, idx, total, short):
    if card["theme"] == "hcs":
        W, H, body = hcs_page(card, s, idx, total, short)
        extra = ""
    else:
        W, H, body, v = b2b_page(card, s, idx, total, short)
        extra = ""
        if s["type"] in ("cover", "cta"):
            # 표지와 마무리 색 바탕에서는 강조색을 글자색으로
            extra = f"em{{background:none !important;color:{v.get('em', '#FF9C57')}}}"
            if s["type"] == "cover" and s.get("hero"):
                extra = ".cov em{background:#E8590C !important;color:#FFFFFF !important;display:inline-block;line-height:1.14;padding:0 .08em;border-radius:8px;text-shadow:none}.cov .hook{line-height:1.28}"
    if card["theme"] == "hcs" and s["type"] == "cover" and s.get("hero"):
        extra = ".cov em{background:#D9B46C;color:#121A17;display:inline-block;line-height:1.14;padding:0 .08em;border-radius:8px;text-shadow:none}.cov .hook{line-height:1.28}"
    return W, H, (f"<!doctype html><html><head><meta charset='utf-8'><style>{css(card['theme'], short)}{extra}"
                  f"body{{width:{W}px;height:{H}px}}</style></head><body>{body}</body></html>")


def main():
    global HANJI, DOTS
    HANJI = uri(TEX / "hanji.png")
    DOTS = uri(TEX / "dots.png")
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out = Path(sys.argv[2])
    short = "--short" in sys.argv
    only = [a for a in sys.argv[3:] if not a.startswith("--")]
    tag = next((a.split("=", 1)[1] for a in sys.argv[3:] if a.startswith("--tag=")), "v8")
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for sh in (([True] if "--shortonly" in sys.argv else [False, True]) if short else [False]):
            W, H = (1080, 1920) if sh else (1080, 1350)
            pg = b.new_page(viewport={"width": W, "height": H})
            for cid, card in spec.items():
                if only and cid not in only:
                    continue
                n = len(card["slides"])
                for i, s in enumerate(card["slides"], 1):
                    _, _, doc = render_one(card, s, i, n, sh)
                    pg.set_content(doc)
                    pg.wait_for_timeout(250 if s.get("hero") else 120)
                    js = ("() => {let m=0; document.querySelectorAll('.mid').forEach(e=>{m=Math.max(m,e.scrollHeight-e.clientHeight); const r=e.getBoundingClientRect();"
                          "[...e.children].forEach(c=>{const q=c.getBoundingClientRect(); m=Math.max(m,r.top-q.top,q.bottom-r.bottom)})});"
                          "document.querySelectorAll('.pg').forEach(e=>{m=Math.max(m,e.scrollHeight-e.clientHeight)}); return Math.ceil(m)}")
                    over = pg.evaluate(js)
                    for cls in ("tight", "tighter"):
                        if over <= 2 or s["type"] == "cover":
                            break
                        pg.evaluate(f"() => document.body.classList.add('{cls}')")
                        pg.wait_for_timeout(60)
                        over = pg.evaluate(js)
                        print(f"줄임 {cid} {i} {'s' if sh else ''} {cls} {over}px", file=sys.stderr)
                    if over > 2:
                        print(f"넘침 {cid} {i} {'s' if sh else ''} {over}px", file=sys.stderr)
                    pg.screenshot(path=str(out / f"{cid}_{tag}_{'s' if sh else ''}{i}.png"))
            pg.close()
        b.close()


if __name__ == "__main__":
    main()
