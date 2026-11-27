#!/usr/bin/env python3
"""하이퍼프레임 디자인(원본 영상 기준) + 우리 목소리 + Pixabay 사진
1) HeyGen 하이퍼프레임 클라우드 렌더용 번들 zip (진짜 GSAP)
2) 로컬 미리보기 영상 (mini_gsap.js 로 같은 HTML을 프레임별로 찍음)
사용: python3 hf2.py episode.json 소스폴더 출력폴더 [--preview]
"""
import html as H
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTCollection

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import diagrams  # noqa: E402
import looks  # noqa: E402
PLAN_FOR_PREVIEW = []
FPS = 30
PAD_IN, PAD_OUT = 0.08, 0.16
FONT_DIR = Path("/usr/share/fonts/opentype/noto")
WEIGHTS = {900: "NotoSansCJK-Black.ttc", 700: "NotoSansCJK-Bold.ttc", 500: "NotoSansCJK-Medium.ttc"}

# 굵은 선 아이콘 (원본 영상의 아이콘 스타일)
SW = 'fill="none" stroke="currentColor" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"'
ICONS = {
    "money": f'<svg viewBox="0 0 120 80"><rect x="6" y="8" width="108" height="64" rx="8" {SW}/><path d="M6 24a16 16 0 0 0 16-16M98 8a16 16 0 0 0 16 16M114 56a16 16 0 0 0-16 16M22 72A16 16 0 0 0 6 56" {SW}/><circle cx="60" cy="40" r="18" {SW}/><path d="M50 32l4 16 6-12 6 12 4-16M48 38h24" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "coffee": f'<svg viewBox="0 0 100 100"><path d="M18 44h52v18a22 22 0 0 1-22 22h-8a22 22 0 0 1-22-22z" {SW}/><path d="M70 50h6a10 10 0 0 1 0 20h-8" {SW}/><path d="M10 92h68" {SW}/><path d="M32 12c-4 6 4 10 0 18M46 12c-4 6 4 10 0 18M60 12c-4 6 4 10 0 18" {SW}/></svg>',
    "store": f'<svg viewBox="0 0 100 100"><path d="M10 40l8-26h64l8 26" {SW}/><path d="M10 40c0 8 7 12 13 12s13-4 13-12c0 8 7 12 14 12s14-4 14-12c0 8 7 12 13 12s13-4 13-12z" {SW}/><path d="M16 52v38h68V52M40 90V68h20v22" {SW}/></svg>',
    "factory": f'<svg viewBox="0 0 100 100"><path d="M8 90V50l22 12V50l22 12V36h10V20h8v16h8V20h8v70z" {SW}/><path d="M6 90h88M60 74h4M72 74h4M84 74h4M20 74h10" {SW}/><path d="M64 12c4-4 8 2 12-2M78 12c4-4 8 2 12-2" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round"/></svg>',
    "office": f'<svg viewBox="0 0 100 100"><path d="M14 92V10h44v82M58 34h28v58M8 92h86" {SW}/><path d="M26 24h6M40 24h6M26 40h6M40 40h6M26 56h6M40 56h6M68 50h8M68 64h8M68 78h8M30 92V74h12v18" {SW}/></svg>',
    "calendar": f'<svg viewBox="0 0 100 100"><rect x="10" y="18" width="80" height="72" rx="10" {SW}/><path d="M10 40h80M32 8v18M68 8v18M30 58h8M48 58h8M66 58h8M30 74h8M48 74h8" {SW}/></svg>',
    "chart": f'<svg viewBox="0 0 100 100"><path d="M10 90h82M22 90V56M44 90V36M66 90V48M88 90V18" {SW}/></svg>',
    "phone": f'<svg viewBox="0 0 100 100"><rect x="26" y="6" width="48" height="88" rx="10" {SW}/><path d="M44 80h12" {SW}/></svg>',
    "home": f'<svg viewBox="0 0 100 100"><path d="M10 48L50 12l40 36M20 40v50h60V40M42 90V64h16v26" {SW}/></svg>',
    "people": f'<svg viewBox="0 0 100 100"><circle cx="36" cy="32" r="14" {SW}/><circle cx="70" cy="38" r="11" {SW}/><path d="M10 88c0-16 12-28 26-28s26 12 26 28M60 64c14 0 28 8 30 24" {SW}/></svg>',
    # 테니스 아이콘
    "racket": f'<svg viewBox="0 0 100 100"><ellipse cx="40" cy="36" rx="26" ry="30" transform="rotate(-35 40 36)" {SW}/><path d="M58 60l30 30M26 22l28 28M20 38l26 26M36 14l22 22" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"/><path d="M58 60l30 30" {SW}/></svg>',
    "ball": f'<svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="40" {SW}/><path d="M22 22c14 14 14 42 0 56M78 22c-14 14-14 42 0 56" {SW}/></svg>',
    "court": f'<svg viewBox="0 0 100 100"><rect x="18" y="6" width="64" height="88" {SW}/><path d="M28 6v88M72 6v88M28 28h44M28 72h44M50 28v44M10 50h80" {SW}/></svg>',
    "shoe": f'<svg viewBox="0 0 100 100"><path d="M8 70V40h18l8 10 20 6 26 6c8 2 12 6 12 12v4H8z" {SW}/><path d="M8 82h84M36 52l-4 8M46 55l-4 8" {SW}/></svg>',
    "target": f'<svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="40" {SW}/><circle cx="50" cy="50" r="24" {SW}/><circle cx="50" cy="50" r="8" {SW}/></svg>',
    "timer": f'<svg viewBox="0 0 100 100"><circle cx="50" cy="56" r="36" {SW}/><path d="M40 8h20M50 8v12M50 56V34M78 26l6-6" {SW}/></svg>',
    "check": f'<svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="40" {SW}/><path d="M32 52l12 12 24-28" {SW}/></svg>',
    "warn": f'<svg viewBox="0 0 100 100"><path d="M50 10l42 78H8z" {SW}/><path d="M50 40v22M50 74v2" {SW}/></svg>',
    # 참여 유도 아이콘
    "like": f'<svg viewBox="0 0 100 100"><path d="M50 86S12 62 12 36a20 20 0 0 1 38-9 20 20 0 0 1 38 9c0 26-38 50-38 50z" {SW}/></svg>',
    "comment": f'<svg viewBox="0 0 100 100"><path d="M14 20h72v48H44L26 84V68H14z" {SW}/><path d="M30 38h40M30 52h26" {SW}/></svg>',
    "save": f'<svg viewBox="0 0 100 100"><path d="M24 10h52v80L50 72 24 90z" {SW}/></svg>',
    "follow": f'<svg viewBox="0 0 100 100"><circle cx="40" cy="34" r="16" {SW}/><path d="M10 88c0-18 13-30 30-30s30 12 30 30M78 30v28M64 44h28" {SW}/></svg>',
    "share": f'<svg viewBox="0 0 100 100"><path d="M86 14L44 56M86 14L60 88 44 56 12 40z" {SW}/></svg>',
}

# 시리즈별 색 테마 (episode.json 의 "theme")
THEMES = {
    "tennis": """
:root{--bg:#0E1A2B;--ink:#F5F7FA;--accent:#D7F24A;--warm:#FF6B5B;--muted:#9AAAC0;--line:#1F3350}
.tag{background:var(--accent);color:#0E1A2B}
.brand i{background:var(--accent)}
.mark{color:var(--accent);background:linear-gradient(rgba(215,242,74,.2),rgba(215,242,74,.2)) no-repeat 0 88%/0% 34%}
.chip{background:transparent}
.pill,.card .n{color:#0E1A2B}
.card{background:#16283F;box-shadow:none}
.col .b{background:#2C4260}.col.on .b{background:var(--accent)}
.photo,.clipwin{background:#16283F;box-shadow:0 30px 60px rgba(0,0,0,.45)}
.cap div{background:#fff;color:#0E1A2B;border-color:#0E1A2B;box-shadow:12px 12px 0 var(--accent)}
.scene{background:var(--bg) radial-gradient(1200px 900px at 50% 38%,#16304D,transparent)}
""",
}


def run(args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)


def probe(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True).stdout.strip())


def esc(s):
    return H.escape(str(s), quote=False)


def plain(s):
    return re.sub(r"<[^>]+>", "", str(s))


def subset_fonts(text, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    chars = set(text) | set("0123456789,.%▲▼()·:/-+원년월일 ●VS")
    faces = []
    for w, fn in WEIGHTS.items():
        col = TTCollection(str(FONT_DIR / fn))
        font = next(f for f in col.fonts if "KR" in f["name"].getDebugName(1))
        opt = Options()
        opt.flavor = "woff"
        opt.layout_features = ["*"]
        sub = Subsetter(options=opt)
        sub.populate(text="".join(chars))
        sub.subset(font)
        font.flavor = "woff"
        font.save(str(out_dir / f"kr-{w}.woff"))
        faces.append(f'@font-face{{font-family:"KR";font-weight:{w};font-style:normal;font-display:block;src:url("fonts/kr-{w}.woff") format("woff");}}')
    return "\n".join(faces)


CSS = """
:root{--bg:#F4F6FB;--ink:#111827;--accent:#2F6BFF;--warm:#F2552C;--muted:#6B7280;--line:#E5E7EB}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:var(--bg);color:var(--ink);font-family:"KR",sans-serif;-webkit-font-smoothing:antialiased}
.scene{position:absolute;top:0;left:0;width:1080px;height:1920px;overflow:hidden;background:var(--bg)}
.scene-content{position:absolute;inset:0}
.hdr{position:absolute;left:60px;right:60px;top:70px;display:flex;justify-content:space-between;align-items:center;z-index:6}
.tag{background:var(--ink);color:#fff;font-size:30px;font-weight:700;padding:12px 28px;border-radius:999px}
.brand{font-size:32px;font-weight:900;color:var(--accent)}.brand i{display:inline-block;width:22px;height:22px;border-radius:50%;background:var(--ink);margin-right:10px;vertical-align:-1px}
.src{position:absolute;left:60px;bottom:60px;font-size:26px;color:var(--muted);font-weight:500;z-index:6}
.stack{position:absolute;left:70px;right:70px;top:0;bottom:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding-bottom:180px}
.stack.top{justify-content:flex-start;padding-top:330px}
.m{display:block;overflow:hidden;padding:0 .05em .1em}.m>span{display:inline-block}
.t1{font-size:120px;line-height:1.15;font-weight:900;letter-spacing:-3px;word-break:keep-all}
.t2{font-size:88px;line-height:1.2;font-weight:900;letter-spacing:-2px;word-break:keep-all}
.t3{font-size:74px;line-height:1.22;font-weight:900;letter-spacing:-2px;word-break:keep-all}
.blue{color:var(--accent)}
.mark{background:linear-gradient(rgba(47,107,255,.28),rgba(47,107,255,.28)) no-repeat 0 88%/0% 34%;padding:0 .08em}
.chip{display:inline-block;margin-top:56px;border:4px solid var(--accent);color:var(--accent);font-size:42px;font-weight:700;padding:16px 44px;border-radius:999px;background:#fff}
.pill{display:inline-block;margin-top:64px;background:var(--accent);color:#fff;font-size:42px;font-weight:700;padding:18px 48px;border-radius:999px}
.photo{margin-top:70px;width:900px;height:560px;border-radius:36px;overflow:hidden;box-shadow:0 30px 60px rgba(17,24,39,.16);position:relative}
.photo.tall{width:900px;height:1000px;margin-top:50px}
.photo img{width:100%;height:100%;object-fit:cover;display:block;transform-origin:50% 50%}
.credit{position:absolute;right:16px;bottom:12px;font-size:20px;color:rgba(255,255,255,.9);text-shadow:0 1px 4px rgba(0,0,0,.6)}
.big{font-size:250px;line-height:1;font-weight:900;letter-spacing:-6px;font-variant-numeric:tabular-nums;white-space:nowrap;display:flex;align-items:baseline;justify-content:center}
.big small{font-size:64px;font-weight:700;letter-spacing:-1px;margin-left:14px}
.big.mid{font-size:150px;letter-spacing:-4px}.big.mid small{font-size:150px;color:var(--accent);margin-left:0;font-weight:900}
.delta{display:inline-block;margin-top:44px;background:var(--warm);color:#fff;font-size:50px;font-weight:900;padding:14px 40px;border-radius:999px}
.bars{margin-top:90px;display:flex;gap:90px;align-items:flex-end;height:560px}
.col{display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%}
.col .v{font-size:56px;font-weight:900;color:#6B7280;margin-bottom:6px;letter-spacing:-1px}
.col.on .v{color:var(--accent)}
.col .b{width:230px;border-radius:14px 14px 0 0;background:#C9CDD8;transform-origin:50% 100%}
.col.on .b{background:var(--accent)}
.col .l{margin-top:26px;font-size:40px;font-weight:900}
.note{margin-top:56px;font-size:38px;color:var(--muted);font-weight:500}
.label{font-size:84px;font-weight:900;letter-spacing:-2px;margin-top:70px}
.icon{color:var(--ink)}
.icon svg{width:100%;height:100%}
.ico-hero{width:300px;height:200px}
.grid4{margin-top:110px;display:grid;grid-template-columns:300px 300px;gap:110px 170px}
.grid4 .icon{width:300px;height:300px}
.desc{margin-top:56px;font-size:40px;color:var(--muted);font-weight:500;line-height:1.5}
.lhead{align-self:flex-start;text-align:left}
.lhead .t3{font-size:96px}
.uline{width:180px;height:14px;border-radius:7px;background:var(--accent);margin-top:22px;transform-origin:left center}
.cards{align-self:stretch;margin-top:90px;text-align:left}
.card{display:flex;align-items:center;gap:44px;background:#fff;border-radius:26px;padding:52px 50px;margin-top:40px;box-shadow:0 14px 34px rgba(17,24,39,.08)}
.card .n{flex:none;width:110px;height:110px;border-radius:50%;background:var(--accent);color:#fff;font-size:56px;font-weight:900;display:flex;align-items:center;justify-content:center}
.card .ct{font-size:56px;font-weight:900;letter-spacing:-1.5px;line-height:1.25}
.card .ct span{display:block;font-size:36px;font-weight:500;color:var(--muted);margin-top:10px;letter-spacing:0}
.clipwrap{position:absolute;left:0;right:0;top:300px;display:flex;flex-direction:column;align-items:center;text-align:center}
.clipwin{margin-top:50px;width:1000px;height:760px;border-radius:28px;background:#111827;box-shadow:0 30px 60px rgba(17,24,39,.22)}
.clipcredit{margin-top:22px;font-size:26px;color:var(--muted);font-weight:500}
.badge{display:inline-block;background:var(--warm);color:#fff;font-size:30px;font-weight:900;padding:8px 22px;border-radius:12px;margin-bottom:26px}
.dgwrap{padding-top:300px}
.dgbox{margin-top:40px;width:920px;height:939px}.dgbox svg{width:920px;height:939px}
.dgnote{margin-top:10px;font-size:32px}
.cap{position:absolute;left:0;right:0;bottom:150px;display:flex;justify-content:center;z-index:8;pointer-events:none}
.cap div{position:absolute;bottom:0;background:#fff;border:5px solid var(--ink);box-shadow:12px 12px 0 var(--accent);color:var(--ink);
  font-size:54px;font-weight:900;line-height:1.3;letter-spacing:-1px;padding:16px 40px;text-align:center;max-width:900px;white-space:nowrap}
"""


def fit_px(text, base, width=940):
    """가장 긴 줄이 화면 폭에 들어가도록 글자 크기를 줄인다 (한글 1자 ≈ 1em, 공백·숫자 ≈ 0.55em)"""
    n = max(sum(1.0 if ord(ch) > 0x2E80 else 0.58 for ch in plain(ln)) for ln in str(text).split("<br>"))
    return int(min(base, width / max(n, 1) * 1.04))


ACT_LABEL = {"like": "좋아요", "comment": "댓글", "save": "저장", "follow": "팔로우", "share": "공유"}

CSS_HOOK = """
.hkbg{position:absolute;inset:0;background:repeating-linear-gradient(-45deg,color-mix(in srgb,var(--accent) 9%,transparent) 0 46px,transparent 46px 92px)}
.hk{font-size:128px;line-height:1.18;font-weight:900;letter-spacing:-4px;word-break:keep-all}
.hk .blue{color:#fff;background:var(--accent);padding:0 .14em;border-radius:.14em}
.hk .mark{background-size:100% 34%}
.hk-tag{display:inline-block;margin-bottom:50px;background:var(--ink);color:var(--bg);font-size:44px;font-weight:900;padding:12px 34px;border-radius:14px}
.cta{margin-top:60px;display:flex;flex-direction:column;align-items:center}
.cta-q{display:flex;align-items:center;gap:20px;background:var(--card,#fff);border:4px solid var(--accent);border-radius:30px;padding:24px 40px;font-size:50px;font-weight:900;letter-spacing:-1px;color:var(--ink);white-space:nowrap}
.cq-ico{width:64px;height:64px;color:var(--accent);flex:none}.cq-ico svg{width:100%;height:100%}
.acts{margin-top:44px;display:flex;gap:56px}
.act{display:flex;flex-direction:column;align-items:center;color:var(--ink)}
.act span{width:104px;height:104px;display:block}.act span svg{width:100%;height:100%}
.act em{font-style:normal;margin-top:12px;font-size:34px;font-weight:700;color:var(--muted)}
.act.hot{color:var(--accent)}.act.hot em{color:var(--accent)}
"""


def caption_chunks(text, limit=11):
    words, chunks, cur = plain(text).split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > limit:
            chunks.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        chunks.append(cur)
    return chunks


def fmt_num(v):
    dec = len(v.split(".")[1]) if "." in v else 0
    return f"{float(v):,.{dec}f}", dec


def big_px(v, unit, base, extra=0.45):
    n = len(fmt_num(v)[0]) + len(unit) * extra
    return int(base * min(1, 6.2 / n)) if n > 6.2 else base


def title_lines(text, sid, cls):
    """'A<br><mark>B</mark>' -> 줄 마스크. <mark>는 형광 밑줄, <b>는 파란 글씨."""
    out = []
    for ln in str(text).split("<br>"):
        ln = ln.replace("<mark>", '<span class="mark">').replace("</mark>", "</span>")
        ln = ln.replace("<b>", '<span class="blue">').replace("</b>", "</span>")
        out.append(f'<span class="m"><span class="{sid}-ln">{ln}</span></span>')
    return f'<div class="{cls}">' + "".join(out) + "</div>"


def scene(ep, sc, i, s, d, img, style):
    sid, k = f"s{i}", sc["kind"]
    hdr = (f'<div class="hdr"><span class="tag {sid}-h">{esc(ep["category"])}</span>'
           f'<span class="brand {sid}-h"><i></i>{esc(ep["brand"])}</span></div>')
    photo = ""
    if sc.get("_bvid"):   # 스톡 영상 자리 (렌더 후 영상을 이 자리에 얹음)
        photo = (f'<div class="photo" id="{sid}-ph"><div id="{sid}-img"></div></div>'
                 f'<div class="clipcredit">영상: {esc(sc.get("credit",""))}</div>')
    elif img:
        photo = (f'<div class="photo" id="{sid}-ph"><img id="{sid}-img" src="{img}" alt="">'
                 f'<span class="credit">사진: {esc(sc.get("credit",""))}</span></div>')
    if k == "title":
        inner = ((f'<div><span class="ttl-badge" id="{sid}-badge">{esc(sc["badge"])}</span></div>' if sc.get("badge") else "")
                 + title_lines(sc["title"], sid, "t1")
                 + (f'<div><span class="chip" id="{sid}-chip">{esc(sc["chip"])}</span></div>' if sc.get("chip") else "") + photo)
        body = f'<div class="stack">{inner}</div>'
    elif k == "number":
        val, _ = fmt_num(sc["value"])
        cols = "".join(
            f'<div class="col{" on" if b.get("on") else ""}"><div class="v {sid}-v">{esc(b["text"])}</div>'
            f'<div class="b {sid}-b" style="height:{int(4.4 * b["pct"])}px"></div><div class="l">{esc(b["label"])}</div></div>'
            for b in sc.get("bars", []))
        body = (f'<div class="stack top">'
                f'<div class="big" id="{sid}-big" style="font-size:{big_px(sc["value"], "", 250)}px"><span id="{sid}-n">{val}</span><small>{esc(sc.get("unit",""))}</small></div>'
                + (f'<div><span class="delta" id="{sid}-delta">{esc(sc["delta"])}</span></div>' if sc.get("delta") else "")
                + (f'<div class="bars">{cols}</div>' if cols else "")
                + (f'<p class="note" id="{sid}-note">{esc(sc["note"])}</p>' if sc.get("note") else "") + "</div>")
    elif k == "highlight":
        val, _ = fmt_num(sc["value"])
        body = (f'<div class="stack"><div class="icon ico-hero" id="{sid}-icon">{ICONS.get(sc.get("icon","money"))}</div>'
                + f'<div class="label"><span class="m"><span class="{sid}-ln">{esc(sc["title"])}</span></span></div>'
                + f'<div class="big mid" id="{sid}-big" style="font-size:{big_px(sc["value"], sc.get("unit",""), 150, 1)}px"><span id="{sid}-n">{val}</span><small style="font-size:inherit">{esc(sc.get("unit",""))}</small></div>'
                + (f'<p class="desc" id="{sid}-desc">{sc["desc"]}</p>' if sc.get("desc") else "") + "</div>")
    elif k == "icons":
        grid = "".join(f'<div class="icon {sid}-ic">{ICONS[n]}</div>' for n in sc["icons"][:4])
        body = f'<div class="stack">{title_lines(sc["title"], sid, "t3")}<div class="grid4">{grid}</div></div>'
    elif k == "dummy":   # 3D 분석 더미 (영상은 렌더 후 얹음)
        tall = photo.replace('class="photo"', 'class="photo tall"')
        body = f'<div class="stack">{title_lines(sc["title"], sid, "t2")}{tall}</div>'
    elif k == "diagram":   # 설명 도식 (render/diagrams.py)
        svg = sc["_svg"]
        body = (f'<div class="stack top dgwrap">{title_lines(sc["title"], sid, "t3")}<div class="dgbox" id="{sid}-dg">{svg}</div>'
                + (f'<p class="note dgnote" id="{sid}-note">{sc["note"]}</p>' if sc.get("note") else "") + "</div>")
    elif k == "versus":
        body = looks.versus_html(sc, sid, title_lines)
    elif k == "trend":
        body = looks.trend_html(sc, sid, title_lines)
    elif k == "rank":
        body = looks.rank_html(sc, sid, title_lines)
    elif k == "gauge":
        body = looks.gauge_html(sc, sid, title_lines)
    elif k == "photo":
        body = f'<div class="stack">{title_lines(sc["title"], sid, "t2")}{photo}</div>'
    elif k == "list":
        cards = "".join(
            f'<div class="card {sid}-c"><div class="n {sid}-n">{j + 1}</div><div class="ct">{esc(it["t"])}<span>{esc(it.get("d",""))}</span></div></div>'
            for j, it in enumerate(sc["items"]))
        body = (f'<div class="stack top"><div class="lhead">{title_lines(sc["title"], sid, "t3")}<div class="uline" id="{sid}-ul"></div></div>'
                f'<div class="cards">{cards}</div></div>')
    elif k == "clip":
        body = (f'<div class="clipwrap">' + (f'<div><span class="badge" id="{sid}-badge">{esc(sc["badge"])}</span></div>' if sc.get("badge") else "")
                + title_lines(sc["title"], sid, "t3")
                + f'<div class="clipwin" id="{sid}-win"></div><div class="clipcredit" id="{sid}-cr">{esc(sc["credit"])}</div></div>')
    elif k == "hook":   # 첫 1~2초 후킹 문구 (화면 가득 큰 글씨)
        body = (f'<div class="hkbg" id="{sid}-bg"></div><div class="stack"><div id="{sid}-hk">'
                + (f'<div><span class="hk-tag" id="{sid}-tag">{esc(sc["tag"])}</span></div>' if sc.get("tag") else "")
                + title_lines(sc["title"], sid, "hk").replace('class="hk"', f'class="hk" style="font-size:{fit_px(sc["title"], 128)}px"', 1) + "</div></div>")
    elif k == "outro":
        cta = sc.get("cta")
        ph = photo.replace('class="photo"', 'class="photo" style="margin:0 0 70px' + (';height:420px' if cta else '') + '"') if photo else ""
        ctah = ""
        if cta:
            acts = "".join(f'<div class="act {sid}-act{" hot" if n == 0 else ""}"><span>{ICONS[a_]}</span><em>{ACT_LABEL[a_]}</em></div>'
                           for n, a_ in enumerate(cta.get("actions", ["comment", "like", "save", "follow"])[:4]))
            ctah = (f'<div class="cta" id="{sid}-cta"><div class="cta-q"><span class="cq-ico">{ICONS["comment"]}</span>{esc(cta["text"])}</div>'
                    f'<div class="acts">{acts}</div></div>')
        body = (f'<div class="stack">{ph}' + title_lines(sc["title"], sid, "t2")
                + (ctah if cta else f'<div><span class="pill" id="{sid}-pill">{esc(ep["category"])}</span></div>') + "</div>")
    else:
        raise ValueError(k)
    caps = "".join(f'<div class="{sid}-cap" id="{sid}-cap{j}" style="visibility:hidden">{esc(c)}</div>'
                   for j, c in enumerate(sc["_chunks"]))
    return (f'<div class="scene clip" id="{sid}" data-start="{s:.3f}" data-duration="{d:.3f}" data-track-index="0"{style}>'
            f'<div class="scene-content">{hdr}{body}<div class="cap">{caps}</div>'
            f'<div class="src">출처: {esc(ep["source"])}</div></div></div>')


def scene_js(sc, i, s, d, voice_len, theme=None):
    sid, k = f"s{i}", sc["kind"]
    a = lambda x: f"{s + x:.3f}"
    j = [f"// --- {sid} {k} {s:.2f}~{s + d:.2f}"]
    tr = looks.TRANS.get(theme or "basic")
    if tr and i > 1:   # 테마별 장면 전환
        j.append(f'tl.fromTo("#{sid} .scene-content",{tr[0]},{tr[1]},{a(0)});')
    if k == "versus":
        j += looks.versus_js(sc, sid, a)
    elif k == "trend":
        j += looks.trend_js(sc, sid, a, d)
    elif k == "rank":
        j += looks.rank_js(sc, sid, a)
    elif k == "gauge":
        j += looks.gauge_js(sc, sid, a)
    if sc.get("badge"):
        j.append(f'tl.from("#{sid}-badge",{{scale:0.5,autoAlpha:0,duration:0.4,ease:"back.out(2)"}},{a(0.05)});')
    j.append(f'tl.from(".{sid}-h",{{autoAlpha:0,y:-16,duration:0.35,ease:"power2.out",stagger:0.05}},{a(0.05)});')
    if k == "hook":
        j.append(f'tl.fromTo(".{sid}-ln",{{scale:1.9,autoAlpha:0}},{{scale:1,autoAlpha:1,duration:0.3,ease:"back.out(1.3)",stagger:0.16}},{a(0.02)});')
        j.append(f'tl.from("#{sid}-tag",{{y:-30,autoAlpha:0,duration:0.3,ease:"back.out(2)"}},{a(0.0)});')
        j.append(f'tl.to("#{sid}-hk",{{x:-12,duration:0.05,yoyo:true,repeat:5}},{a(0.45)});')
        j.append(f'tl.fromTo("#{sid}-hk",{{scale:1}},{{scale:1.07,duration:{max(0.5, d - 0.4):.3f},ease:"none"}},{a(0.4)});')
        j.append(f'tl.fromTo("#{sid}-bg",{{backgroundPosition:"0px 0px"}},{{backgroundPosition:"260px 0px",duration:{d:.3f},ease:"none"}},{a(0)});')
    else:
        j.append(f'tl.from(".{sid}-ln",{{yPercent:105,duration:0.55,ease:"expo.out",stagger:0.1}},{a(0.1)});')
    j.append(f'tl.to("#{sid} .mark",{{backgroundSize:"100% 34%",duration:0.5,ease:"power2.out"}},{a(0.6)});')
    # 자막: 말 길이에 맞춰 덩어리별로 교체 (팝)
    chunks = sc["_chunks"]
    total_c = sum(len(c) for c in chunks) or 1
    times = sc.get("_cap_times")
    t = PAD_IN if not times else times[0][0]
    for n, c in enumerate(chunks):
        if times:
            t, t_end = times[n]
            dur_c = t_end - t
            j.append(f'tl.set("#{sid}-cap{n}",{{autoAlpha:1}},{a(t)});')
            j.append(f'tl.from("#{sid}-cap{n}",{{scale:0.85,duration:0.22,ease:"back.out(2)"}},{a(t)});')
            j.append(f'tl.set("#{sid}-cap{n}",{{autoAlpha:0}},{a(t_end)});')
            continue
        dur_c = voice_len * len(c) / total_c
        j.append(f'tl.set("#{sid}-cap{n}",{{autoAlpha:1}},{a(t)});')
        j.append(f'tl.from("#{sid}-cap{n}",{{scale:0.85,duration:0.22,ease:"back.out(2)"}},{a(t)});')
        if n < len(chunks) - 1:
            j.append(f'tl.set("#{sid}-cap{n}",{{autoAlpha:0}},{a(t + dur_c)});')
        t += dur_c
    if sc.get("_bvid"):
        j.append(f'tl.from("#{sid}-ph",{{scale:0.9,autoAlpha:0,duration:0.4,ease:"back.out(1.6)"}},{a(0.1)});')
    elif sc.get("_img"):
        j.append(f'tl.from("#{sid}-ph",{{clipPath:"inset(100% 0% 0% 0% round 36px)",duration:0.7,ease:"expo.out"}},{a(0.25)});')
        j.append(f'tl.fromTo("#{sid}-img",{{scale:1.15}},{{scale:1.0,duration:{d - 0.25:.3f},ease:"power1.out"}},{a(0.25)});')
    if k == "title" and sc.get("chip"):
        j.append(f'tl.from("#{sid}-chip",{{scale:0.6,autoAlpha:0,duration:0.45,ease:"back.out(1.8)"}},{a(0.45)});')
    if k in ("number", "highlight"):
        val, dec = fmt_num(sc["value"])
        at = 0.15 if k == "number" else 0.45
        j.append(f'tl.from("#{sid}-big",{{yPercent:30,autoAlpha:0,duration:0.45,ease:"power4.out"}},{a(at)});')
        j.append(f'(function(){{var c={{v:0}};tl.to(c,{{v:{float(sc["value"])},duration:0.9,ease:"power2.out",onUpdate:function(){{'
                 f'document.getElementById("{sid}-n").textContent=c.v.toLocaleString("en-US",{{minimumFractionDigits:{dec},maximumFractionDigits:{dec}}});}}}},{a(at)});}})();')
    if k == "number":
        j.append(f'tl.from("#{sid}-delta",{{scale:0.4,autoAlpha:0,duration:0.45,ease:"back.out(2)"}},{a(0.7)});')
        j.append(f'tl.from(".{sid}-b",{{scaleY:0,duration:0.8,ease:"expo.out",stagger:0.18}},{a(0.5)});')
        j.append(f'tl.from(".{sid}-v",{{autoAlpha:0,y:20,duration:0.35,ease:"power2.out",stagger:0.18}},{a(0.9)});')
        j.append(f'tl.from("#{sid}-note",{{autoAlpha:0,duration:0.4,ease:"power2.out"}},{a(1.2)});')
    if k == "highlight":
        j.append(f'tl.from("#{sid}-icon",{{scale:0.3,autoAlpha:0,rotation:-12,duration:0.55,ease:"back.out(1.8)"}},{a(0.1)});')
        j.append(f'tl.to("#{sid}-icon",{{y:-12,duration:{max(0.3, (d - 1.0) / 2):.3f},ease:"sine.inOut",yoyo:true,repeat:1}},{a(0.7)});')
        j.append(f'tl.from("#{sid}-desc",{{autoAlpha:0,y:16,duration:0.4,ease:"power2.out"}},{a(0.9)});')
    if k == "icons":
        j.append(f'tl.from(".{sid}-ic",{{scale:0,autoAlpha:0,duration:0.5,ease:"back.out(1.7)",stagger:0.15}},{a(0.4)});')
        j.append(f'tl.to(".{sid}-ic",{{y:-10,duration:{max(0.3, (d - 1.3) / 2):.3f},ease:"sine.inOut",yoyo:true,repeat:1,stagger:0.08}},{a(1.1)});')
    if k == "list":
        j.append(f'tl.from("#{sid}-ul",{{scaleX:0,duration:0.5,ease:"power3.out"}},{a(0.35)});')
        j.append(f'tl.from(".{sid}-c",{{x:120,autoAlpha:0,duration:0.5,ease:"expo.out",stagger:0.15}},{a(0.3)});')
        j.append(f'tl.from(".{sid}-n",{{scale:0,duration:0.45,ease:"back.out(2.2)",stagger:0.15}},{a(0.45)});')
    if k == "clip":
        j.append(f'tl.from("#{sid}-win",{{scale:0.85,autoAlpha:0,duration:0.4,ease:"back.out(1.6)"}},{a(0.0)});')
        j.append(f'tl.from("#{sid}-badge",{{scale:0.4,autoAlpha:0,duration:0.4,ease:"back.out(2)"}},{a(0.15)});')
        j.append(f'tl.from("#{sid}-cr",{{autoAlpha:0,duration:0.4}},{a(0.5)});')
    if k == "diagram":
        dur = max(1.8, d - 0.9)
        j.append(f'tl.from("#{sid}-dg",{{autoAlpha:0,y:30,duration:0.4,ease:"power2.out"}},{a(0.15)});')
        j.append(f'(function(){{var it={diagrams.items_json(sc["_items"])};DG(0,it);var c={{p:0}};'
                 f'tl.to(c,{{p:1,duration:{dur:.3f},ease:"none",onUpdate:function(){{DG(c.p,it);}}}},{a(0.35)});}})();')
        if sc.get("note"):
            j.append(f'tl.from("#{sid}-note",{{autoAlpha:0,duration:0.4,ease:"power2.out"}},{a(0.8)});')
    if k == "outro" and not sc.get("cta"):
        j.append(f'tl.from("#{sid}-pill",{{scale:0.5,autoAlpha:0,duration:0.45,ease:"back.out(1.8)"}},{a(0.6)});')
    if k == "outro" and sc.get("cta"):
        j.append(f'tl.from("#{sid}-cta",{{y:50,autoAlpha:0,duration:0.45,ease:"back.out(1.6)"}},{a(0.55)});')
        j.append(f'tl.from(".{sid}-act",{{scale:0,autoAlpha:0,duration:0.4,ease:"back.out(2.2)",stagger:0.12}},{a(0.85)});')
        j.append(f'tl.to("#{sid} .act.hot span",{{scale:1.25,duration:0.22,ease:"power2.out",yoyo:true,repeat:5}},{a(1.5)});')
    return "\n".join(j)


def build(ep_path, src_dir, outdir, preview=False):
    ep = json.loads(Path(ep_path).read_text(encoding="utf-8"))
    src_dir, outdir = Path(src_dir), Path(outdir)
    bundle = outdir / "bundle"
    bundle.mkdir(parents=True, exist_ok=True)
    parts, plan, t = [], [], 0.0
    for n, sc in enumerate(ep["scenes"], 1):
        if sc["kind"] == "clip":
            d = round((sc["end"] - sc["start"] + 0.3) * FPS) / FPS
            padded = outdir / f"p{n:02d}.wav"
            raw = outdir / f"c{n:02d}.wav"
            run(["-ss", f'{sc["start"]:.3f}', "-t", f'{sc["end"] - sc["start"]:.3f}', "-i", str(src_dir / sc["clip"]),
                 "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "44100", "-ac", "1", str(raw)])
            run(["-i", str(raw), "-af", f"adelay=150:all=1,apad,atrim=0:{d:.4f}", "-ar", "44100", "-ac", "1", str(padded)])
            parts.append(padded)
            caps = sc.get("captions") or []
            sc["_chunks"] = [c["text"] for c in caps]
            sc["_cap_times"] = [(round(c["s"] - sc["start"] + 0.15, 3), round(c["e"] - sc["start"] + 0.15, 3)) for c in caps]
            sc["_clip_src"] = str(src_dir / sc["clip"])
            plan.append((sc, t, d, d))
            t += d
            continue
        v = outdir / f"v{n:02d}.wav"
        run(["-i", str(src_dir / sc["voice"]), "-af",
             "silenceremove=start_periods=1:start_threshold=-40dB,areverse,"
             "silenceremove=start_periods=1:start_threshold=-40dB,areverse", str(v)])
        vl = probe(v)
        d = round(max(sc.get("min", 1.6), PAD_IN + vl + PAD_OUT) * FPS) / FPS
        padded = outdir / f"p{n:02d}.wav"
        run(["-i", str(v), "-af", f"adelay={int(PAD_IN * 1000)}:all=1,apad,atrim=0:{d:.4f}", "-ar", "44100", "-ac", "1", str(padded)])
        parts.append(padded)
        sc["_chunks"] = caption_chunks(sc["sub"])
        plan.append((sc, t, d, vl))
        t += d
    total = round(t, 3)
    (outdir / "alist.txt").write_text("".join(f"file '{p.resolve()}'\n" for p in parts))
    run(["-f", "concat", "-safe", "0", "-i", str(outdir / "alist.txt"), "-c:a", "libmp3lame", "-b:a", "160k", str(bundle / "narration.mp3")])
    imgs = {}
    for sc in ep["scenes"]:
        if sc.get("image"):
            if sc["image"] not in imgs:
                name = f"img{len(imgs) + 1}.jpg"
                run(["-i", str(src_dir / sc["image"]), "-vf", "scale='min(1400,iw)':-2", "-q:v", "3", str(bundle / name)])
                imgs[sc["image"]] = name
            sc["_img"] = imgs[sc["image"]]
        if sc.get("bvideo"):
            sc["_bvid"] = True
            sc["_bvideo_src"] = str(src_dir / sc["bvideo"])
    extra = ""
    for n, sc in enumerate(ep["scenes"], 1):
        if sc["kind"] == "diagram":
            sc["_svg"], sc["_items"], t_ = diagrams.build(sc, f"s{n}")
            extra += " " + t_
    faces = subset_fonts(plain(json.dumps(ep, ensure_ascii=False)) + extra + "°m" + "".join(ACT_LABEL.values()), bundle / "fonts")
    html_scenes, js = [], []
    for i, (sc, s, d, vl) in enumerate(plan, 1):
        style = "" if i == 1 else ' style="visibility:hidden;"'
        html_scenes.append(scene(ep, sc, i, s, d, sc.get("_img"), style))
        if i > 1:
            js.append(f'tl.set("#s{i}",{{autoAlpha:1}},{s:.3f});')
        if i < len(plan):
            js.append(f'tl.set("#s{i}",{{autoAlpha:0}},{s + d:.3f});')
        js.append(scene_js(sc, i, s, d, vl, ep.get("theme")))
    head = ('<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>\n'
            '<script src="https://cdn.jsdelivr.net/npm/@hyperframes/core/dist/hyperframe.runtime.iife.js"></script>')
    doc = f"""<!doctype html>
<html lang="ko" style="overflow:hidden;margin:0">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1920">
{head}
<style>
{faces}
{CSS}
{looks.CSS}
{CSS_HOOK}
{THEMES.get(ep.get("theme")) or looks.THEMES.get(ep.get("theme") or "basic", "")}
</style>
</head>
<body>
<div id="main" data-composition-id="main" data-width="1080" data-height="1920" data-start="0" data-duration="{total:.3f}">
{chr(10).join(html_scenes)}
<audio id="vo" data-start="0" data-duration="{total:.3f}" data-track-index="2" data-volume="1" src="narration.mp3"></audio>
</div>
<script>
window.__timelines = window.__timelines || {{}};
{diagrams.JS_RUNTIME}
var tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""
    (bundle / "index.html").write_text(doc, encoding="utf-8")
    zpath = outdir / f'{ep["name"]}_hyperframes.zip'
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(bundle.rglob("*")):
            if f.is_file() and f.name != "preview.html":
                z.write(f, f.relative_to(bundle).as_posix())
    result = {"zip": str(zpath), "duration": total}
    global PLAN_FOR_PREVIEW
    PLAN_FOR_PREVIEW = plan
    if preview:
        result["preview"] = str(render_preview(bundle, doc, head, total, outdir / f'{ep["name"]}_미리보기.mp4'))
    return result


THUMB_CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:var(--bg);color:var(--ink);font-family:"KR",sans-serif;-webkit-font-smoothing:antialiased}
.tb{position:absolute;inset:0;background:var(--bg);overflow:hidden}
.tbimg{position:absolute;left:0;top:0;width:1080px;height:980px;object-fit:cover;-webkit-mask-image:linear-gradient(#000 70%,transparent 98%)}
.tbstripe{position:absolute;inset:0;background:repeating-linear-gradient(-45deg,color-mix(in srgb,var(--accent) 10%,transparent) 0 46px,transparent 46px 92px)}
.tbtag{position:absolute;left:70px;top:290px;background:var(--ink);color:var(--bg);font-size:46px;font-weight:900;padding:14px 34px;border-radius:16px}
.tbnum{position:absolute;left:0;right:0;top:690px;display:flex;justify-content:center}
.tbnum span{background:var(--accent);color:#fff;font-size:180px;font-weight:900;letter-spacing:-6px;line-height:1;padding:26px 56px 34px;border-radius:40px;
  transform:rotate(-4deg);box-shadow:0 24px 50px rgba(0,0,0,.35);border:8px solid #fff;white-space:nowrap}
.tbtxt{position:absolute;left:60px;right:60px;top:1050px;text-align:center;font-size:124px;line-height:1.3;font-weight:900;letter-spacing:-4px;word-break:keep-all}
.tbtxt.noimg{top:560px}
.tbtxt .blue{color:#fff;background:var(--accent);padding:0 .14em;border-radius:.14em}
.tbtxt .mark{background:linear-gradient(color-mix(in srgb,var(--accent) 40%,transparent),color-mix(in srgb,var(--accent) 40%,transparent)) no-repeat 0 88%/100% 34%}
.tbfoot{position:absolute;left:0;right:0;top:1560px;display:flex;justify-content:center;gap:24px;align-items:center;font-size:44px;font-weight:900;color:var(--accent)}
.tbfoot i{display:inline-block;width:26px;height:26px;border-radius:50%;background:var(--accent)}
.tbfoot b{color:var(--muted);font-weight:700}
"""


def thumbnail(ep, src_dir, out_path):
    """후킹 썸네일 (1080x1920, 인스타 격자 3:4 안쪽에 핵심 글자를 둔다)"""
    th = dict(ep.get("thumb") or {})
    if not th.get("text"):
        first = next((sc for sc in ep["scenes"] if sc["kind"] in ("hook", "title")), ep["scenes"][0])
        th["text"] = first.get("title", "")
    src_dir, out_path = Path(src_dir), Path(out_path)
    work = out_path.parent / "thumb_build"
    work.mkdir(parents=True, exist_ok=True)
    img = th.get("image") or next((sc.get("image") for sc in ep["scenes"] if sc.get("image")), None)
    img_html = ""
    if img and (src_dir / img).exists():
        run(["-i", str(src_dir / img), "-vf", "scale=1400:-2", "-q:v", "3", str(work / "bg.jpg")])
        img_html = '<img class="tbimg" src="bg.jpg">'
    def deco(ln):
        return (ln.replace("<mark>", '<span class="mark">').replace("</mark>", "</span>")
                .replace("<b>", '<span class="blue">').replace("</b>", "</span>"))
    txt = "".join(f"<div>{deco(ln)}</div>" for ln in str(th["text"]).split("<br>"))
    text_all = plain(th["text"]) + th.get("number", "") + th.get("tag", "") + ep.get("brand", "") + ep.get("category", "")
    faces = subset_fonts(text_all, work / "fonts")
    theme = THEMES.get(ep.get("theme")) or looks.THEMES.get(ep.get("theme") or "basic", "")
    doc = f"""<!doctype html><html><head><meta charset="UTF-8"><style>{faces}
:root{{--bg:#F4F6FB;--ink:#111827;--accent:#2F6BFF;--warm:#F2552C;--muted:#6B7280}}
{THUMB_CSS}{theme}</style></head><body><div class="tb">{img_html or '<div class="tbstripe"></div>'}
{f'<div class="tbtag">{esc(th["tag"])}</div>' if th.get("tag") else ""}
{f'<div class="tbnum"><span>{esc(th["number"])}</span></div>' if th.get("number") and img_html else ""}
<div class="tbtxt{"" if img_html else " noimg"}" style="font-size:{fit_px(th["text"], 140, 960)}px">{txt}</div>
{f'<div class="tbnum" style="top:1180px"><span>{esc(th["number"])}</span></div>' if th.get("number") and not img_html else ""}
<div class="tbfoot"><span><i></i> {esc(ep.get("brand",""))}</span><b>{esc(ep.get("category",""))}</b></div>
</div></body></html>"""
    (work / "thumb.html").write_text(doc, encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome" if Path("/usr/bin/google-chrome").exists() else None)
        page = b.new_page(viewport={"width": 1080, "height": 1920})
        page.goto((work / "thumb.html").resolve().as_uri(), wait_until="load")
        page.wait_for_timeout(400)
        page.screenshot(path=str(out_path), type="jpeg", quality=92)
        b.close()
    return out_path


def render_preview(bundle, doc, head, total, out):
    from playwright.sync_api import sync_playwright
    shim = (HERE / "mini_gsap.js").read_text(encoding="utf-8")
    (bundle / "preview.html").write_text(doc.replace(head, f"<script>{shim}</script>"), encoding="utf-8")
    frames = round(total * FPS)
    tmp = out.with_suffix(".tmp.mp4")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome" if Path("/usr/bin/google-chrome").exists() else None)
        page = b.new_page(viewport={"width": 1080, "height": 1920})
        page.goto((bundle / "preview.html").resolve().as_uri(), wait_until="load")
        page.wait_for_timeout(300)
        for sc, s0, d, _ in PLAN_FOR_PREVIEW:
            if sc["kind"] == "clip":
                i = [p_[0] for p_ in PLAN_FOR_PREVIEW].index(sc) + 1
                page.evaluate(f"window.__timelines.main.seek({s0 + d * 0.6})")
                sc["_win_y"] = int(page.evaluate(f"document.getElementById('s{i}-win').getBoundingClientRect().top"))
            if sc.get("_bvid"):
                i = [p_[0] for p_ in PLAN_FOR_PREVIEW].index(sc) + 1
                page.evaluate(f"window.__timelines.main.seek({s0 + d * 0.6})")
                r = page.evaluate(f"(()=>{{const r=document.getElementById('s{i}-ph').getBoundingClientRect();return [r.left,r.top,r.width,r.height]}})()")
                sc["_box"] = [int(round(v)) for v in r]
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-",
                               "-i", str(bundle / "narration.mp3"), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast",
                               "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-af", "apad", "-t", f"{frames / FPS:.3f}", str(tmp)], stdin=subprocess.PIPE)
        for f in range(frames):
            page.evaluate(f'window.__timelines.main.seek({f / FPS})')
            ff.stdin.write(page.screenshot(type="jpeg", quality=92))
        ff.stdin.close()
        if ff.wait() != 0:
            raise RuntimeError("미리보기 렌더 실패")
        b.close()
    clips = [(sc, s0, d) for sc, s0, d, _ in PLAN_FOR_PREVIEW if sc["kind"] == "clip"]
    brolls = [(sc, s0, d) for sc, s0, d, _ in PLAN_FOR_PREVIEW if sc.get("_bvid")]
    if clips:
        mid = tmp.with_name(tmp.stem + "_c.mp4")
        composite_clips(tmp, mid, clips)
        tmp.unlink()
        tmp = mid
    if brolls:
        composite_broll(tmp, out, brolls)
        tmp.unlink()
    else:
        tmp.rename(out)
    return out


def composite_broll(base, out, items):
    """스톡 영상(소리 없이)을 장면의 사진 자리에 얹는다 (둥근 모서리)."""
    from PIL import Image, ImageDraw
    inputs, chain, last = ["-i", str(base)], [], "0:v"
    for n, (sc, s0, d) in enumerate(items, 1):
        x, y, w, h = sc["_box"]
        w, h = w // 2 * 2, h // 2 * 2
        mask = Path(base).with_name(f"bmask{n}.png")
        im = Image.new("L", (w, h), 0)
        ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], radius=36, fill=255)
        im.save(mask)
        t0 = s0 + 0.5
        inputs += ["-stream_loop", "-1", "-t", f"{d:.3f}", "-i", sc["_bvideo_src"], "-loop", "1", "-i", str(mask)]
        ci, mi = 2 * n - 1, 2 * n
        chain.append(f"[{ci}:v]fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
                     f"format=rgba,fade=in:st=0:d=0.25:alpha=1,setpts=PTS-STARTPTS+{t0:.3f}/TB[c{n}];[{mi}:v]format=gray,scale={w}:{h}[m{n}];"
                     f"[c{n}][m{n}]alphamerge[cm{n}];[{last}][cm{n}]overlay={x}:{y}:enable='between(t,{t0:.3f},{s0 + d:.3f})':eof_action=pass[o{n}]")
        last = f"o{n}"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(chain), "-map", f"[{last}]", "-map", "0:a",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest", str(out)], check=True)


WIN = (40, 0, 1000, 760)  # x, y(실제는 측정), w, h


def composite_clips(base, out, clips):
    """원본 클립을 창 자리에 얹는다 (둥근 모서리)."""
    from PIL import Image, ImageDraw
    mask = Path(base).with_name("winmask.png")
    im = Image.new("L", (WIN[2], WIN[3]), 0)
    ImageDraw.Draw(im).rounded_rectangle([0, 0, WIN[2] - 1, WIN[3] - 1], radius=28, fill=255)
    im.save(mask)
    inputs, chain, last = ["-i", str(base)], [], "0:v"
    for n, (sc, s0, d) in enumerate(clips, 1):
        inputs += ["-ss", f'{sc["start"]:.3f}', "-t", f'{d:.3f}', "-i", sc["_clip_src"], "-loop", "1", "-i", str(mask)]
        ci, mi = 2 * n - 1, 2 * n
        chain.append(f"[{ci}:v]fps={FPS},scale={WIN[2]}:{WIN[3]}:force_original_aspect_ratio=increase,crop={WIN[2]}:{WIN[3]},"
                     f"format=rgba,setpts=PTS-STARTPTS+{s0 + 0.15:.3f}/TB[c{n}];[{mi}:v]format=gray,scale={WIN[2]}:{WIN[3]}[m{n}];"
                     f"[c{n}][m{n}]alphamerge[cm{n}];[{last}][cm{n}]overlay={WIN[0]}:{sc['_win_y']}:enable='between(t,{s0 + 0.15:.3f},{s0 + d:.3f})':eof_action=pass[o{n}]")
        last = f"o{n}"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(chain), "-map", f"[{last}]", "-map", "0:a",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest", str(out)], check=True)


if __name__ == "__main__":
    print(build(sys.argv[1], sys.argv[2], sys.argv[3], preview="--preview" in sys.argv))
