"""정보형 캐러셀 렌더러(표지, 요점, 표, 목록, 마무리). 4:5 카드와 9:16 쇼츠 화면을 같은 글로 만든다.

사용법: python3 tools/render_info.py spec.json 출력폴더 [--short]
spec.json: {"ID": {"theme": "hcs"|"b2b", "series": "사주 상식", "foot": "홍책사 hongchaksa.kr", "slides": [...]}}
장 종류(type)
  cover : chip, hook, sub          큰 글씨 표지(썸네일)
  point : kicker, title, body      한 장에 요점 하나
  table : kicker, title, head, rows, note, cols(선택, 열 너비 비율)
  grid  : kicker, title, items[[큰 글자, 작은 글자]], note, per(한 줄 칸 수)
  list  : kicker, title, items[[머리, 설명]]
  cta   : title, body, link, save, legal
글 안의 **굵게** 는 강조색으로 바뀐다.
출력: <ID>_<번호>.png(1080x1350), --short 이면 <ID>_s<번호>.png(1080x1920)도 만든다. manifest.json 갱신.
"""
import html
import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

THEMES = {
    # 홍책사: 먹색 바탕, 강조는 금빛(직언 자막과 같은 색), 띠와 칩은 붉은색
    "hcs": dict(cbg="#16201C", bg="#16201C", fg="#F2EFE6", sub="#AEB8B2", em="#D8B26E", acc="#B5342A",
                line="#3A4A43", chipfg="#F2EFE6", cfg="#F2EFE6", csub="#AEB8B2", cem="#D8B26E",
                head="'Noto Serif CJK KR'", text="'Noto Sans CJK KR'"),
    # 클립비즈 계정(안심클립, 하이클립, 클립마켓): 표지와 마무리는 남색, 본문 장은 밝은 바탕
    "b2b": dict(cbg="#17395E", bg="#F4F6F9", fg="#14283F", sub="#4A5B6E", em="#C9500B", acc="#E8590C",
                line="#CBD4DE", chipfg="#FFFFFF", cfg="#FFFFFF", csub="#C9D6E3", cem="#FF9A52",
                head="'Noto Sans CJK KR'", text="'Noto Sans CJK KR'"),
}


def fmt(s):
    s = html.escape(s or "")
    s = re.sub(r"\*\*(.+?)\*\*", r"<em>\1</em>", s)
    return s.replace("\n", "<br>")


def text_em(line):
    """한 줄의 너비를 글자 크기 배수로 어림한다(한글 1, 숫자와 영문 0.58, 띄어쓰기와 쉼표 0.3)."""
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


def css(t, W, H, short):
    # 쇼츠는 위 260px, 아래 420px, 오른쪽 150px을 비운다(재생 화면 단추와 제목 자리)
    if short:
        pad = "padding:250px 150px 430px 84px;"
    else:
        pad = "padding:92px 92px 96px 92px;"
    return f"""
    *{{margin:0;padding:0;box-sizing:border-box}}
    body{{width:{W}px;height:{H}px;overflow:hidden;font-family:{t['text']};word-break:keep-all}}
    .pg{{position:absolute;inset:0;{pad}display:flex;flex-direction:column}}
    em{{font-style:normal;color:var(--em)}}
    .top{{display:flex;justify-content:space-between;align-items:center;font-size:30px;font-weight:500;color:var(--sub)}}
    .chip{{display:inline-block;border:2px solid var(--acc);color:var(--fg);padding:8px 22px;border-radius:999px;font-size:30px;font-weight:700}}
    .mid{{flex:1;display:flex;flex-direction:column;justify-content:center}}
    .kick{{font-size:32px;font-weight:700;color:var(--acc);letter-spacing:1px;margin-bottom:22px}}
    .ttl{{font-family:{t['head']};font-size:70px;line-height:1.28;font-weight:900;letter-spacing:-1.5px;color:var(--fg)}}
    .bdy{{margin-top:40px;font-size:40px;line-height:1.6;color:var(--sub);font-weight:400}}
    .hook{{font-family:{t['head']};font-size:var(--hfs);line-height:1.22;font-weight:900;letter-spacing:-3px;color:var(--fg)}}
    .hsub{{margin-top:44px;font-size:42px;line-height:1.5;color:var(--sub);font-weight:500}}
    .cue{{font-size:30px;color:var(--sub);font-weight:500}}
    .foot{{display:flex;justify-content:space-between;align-items:flex-end;font-size:30px;color:var(--sub);font-weight:500}}
    .foot b{{color:var(--fg);font-weight:700}}
    table{{width:100%;border-collapse:collapse;margin-top:34px}}
    th{{text-align:left;font-size:30px;font-weight:700;color:var(--sub);padding:0 14px 14px 0;border-bottom:3px solid var(--fg)}}
    td{{font-size:var(--tdfs);line-height:1.38;padding:var(--tdpad) 14px var(--tdpad) 0;border-bottom:1.5px solid var(--line);color:var(--fg);vertical-align:top}}
    td.k{{font-weight:700}}
    .note{{margin-top:26px;font-size:30px;line-height:1.5;color:var(--sub)}}
    .grid{{display:grid;grid-template-columns:repeat(var(--per),1fr);gap:16px;margin-top:36px}}
    .cell{{border:2px solid var(--line);border-radius:18px;padding:18px 10px;text-align:center}}
    .cell b{{display:block;font-family:{t['head']};font-size:var(--gbig);font-weight:900;color:var(--em);line-height:1.1}}
    .cell span{{display:block;margin-top:8px;font-size:var(--gsm);color:var(--fg);font-weight:500;line-height:1.3}}
    .li{{display:flex;gap:26px;padding:26px 0;border-bottom:1.5px solid var(--line)}}
    .li .n{{font-family:{t['head']};font-size:52px;font-weight:900;color:var(--em);min-width:56px;line-height:1.1}}
    .li .h{{font-size:42px;font-weight:700;color:var(--fg);line-height:1.35}}
    .li .d{{margin-top:8px;font-size:34px;color:var(--sub);line-height:1.5}}
    .link{{display:inline-block;margin-top:46px;background:var(--acc);color:#fff;font-size:44px;font-weight:700;padding:18px 40px;border-radius:999px;align-self:flex-start}}
    .save{{margin-top:40px;font-size:36px;line-height:1.5;color:var(--fg);font-weight:700}}
    .legal{{margin-top:22px;font-size:27px;line-height:1.5;color:var(--sub)}}
    """


def vars_for(t, cover_like):
    if cover_like:
        return f"--fg:{t['cfg']};--sub:{t['csub']};--em:{t['cem']};--acc:{t['acc']};--line:{t['line']};background:{t['cbg']};"
    return f"--fg:{t['fg']};--sub:{t['sub']};--em:{t['em']};--acc:{t['acc']};--line:{t['line']};background:{t['bg']};"


def page(card, s, idx, total, short):
    t = THEMES[card["theme"]]
    W, H = (1080, 1920) if short else (1080, 1350)
    typ = s["type"]
    cover_like = typ in ("cover", "cta") or card["theme"] == "hcs"
    count = f"{idx}/{total}"
    top = f"<div class='top'><span>{fmt(card['series'])}</span><span>{count}</span></div>"
    foot = f"<div class='foot'><span>{card['foot']}</span><span></span></div>"
    kick = f"<div class='kick'>{fmt(s.get('kicker'))}</div>" if s.get("kicker") else ""
    if typ == "cover":
        avail = 846 if short else 896
        hfs = min(104, int(avail / max(text_em(ln) for ln in s["hook"].split("\n"))))
        body = (f"<div class='top'><span class='chip'>{fmt(s['chip'])}</span><span></span></div>"
                f"<div class='mid'><div class='hook' style='--hfs:{hfs}px'>{fmt(s['hook'])}</div>"
                f"<div class='hsub'>{fmt(s.get('sub'))}</div></div>"
                f"<div class='foot'><span>{card['foot']}</span><span class='cue'>{'' if short else '넘겨서 보기'}</span></div>")
    elif typ == "point":
        body = (top + f"<div class='mid'>{kick}<div class='ttl'>{fmt(s['title'])}</div>"
                f"<div class='bdy'>{fmt(s.get('body'))}</div></div>" + foot)
    elif typ == "table":
        rows = s["rows"]
        n = len(rows)
        fs = 40 if n <= 6 else (34 if n <= 9 else 31)
        pad = 22 if n <= 6 else (14 if n <= 9 else 10)
        if short and n > 9:
            fs, pad = 32, 13
        cols = s.get("cols")
        colg = "".join(f"<col style='width:{c}%'>" for c in cols) if cols else ""
        head = ("<tr>" + "".join(f"<th>{fmt(h)}</th>" for h in s["head"]) + "</tr>") if s.get("head") else ""
        trs = "".join("<tr>" + "".join(f"<td class='{'k' if j == 0 else ''}'>{fmt(c)}</td>" for j, c in enumerate(r)) + "</tr>"
                      for r in rows)
        note = f"<div class='note'>{fmt(s.get('note'))}</div>" if s.get("note") else ""
        tsz = 58 if n > 6 else 64
        body = (top + f"<div class='mid' style='--tdfs:{fs}px;--tdpad:{pad}px'>{kick}<div class='ttl' style='font-size:{tsz}px'>{fmt(s['title'])}</div>"
                f"<table>{colg}{head}{trs}</table>{note}</div>" + foot)
    elif typ == "grid":
        items = s["items"]
        per = s.get("per", 5)
        gbig = s.get("gbig", 58 if per >= 5 else 52)
        gsm = s.get("gsm", 32)
        cells = "".join(f"<div class='cell'><b>{fmt(a)}</b><span>{fmt(b)}</span></div>" for a, b in items)
        note = f"<div class='note'>{fmt(s.get('note'))}</div>" if s.get("note") else ""
        body = (top + f"<div class='mid' style='--per:{per};--gbig:{gbig}px;--gsm:{gsm}px'>{kick}<div class='ttl' style='font-size:62px'>{fmt(s['title'])}</div>"
                f"<div class='grid'>{cells}</div>{note}</div>" + foot)
    elif typ == "list":
        lis = "".join(f"<div class='li'><div class='n'>{i}</div><div><div class='h'>{fmt(h)}</div>"
                      f"<div class='d'>{fmt(d)}</div></div></div>" for i, (h, d) in enumerate(s["items"], 1))
        body = (top + f"<div class='mid'>{kick}<div class='ttl' style='font-size:62px'>{fmt(s['title'])}</div>"
                f"<div style='margin-top:20px'>{lis}</div></div>" + foot)
    elif typ == "cta":
        legal = f"<div class='legal'>{fmt(s.get('legal'))}</div>" if s.get("legal") else ""
        save = f"<div class='save'>{fmt(s.get('save'))}</div>" if s.get("save") else ""
        body = (top + f"<div class='mid'><div class='ttl'>{fmt(s['title'])}</div>"
                f"<div class='bdy'>{fmt(s.get('body'))}</div><div class='link'>{fmt(s['link'])}</div>{save}{legal}</div>"
                + foot)
    else:
        raise ValueError(typ)
    return (f"<!doctype html><html><head><meta charset='utf-8'><style>{css(t, W, H, short)}</style></head>"
            f"<body style='{vars_for(t, cover_like)}'><div class='pg'>{body}</div></body></html>")


def main():
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out = Path(sys.argv[2])
    short = "--short" in sys.argv
    out.mkdir(parents=True, exist_ok=True)
    mf = out / "manifest.json"
    manifest = json.loads(mf.read_text(encoding="utf-8")) if mf.exists() else {}
    only = [a for a in sys.argv[3:] if not a.startswith("--")]
    with sync_playwright() as p:
        b = p.chromium.launch()
        for sh in ([False, True] if short else [False]):
            W, H = (1080, 1920) if sh else (1080, 1350)
            pg = b.new_page(viewport={"width": W, "height": H})
            for cid, card in spec.items():
                if only and cid not in only:
                    continue
                files = []
                n = len(card["slides"])
                for i, s in enumerate(card["slides"], 1):
                    pg.set_content(page(card, s, i, n, sh))
                    pg.wait_for_timeout(120)
                    # 넘침 검사: 본문이 화면 밖으로 나가면 알린다
                    over = pg.evaluate("() => {const m=document.querySelector('.mid'); return m ? m.scrollHeight - m.clientHeight : 0}")
                    if over > 2:
                        print(f"넘침 {cid} {i} {'s' if sh else ''} {over}px", file=sys.stderr)
                    f = out / f"{cid}_{'s' if sh else ''}{i}.png"
                    pg.screenshot(path=str(f))
                    files.append(f.name)
                manifest[cid + ("_short" if sh else "")] = files
            pg.close()
        b.close()
    mf.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
