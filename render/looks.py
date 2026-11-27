#!/usr/bin/env python3
"""기사마다 다르게 보이도록: 분위기 테마 + 장면 전환 + 새 그래프 장면 (versus, trend, rank, gauge)

episode.json 의 "theme" (기사 분위기로 고른다. 없으면 basic)
- basic  : 흰 배경 + 파랑. 제도·정책 안내처럼 중립적인 소식
- alert  : 짙은 남색 + 빨강. 감소·하락·위기·경고 소식 (흔들리며 들어오는 전환)
- growth : 흰 배경 + 초록. 증가·상승·호재 소식 (아래에서 밀려 올라오는 전환)
- home   : 베이지 + 주황. 부동산·주거 소식 (위로 미끄러지는 전환)
- tech   : 검정 + 하늘색 격자. IT·과학 소식 (옆으로 닦아내는 전환)
- life   : 크림 + 코랄. 생활·소비·건강 소식 (통통 튀는 전환)
- ent    : 보라 + 분홍 빛. 연예·문화 소식 (확대되며 들어오는 전환)

새 장면 (모두 "say" 필수, 선택 "min")
- versus: 두 숫자 맞대결. "title"(한 줄), "left"/"right": {"label","value"(숫자 문자열),"unit","sub"(선택),"on"(강조, 선택)}, "note"(선택)
- trend : 꺾은선. "title", "unit", "points": [{"label":"10월","value":"0.07"}, ...] 3~6개, "note"(선택). 마지막 점을 강조
- rank  : 가로 막대 순위(플러스/마이너스 함께 가능). "title", "unit", "items": [{"label":"성북","value":"0.33"}, ...] 3~5개, "note"(선택)
- gauge : 원형 비율. "title", "value"(0~100), "unit"(보통 "%"), "desc"(선택)
"""
import html as H
import math

THEMES = {
    "basic": "",
    "alert": """
:root{--bg:#101522;--ink:#F5F7FA;--accent:#FF4D4F;--warm:#FF4D4F;--muted:#98A2B3;--line:#273047;--card:#1A2133;--bar:#39425A}
.scene{background:var(--bg) linear-gradient(180deg,rgba(255,77,79,.16),transparent 22%)}
.tag{background:var(--accent);color:#fff}.brand{color:#fff}.brand i{background:var(--accent)}
.chip{background:transparent}.card{background:var(--card);box-shadow:none}
.col .b{background:var(--bar)}.photo{box-shadow:0 30px 60px rgba(0,0,0,.5)}
.mark{background:linear-gradient(rgba(255,77,79,.35),rgba(255,77,79,.35)) no-repeat 0 88%/0% 34%}
.cap div{background:#fff;color:#101522;border-color:#101522;box-shadow:12px 12px 0 var(--accent)}
.ttl-badge{background:var(--accent)}
""",
    "growth": """
:root{--bg:#F3FAF6;--ink:#0F1F17;--accent:#12A150;--warm:#12A150;--muted:#5F7268;--line:#D9EDE1;--card:#fff;--bar:#C7DDD0}
.scene{background:var(--bg) radial-gradient(900px 700px at 100% 0%,rgba(18,161,80,.12),transparent)}
.cap div{box-shadow:12px 12px 0 var(--accent)}
.mark{background:linear-gradient(rgba(18,161,80,.28),rgba(18,161,80,.28)) no-repeat 0 88%/0% 34%}
""",
    "home": """
:root{--bg:#F7F0E6;--ink:#2A1E14;--accent:#E8622C;--warm:#D93F2B;--muted:#8A7766;--line:#E8DCCB;--card:#FFFBF5;--bar:#E3D3BF}
.scene{background:var(--bg) radial-gradient(800px 800px at 0% 100%,rgba(232,98,44,.12),transparent)}
.tag{background:#2A1E14}.card{background:var(--card)}
.photo{border-radius:28px 28px 120px 28px}
.mark{background:linear-gradient(rgba(232,98,44,.3),rgba(232,98,44,.3)) no-repeat 0 88%/0% 34%}
.cap div{border-radius:18px;box-shadow:10px 10px 0 var(--accent)}
""",
    "tech": """
:root{--bg:#0A0F1A;--ink:#EAF6FF;--accent:#22D3EE;--warm:#F43F5E;--muted:#7C8BA1;--line:#1B2638;--card:#111A2B;--bar:#22314A}
.scene{background:var(--bg);background-image:linear-gradient(rgba(34,211,238,.07) 2px,transparent 2px),linear-gradient(90deg,rgba(34,211,238,.07) 2px,transparent 2px);background-size:90px 90px}
.tag{background:transparent;border:3px solid var(--accent);color:var(--accent)}.brand{color:var(--accent)}.brand i{background:var(--accent)}
.chip{background:transparent}.card{background:var(--card);box-shadow:none;border:2px solid var(--line)}
.col .b{background:var(--bar)}.pill{color:#0A0F1A}.card .n{color:#0A0F1A}
.photo{border-radius:8px;box-shadow:0 0 0 3px var(--accent),0 30px 60px rgba(0,0,0,.5)}
.mark{background:linear-gradient(rgba(34,211,238,.3),rgba(34,211,238,.3)) no-repeat 0 88%/0% 34%}
.cap div{background:#0A0F1A;color:#EAF6FF;border-color:var(--accent);box-shadow:0 0 30px rgba(34,211,238,.5)}
""",
    "life": """
:root{--bg:#FFF7EE;--ink:#2B1B12;--accent:#FF6B4A;--warm:#FF6B4A;--muted:#8C7364;--line:#F3E3D3;--card:#fff;--bar:#F2D9C8}
.scene{background:var(--bg) radial-gradient(700px 700px at 100% 100%,rgba(255,193,7,.16),transparent)}
.photo{border-radius:60px}.card{border-radius:40px}
.mark{background:linear-gradient(rgba(255,193,7,.55),rgba(255,193,7,.55)) no-repeat 0 88%/0% 34%}
.cap div{border-radius:999px;border-width:4px;box-shadow:0 10px 0 var(--accent)}
""",
    "ent": """
:root{--bg:#150B2B;--ink:#FFF5FB;--accent:#FF4FA3;--warm:#FF4FA3;--muted:#B9A6D6;--line:#2C1C4D;--card:#22133F;--bar:#3A2766}
.scene{background:var(--bg) radial-gradient(900px 700px at 20% 15%,rgba(255,79,163,.28),transparent),radial-gradient(800px 800px at 90% 90%,rgba(120,80,255,.3),transparent)}
.tag{background:var(--accent)}.brand{color:#fff}.brand i{background:var(--accent)}
.chip{background:transparent}.card{background:var(--card);box-shadow:none}.col .b{background:var(--bar)}
.photo{box-shadow:0 0 60px rgba(255,79,163,.45)}
.mark{background:linear-gradient(rgba(255,79,163,.35),rgba(255,79,163,.35)) no-repeat 0 88%/0% 34%}
.cap div{background:#fff;color:#150B2B;border-color:#150B2B;box-shadow:12px 12px 0 var(--accent)}
""",
}

# 장면이 바뀔 때 화면 전체가 들어오는 방식 (테마별)
TRANS = {
    "basic": None,
    "alert": ('{x:-34}', '{x:0,duration:0.32,ease:"back.out(4)"}'),
    "growth": ('{y:90,opacity:0.2}', '{y:0,opacity:1,duration:0.4,ease:"power3.out"}'),
    "home": ('{yPercent:-5,opacity:0}', '{yPercent:0,opacity:1,duration:0.4,ease:"power3.out"}'),
    "tech": ('{clipPath:"inset(0% 100% 0% 0%)"}', '{clipPath:"inset(0% 0% 0% 0%)",duration:0.42,ease:"expo.out"}'),
    "life": ('{scale:0.9,opacity:0}', '{scale:1,opacity:1,duration:0.42,ease:"back.out(2)"}'),
    "ent": ('{scale:1.12,opacity:0}', '{scale:1,opacity:1,duration:0.45,ease:"power3.out"}'),
}

CSS = """
:root{--card:#fff;--bar:#C9CDD8}
.ttl-badge{display:inline-block;background:var(--warm);color:#fff;font-size:40px;font-weight:900;padding:10px 30px;border-radius:12px;margin-bottom:40px;letter-spacing:2px}
.vs{margin-top:90px;display:flex;align-items:stretch;justify-content:center;gap:0;position:relative;width:960px}
.vcard{flex:1;background:var(--card);border-radius:32px;padding:56px 24px 50px;display:flex;flex-direction:column;align-items:center;box-shadow:0 14px 34px rgba(17,24,39,.08);border:4px solid transparent}
.vcard.on{border-color:var(--accent)}
.vcard .vl{font-size:44px;font-weight:900;color:var(--muted)}
.vcard.on .vl{color:var(--accent)}
.vcard .vn{margin-top:30px;font-size:120px;font-weight:900;letter-spacing:-4px;line-height:1;white-space:nowrap;font-variant-numeric:tabular-nums}
.vcard.on .vn{color:var(--accent)}
.vcard .vn small{font-size:52px;letter-spacing:-1px;margin-left:6px}
.vcard .vsub{margin-top:30px;font-size:34px;color:var(--muted);font-weight:500}
.vsb{position:relative;z-index:2;flex:none;width:0;display:flex;align-items:center;justify-content:center}
.vsb span{position:absolute;width:130px;height:130px;border-radius:50%;background:var(--ink);color:var(--bg);font-size:54px;font-weight:900;display:flex;align-items:center;justify-content:center;font-style:italic}
.vgap{flex:none;width:40px}
.chartbox{margin-top:70px;width:960px}
.chartbox svg{width:960px;display:block;overflow:visible}
.rk{margin-top:80px;width:940px}
.rrow{display:flex;align-items:center;height:118px}
.rrow .rl{flex:none;width:200px;text-align:left;font-size:50px;font-weight:900;letter-spacing:-1px}
.rrow .rt{flex:1;position:relative;height:64px}
.rrow .rt i{position:absolute;top:0;bottom:0;border-radius:12px;background:var(--bar)}
.rrow .rt i.pos{background:var(--accent)}.rrow .rt i.neg{background:var(--warm)}
.rrow .rt i.dim{opacity:.45}
.rrow .rv{flex:none;width:210px;text-align:right;font-size:50px;font-weight:900;font-variant-numeric:tabular-nums}
.rrow .rv.pos{color:var(--accent)}.rrow .rv.neg{color:var(--warm)}
.rrow .rt i.up{background:#E5382B}.rrow .rt i.down{background:#2F6BFF}.rrow .rv.up{color:#E5382B}.rrow .rv.down{color:#2F6BFF}
.raxis{position:absolute;top:-20px;bottom:-20px;width:4px;background:var(--ink);opacity:.25}
.gwrap{margin-top:70px;position:relative;width:560px;height:560px}
.gwrap svg{width:560px;height:560px;transform:rotate(-90deg)}
.gnum{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:150px;font-weight:900;letter-spacing:-5px;font-variant-numeric:tabular-nums;color:var(--accent)}
.gnum small{font-size:70px;margin-left:4px}
"""


def esc(s):
    return H.escape(str(s), quote=False)


def dec_of(v):
    v = str(v)
    return len(v.split(".")[1]) if "." in v else 0


def fmt(v, sign=False):
    d = dec_of(v)
    f = float(v)
    s = f"{abs(f):,.{d}f}"
    if f < 0:
        return "-" + s
    return ("+" if sign and f > 0 else "") + s


def count_js(el_id, value, at, dur=0.9):
    d = dec_of(value)
    return (f'(function(){{var c={{v:0}};tl.to(c,{{v:{float(value)},duration:{dur},ease:"power2.out",onUpdate:function(){{'
            f'document.getElementById("{el_id}").textContent=c.v.toLocaleString("en-US",{{minimumFractionDigits:{d},maximumFractionDigits:{d}}});}}}},{at});}})();')


# ---------- versus ----------
def versus_html(sc, sid, title_lines):
    def card(c, n):
        on = " on" if c.get("on") else ""
        return (f'<div class="vcard{on} {sid}-vc"><div class="vl">{esc(c["label"])}</div>'
                f'<div class="vn"><span id="{sid}-n{n}">{fmt(c["value"])}</span><small>{esc(c.get("unit",""))}</small></div>'
                + (f'<div class="vsub">{esc(c["sub"])}</div>' if c.get("sub") else "") + "</div>")
    return (f'<div class="stack top">{title_lines(sc["title"], sid, "t3")}'
            f'<div class="vs">{card(sc["left"], 0)}<div class="vgap"></div><div class="vsb"><span id="{sid}-vs">VS</span></div>'
            f'<div class="vgap"></div>{card(sc["right"], 1)}</div>'
            + (f'<p class="note" id="{sid}-note">{esc(sc["note"])}</p>' if sc.get("note") else "") + "</div>")


def versus_js(sc, sid, a):
    j = [f'tl.from(".{sid}-vc",{{y:80,autoAlpha:0,duration:0.5,ease:"expo.out",stagger:0.2}},{a(0.25)});',
         f'tl.from("#{sid}-vs",{{scale:0,rotation:-90,duration:0.5,ease:"back.out(2.2)"}},{a(0.6)});',
         count_js(f"{sid}-n0", sc["left"]["value"], a(0.35), 0.8),
         count_js(f"{sid}-n1", sc["right"]["value"], a(0.55), 1.0),
         f'tl.from("#{sid}-note",{{autoAlpha:0,duration:0.4}},{a(1.2)});']
    return j


# ---------- trend (꺾은선) ----------
def _trend_geom(sc):
    pts = sc["points"]
    vals = [float(p["value"]) for p in pts]
    lo, hi = min(vals), max(vals)
    if lo > 0 and lo < (hi - lo) * 0.6:
        lo = 0.0
    if lo == hi:
        lo, hi = lo - 1, hi + 1
    pad = (hi - lo) * 0.18
    lo, hi = lo - pad, hi + pad
    W, Ht, top, bot, left, right = 960, 640, 110, 90, 70, 70
    xs = [left + (W - left - right) * i / max(1, len(pts) - 1) for i in range(len(pts))]
    ys = [top + (Ht - top - bot) * (hi - v) / (hi - lo) for v in vals]
    zero = top + (Ht - top - bot) * hi / (hi - lo) if min(vals) < 0 < max(vals) else None
    return pts, vals, xs, ys, zero, W, Ht, bot


def trend_html(sc, sid, title_lines):
    pts, vals, xs, ys, zero, W, Ht, bot = _trend_geom(sc)
    unit = sc.get("unit", "")
    path = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
    L = sum(math.hypot(xs[i + 1] - xs[i], ys[i + 1] - ys[i]) for i in range(len(xs) - 1))
    base_y = Ht - bot
    area = path + f" L{xs[-1]:.1f},{base_y} L{xs[0]:.1f},{base_y} Z"
    g = [f'<svg viewBox="0 0 {W} {Ht}" height="{Ht}">',
         f'<defs><linearGradient id="{sid}-gr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="var(--accent)" stop-opacity=".28"/>'
         f'<stop offset="1" stop-color="var(--accent)" stop-opacity="0"/></linearGradient></defs>',
         f'<line x1="40" x2="{W - 40}" y1="{base_y}" y2="{base_y}" stroke="var(--muted)" stroke-opacity=".35" stroke-width="3"/>']
    if zero is not None:
        g.append(f'<line x1="40" x2="{W - 40}" y1="{zero:.1f}" y2="{zero:.1f}" stroke="var(--ink)" stroke-opacity=".35" stroke-width="3" stroke-dasharray="10 10"/>'
                 f'<text x="{W - 40}" y="{zero - 14:.1f}" text-anchor="end" font-size="30" font-weight="700" fill="var(--muted)">0{esc(unit)}</text>')
    g.append(f'<path id="{sid}-area" d="{area}" fill="url(#{sid}-gr)" style="opacity:0"/>')
    g.append(f'<path id="{sid}-line" d="{path}" fill="none" stroke="var(--accent)" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" '
             f'style="stroke-dasharray:{L:.1f};stroke-dashoffset:{L:.1f}"/>')
    n = len(pts)
    for i, (p, x, y) in enumerate(zip(pts, xs, ys)):
        last = i == n - 1
        r = 22 if last else 14
        fill = "var(--accent)" if last else "var(--bg)"
        g.append(f'<g class="{sid}-pt" style="opacity:0">'
                 f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="var(--accent)" stroke-width="8"/>')
        lab = fmt(p["value"], sign=any(v < 0 for v in vals)) + unit
        if last:
            bw = 40 + 30 * len(lab)
            g.append(f'<rect x="{x - bw / 2:.1f}" y="{y - 120:.1f}" width="{bw}" height="78" rx="39" fill="var(--accent)"/>'
                     f'<text x="{x:.1f}" y="{y - 66:.1f}" text-anchor="middle" font-size="46" font-weight="900" fill="#fff">{esc(lab)}</text>')
        else:
            g.append(f'<text x="{x:.1f}" y="{y - 40:.1f}" text-anchor="middle" font-size="38" font-weight="700" fill="var(--muted)">{esc(lab)}</text>')
        g.append(f'<text x="{x:.1f}" y="{base_y + 62}" text-anchor="middle" font-size="36" font-weight="{900 if last else 500}" '
                 f'fill="{"var(--ink)" if last else "var(--muted)"}">{esc(p["label"])}</text></g>')
    g.append("</svg>")
    return (f'<div class="stack top">{title_lines(sc["title"], sid, "t3")}<div class="chartbox" id="{sid}-ch">{"".join(g)}</div>'
            + (f'<p class="note" id="{sid}-note">{esc(sc["note"])}</p>' if sc.get("note") else "") + "</div>")


def trend_js(sc, sid, a, d):
    pts, vals, xs, ys, zero, W, Ht, bot = _trend_geom(sc)
    L = sum(math.hypot(xs[i + 1] - xs[i], ys[i + 1] - ys[i]) for i in range(len(xs) - 1))
    fr = [(x - xs[0]) / (xs[-1] - xs[0]) if xs[-1] != xs[0] else 0 for x in xs]
    dur = min(1.6, max(0.9, d - 1.4))
    return [f'tl.from("#{sid}-ch",{{autoAlpha:0,y:30,duration:0.35,ease:"power2.out"}},{a(0.15)});',
            f'(function(){{var c={{p:0}},fr={fr},L={L:.1f};tl.to(c,{{p:1,duration:{dur:.2f},ease:"power2.inOut",onUpdate:function(){{'
            f'document.getElementById("{sid}-line").style.strokeDashoffset=(L*(1-c.p)).toFixed(1);'
            f'document.getElementById("{sid}-area").style.opacity=c.p>0.98?1:c.p*0.6;'
            f'document.querySelectorAll(".{sid}-pt").forEach(function(e,i){{e.style.opacity=c.p+0.001>=fr[i]?1:0;}});}}}},{a(0.4)});}})();',
            f'tl.from("#{sid}-note",{{autoAlpha:0,duration:0.4}},{a(0.4 + dur)});']


# ---------- rank (가로 막대) ----------
def rank_html(sc, sid, title_lines):
    items = sc["items"][:5]
    vals = [float(it["value"]) for it in items]
    mx = max(abs(v) for v in vals) or 1
    mixed = min(vals) < 0 < max(vals)
    allneg = max(vals) <= 0
    unit = sc.get("unit", "")
    rows = []
    for it, v in zip(items, vals):
        cls = ("down" if v < 0 else "up") if mixed else ("neg" if v < 0 else "pos")   # 오르내림이 섞이면 한국식 빨강↑ 파랑↓
        if mixed:
            w = 50 * abs(v) / mx
            left = 50 if v >= 0 else 50 - w
            org = "left" if v >= 0 else "right"
        elif allneg:
            w, left, org = 100 * abs(v) / mx, 100 - 100 * abs(v) / mx, "right"
        else:
            w, left, org = 100 * abs(v) / mx, 0, "left"
        dim = "" if it.get("on", True) else " dim"
        axis = '<span class="raxis" style="left:calc(50% - 2px)"></span>' if mixed else ""
        rows.append(f'<div class="rrow {sid}-r"><span class="rl">{esc(it["label"])}</span>'
                    f'<div class="rt">{axis}<i class="{cls}{dim} {sid}-rb" style="left:{left:.2f}%;width:{max(w, 1.5):.2f}%;transform-origin:{org} center"></i></div>'
                    f'<span class="rv {cls}">{esc(fmt(it["value"], sign=mixed or allneg) + unit)}</span></div>')
    return (f'<div class="stack top">{title_lines(sc["title"], sid, "t3")}<div class="rk">{"".join(rows)}</div>'
            + (f'<p class="note" id="{sid}-note">{esc(sc["note"])}</p>' if sc.get("note") else "") + "</div>")


def rank_js(sc, sid, a):
    return [f'tl.from(".{sid}-r",{{x:-60,autoAlpha:0,duration:0.4,ease:"expo.out",stagger:0.12}},{a(0.25)});',
            f'tl.from(".{sid}-rb",{{scaleX:0,duration:0.7,ease:"expo.out",stagger:0.12}},{a(0.45)});',
            f'tl.from("#{sid}-note",{{autoAlpha:0,duration:0.4}},{a(1.3)});']


# ---------- gauge (원형 비율) ----------
R_G, SW_G = 230, 56
C_G = 2 * math.pi * R_G


def gauge_html(sc, sid, title_lines):
    v = max(0.0, min(100.0, float(sc["value"])))
    return (f'<div class="stack">{title_lines(sc["title"], sid, "t3")}'
            f'<div class="gwrap" id="{sid}-g"><svg viewBox="0 0 560 560">'
            f'<circle cx="280" cy="280" r="{R_G}" fill="none" stroke="var(--bar)" stroke-width="{SW_G}"/>'
            f'<circle id="{sid}-arc" cx="280" cy="280" r="{R_G}" fill="none" stroke="var(--accent)" stroke-width="{SW_G}" stroke-linecap="round" '
            f'style="stroke-dasharray:{C_G:.1f};stroke-dashoffset:{C_G:.1f}"/></svg>'
            f'<div class="gnum"><span id="{sid}-n">0</span><small>{esc(sc.get("unit","%"))}</small></div></div>'
            + (f'<p class="desc" id="{sid}-desc">{esc(sc["desc"])}</p>' if sc.get("desc") else "") + "</div>")


def gauge_js(sc, sid, a):
    v = max(0.0, min(100.0, float(sc["value"])))
    return [f'tl.from("#{sid}-g",{{scale:0.7,autoAlpha:0,duration:0.5,ease:"back.out(1.6)"}},{a(0.2)});',
            f'(function(){{var c={{p:0}};tl.to(c,{{p:1,duration:1.1,ease:"power2.out",onUpdate:function(){{'
            f'document.getElementById("{sid}-arc").style.strokeDashoffset=({C_G:.1f}*(1-c.p*{v / 100:.4f})).toFixed(1);}}}},{a(0.4)});}})();',
            count_js(f"{sid}-n", sc["value"], a(0.4), 1.1),
            f'tl.from("#{sid}-desc",{{autoAlpha:0,y:16,duration:0.4}},{a(1.1)});']
