#!/usr/bin/env python3
"""설명용 도식 장면 (kind: "diagram") — 주제에 맞는 그림을 SVG로 그리고 시간에 따라 움직인다.

episode.json 장면 예:
{"kind": "diagram", "title": "두 줄<br><mark>제목</mark>", "note": "그림 아래 작은 설명", "say": "...",
 "diagram": {"type": "trajectory" | "angle" | "net" | "court" | "timeline", ...}}

type 별 항목 (단위: m, km/h, 도, 초당 회전수 rps. 톱스핀 +, 슬라이스 -)
- trajectory: 옆에서 본 공 궤적(공기 저항·회전 반영 계산). 네트·베이스라인 표시, 높이는 자동 확대(확대 배율 표시)
    "shots": [{"speed_kmh":108, "angle":4.0, "spin":0, "height":1.0, "label":"무회전", "on":false, "clear":true}],
    "windows": [{"speed_kmh":108, "spin":20, "height":1.0, "label":"6.4°", "on":true}]   # 네트~베이스라인 사이 출발 각도 창(경계 궤적 2개+부채꼴)
    "hit_x": 0 (치는 위치, 내 베이스라인=0, 뒤로 물러나면 음수)
- angle: 각도 그림. "subject": "racket"(옆에서 본 라켓 면) | "arrow"(출발 방향 화살표)
    "angle": 10, "ref": "vertical"|"horizontal", "dir": "open"|"closed"(racket) / "up"|"down"(arrow),
    "label": "라켓 면이 열린 각도", "out": true(racket: 공이 나가는 방향 화살표), "ground": true
- net: 네트를 정면에서 본 그림(가운데 0.914m, 포스트 1.07m, 차이 표시). "ball": true 면 가운데로 넘어가는 공
- court: 위에서 본 코트. "half": "far"|"near"|없음(전체),
    "shots": [{"from":[x,y], "to":[x,y], "label":"크로스", "on":true, "dash":false}],
    "players": [{"at":[x,y], "label":"나"}], "zones": [{"rect":[x0,y0,x1,y1], "label":"...", "on":true}]
    좌표: x = 왼쪽 복식 사이드라인에서 오른쪽으로 0~10.97, y = 내 베이스라인 0 ~ 상대 베이스라인 23.77
- timeline: 시간 막대. "total": 600, "unit": "ms", "marks": [{"t":152, "label":"스플릿 착지", "on":false}]
"""
import html as H
import json
import math

W, HH = 960, 980
ACC, WARM, INK, MUT, LINE = "var(--accent)", "var(--warm)", "var(--ink)", "var(--muted)", "var(--muted)"

# ---------- 공 궤적 계산 (공기 저항 + 마그누스) ----------
M_, R_, RHO, CD, G = 0.057, 0.033, 1.21, 0.55, 9.81
NET_X, BASE_X, NET_H, POST_H = 11.885, 23.77, 0.914, 1.07


def fly(v, ang, spin=0.0, h=1.0, x0=0.0, dt=0.002):
    vx, vy = v * math.cos(math.radians(ang)), v * math.sin(math.radians(ang))
    x, y, pts = x0, h, [(x0, h)]
    w = 2 * math.pi * abs(spin)
    k = 0.5 * RHO * math.pi * R_ * R_ / M_
    sg = 1 if spin > 0 else -1
    while y > 0 and x < 30 and len(pts) < 20000:
        s = math.hypot(vx, vy)
        cl = 0 if spin == 0 else 1 / (2 + s / (R_ * w))
        ax = -k * CD * s * vx + sg * k * cl * s * vy
        ay = -G - k * CD * s * vy - sg * k * cl * s * vx
        vx, vy = vx + ax * dt, vy + ay * dt
        x, y = x + vx * dt, y + vy * dt
        pts.append((x, max(y, 0)))
    return pts


def y_at(pts, X):
    for (a, b), (c, d) in zip(pts, pts[1:]):
        if a <= X <= c:
            return b + (d - b) * (X - a) / (c - a)
    return None


def window(v, spin, h=1.0, x0=0.0):
    f = lambda a: (y_at(fly(v, a, spin, h, x0), NET_X) or -1) - NET_H
    lo, hi = -10.0, 35.0
    for _ in range(36):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if f(m) > 0 else (m, hi)
    amin = hi
    g = lambda a: fly(v, a, spin, h, x0)[-1][0] - BASE_X
    lo, hi = amin, 50.0
    for _ in range(36):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if g(m) < 0 else (lo, m)
    return amin, lo


def speed(d):
    return d["speed_ms"] if "speed_ms" in d else d.get("speed_kmh", 100) / 3.6


# ---------- SVG 도우미 ----------
def esc(s):
    return H.escape(str(s), quote=True)


def txt(x, y, s, size=34, color=INK, anchor="middle", weight=700, id_=None, extra=""):
    i = f' id="{id_}"' if id_ else ""
    return (f'<text{i} x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" style="font-size:{size}px;font-weight:{weight};fill:{color};'
            f'paint-order:stroke;stroke:var(--bg);stroke-width:8px;stroke-linejoin:round"{extra}>{esc(s)}</text>')


class Anim:
    """요소별 등장 구간(0~1 전체 진행도 기준)을 모아 JS 로 넘긴다."""

    def __init__(self, sid):
        self.sid, self.n, self.items, self.texts = sid, 0, [], []

    def id(self):
        self.n += 1
        return f"{self.sid}-d{self.n}"

    def add(self, **kw):
        self.items.append(kw)

    def t(self, *a, **k):
        self.texts.append(str(a[2]))
        return txt(*a, **k)


def path_len(pts):
    return sum(math.hypot(c - a, d - b) for (a, b), (c, d) in zip(pts, pts[1:]))


def poly_d(pts):
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def sample(pts, n=70):
    if len(pts) <= n:
        return pts
    step = (len(pts) - 1) / (n - 1)
    return [pts[round(i * step)] for i in range(n)]


def arrow_head(x1, y1, x2, y2, size=26):
    a = math.atan2(y2 - y1, x2 - x1)
    p1 = (x2 - size * math.cos(a - 0.45), y2 - size * math.sin(a - 0.45))
    p2 = (x2 - size * math.cos(a + 0.45), y2 - size * math.sin(a + 0.45))
    return f"M{p1[0]:.1f},{p1[1]:.1f} L{x2:.1f},{y2:.1f} L{p2[0]:.1f},{p2[1]:.1f}"


# ---------- 1) 궤적 ----------
def d_trajectory(cfg, an):
    x0 = cfg.get("hit_x", 0.0)
    runs = []   # (pts_m, style)
    for s in cfg.get("shots", []):
        pts = fly(speed(s), s["angle"], s.get("spin", 0), s.get("height", 1.0), x0)
        runs.append({"pts": pts, "on": s.get("on", False), "label": s.get("label", ""), "clear": s.get("clear", False), "dash": s.get("dash", False), "at": s.get("at")})
    wins = []
    for wd in cfg.get("windows", []):
        v, sp, h = speed(wd), wd.get("spin", 0), wd.get("height", 1.0)
        a0, a1 = window(v, sp, h, x0)
        lo = {"pts": fly(v, a0, sp, h, x0), "on": wd.get("on", False), "label": "", "clear": False, "dash": True}
        hi = {"pts": fly(v, a1, sp, h, x0), "on": wd.get("on", False), "label": wd.get("name", ""), "clear": False, "dash": True}
        wins.append({"lo": lo, "hi": hi, "label": wd.get("label", f"약 {a1 - a0:.1f}°"), "on": wd.get("on", False)})
    allp = [p for r in runs for p in r["pts"]] + [p for w_ in wins for r in (w_["lo"], w_["hi"]) for p in r["pts"]]
    xmin = min(x0, 0) - 0.6
    xmax = max(BASE_X + 1.2, max(p[0] for p in allp) + 0.5) if allp else BASE_X + 1.2
    hmax = max([p[1] for p in allp] + [POST_H, 1.5])
    L, Rm, gy = 50, 30, HH - 170
    sx = (W - L - Rm) / (xmax - xmin)
    sy = min(sx * 5, (gy - 110) / hmax)
    nleg = len(wins) + sum(1 for r in runs if r["label"] and cfg.get("legend"))
    used_h = hmax * sy + 60 + 130 + nleg * 58
    gy = min(HH - 170, (HH + used_h) / 2 - 130)
    ex = sy / sx
    X = lambda m: L + (m - xmin) * sx
    Y = lambda m: gy - m * sy
    o = []
    fid = an.id()
    o.append(f'<g id="{fid}">'
             f'<line x1="{X(xmin):.1f}" y1="{gy}" x2="{X(xmax):.1f}" y2="{gy}" style="stroke:{LINE};stroke-width:6;stroke-linecap:round"/>'
             f'<rect x="{X(0):.1f}" y="{gy}" width="{(BASE_X) * sx:.1f}" height="14" rx="4" style="fill:{MUT};opacity:.35"/>'
             f'<line x1="{X(NET_X):.1f}" y1="{gy}" x2="{X(NET_X):.1f}" y2="{Y(NET_H):.1f}" style="stroke:{INK};stroke-width:8;stroke-linecap:round"/>'
             f'<line x1="{X(NET_X) - 10:.1f}" y1="{Y(NET_H):.1f}" x2="{X(NET_X) + 10:.1f}" y2="{Y(NET_H):.1f}" style="stroke:{INK};stroke-width:8;stroke-linecap:round"/>'
             f'<line x1="{X(BASE_X):.1f}" y1="{gy - 18}" x2="{X(BASE_X):.1f}" y2="{gy + 22}" style="stroke:{INK};stroke-width:6"/>'
             f'<line x1="{X(0):.1f}" y1="{gy - 18}" x2="{X(0):.1f}" y2="{gy + 22}" style="stroke:{INK};stroke-width:6"/>'
             + an.t(X(NET_X), gy + 62, "네트", 30, MUT)
             + an.t(X(BASE_X), gy + 62, "베이스라인", 30, MUT)
             + an.t(X(0) + 6, gy + 62, "치는 곳", 30, MUT)
             + an.t(W - 10, gy + 120, f"높이 약 {ex:.0f}배 확대", 24, MUT, "end", 500)
             + "</g>")
    an.add(k="fade", id=fid, a=0.0, b=0.12)
    hx, hy = X(x0), Y(runs[0]["pts"][0][1] if runs else (wins[0]["lo"]["pts"][0][1] if wins else 1.0))
    o.append(f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="12" style="fill:{INK}"/>')

    seq = []
    for w_ in wins:
        seq += [("run", w_["lo"]), ("run", w_["hi"]), ("wedge", w_)]
    seq += [("run", r) for r in runs]
    n = max(1, len(seq))
    span = 0.85 / n
    for j, (kind, r) in enumerate(seq):
        a, b = 0.12 + j * span, 0.12 + (j + 1) * span
        if kind == "run":
            sp = [(X(p[0]), Y(p[1])) for p in r["pts"]]
            sp = sample(sp, 160)
            col = ACC if r["on"] else MUT
            pid, bid, lid = an.id(), an.id(), an.id()
            ln = path_len(sp)
            dash = "stroke-dasharray:4 0;" if not r["dash"] else ""
            o.append(f'<path id="{pid}" d="{poly_d(sp)}" style="fill:none;stroke:{col};stroke-width:{8 if r["on"] else 6};'
                     f'stroke-linecap:round;stroke-dasharray:{ln:.1f};stroke-dashoffset:{ln:.1f};{"" if not r["dash"] else ""}"/>')
            o.append(f'<circle id="{bid}" cx="{sp[0][0]:.1f}" cy="{sp[0][1]:.1f}" r="14" style="fill:#D7F24A;stroke:#0E1A2B;stroke-width:3;opacity:0"/>')
            an.add(k="draw", id=pid, len=round(ln, 1), a=a, b=b - span * 0.15)
            an.add(k="ball", id=bid, pts=[[round(x, 1), round(y, 1)] for x, y in sample(sp, 60)], a=a, b=b - span * 0.15)
            if r["label"]:
                top = min(sp, key=lambda p: p[1])
                end = sp[-1]
                lx, ly = (top[0], top[1] - 26) if r.get("at") != "end" else (end[0], end[1] - 30)
                o.append(f'<g id="{lid}" style="opacity:0">' + an.t(lx, ly, r["label"], 36, col) + "</g>")
                an.add(k="fade", id=lid, a=b - span * 0.3, b=b)
            if r["clear"]:
                yn = y_at(r["pts"], NET_X)
                if yn is not None:
                    cid = an.id()
                    c = yn - NET_H
                    o.append(f'<g id="{cid}" style="opacity:0"><line x1="{X(NET_X) + 22:.1f}" y1="{Y(NET_H):.1f}" x2="{X(NET_X) + 22:.1f}" y2="{Y(yn):.1f}" '
                             f'style="stroke:{WARM};stroke-width:5"/>' + an.t(X(NET_X) + 36, (Y(NET_H) + Y(yn)) / 2 + 12, f"네트 위 약 {c:.1f}m", 30, WARM, "start") + "</g>")
                    an.add(k="fade", id=cid, a=b - span * 0.3, b=b)
        else:
            w_ = r
            p_lo, p_hi = w_["lo"]["pts"], w_["hi"]["pts"]
            def dirang(p):
                q = p[min(len(p) - 1, 40)]
                return math.atan2(Y(q[1]) - Y(p[0][1]), X(q[0]) - X(p[0][0]))
            a_lo, a_hi = dirang(p_lo), dirang(p_hi)
            rr = 210 + 70 * wins.index(w_)
            cx, cy = X(p_lo[0][0]), Y(p_lo[0][1])
            col = ACC if w_["on"] else MUT
            pts = [(cx, cy)] + [(cx + rr * math.cos(a_hi + (a_lo - a_hi) * t / 20), cy + rr * math.sin(a_hi + (a_lo - a_hi) * t / 20)) for t in range(21)]
            wid = an.id()
            mid = (a_lo + a_hi) / 2
            li = wins.index(w_)
            ly = gy - hmax * sy - 60 - (len(wins) - li) * 58 + 20
            o.append(f'<g id="{wid}" style="opacity:0"><path d="{poly_d(pts)} Z" style="fill:{col};opacity:.28;stroke:{col};stroke-width:4"/>'
                     f'<line x1="60" y1="{ly - 12:.1f}" x2="120" y2="{ly - 12:.1f}" style="stroke:{col};stroke-width:8;stroke-linecap:round"/>'
                     + an.t(140, ly, w_["label"], 44, col, "start", 900) + "</g>")
            an.add(k="fade", id=wid, a=a, b=b)
    return "".join(o)


# ---------- 2) 각도 ----------
def d_angle(cfg, an):
    ang = float(cfg["angle"])
    subj = cfg.get("subject", "racket")
    cx, cy = W * 0.42, HH * 0.47
    o = []
    gy = HH - 190
    if cfg.get("ground", True):
        gid = an.id()
        o.append(f'<g id="{gid}"><line x1="40" y1="{gy}" x2="{W - 40}" y2="{gy}" style="stroke:{LINE};stroke-width:6"/>'
                 + an.t(W - 50, gy + 50, "지면", 30, MUT, "end") + "</g>")
        an.add(k="fade", id=gid, a=0, b=0.1)
    if subj == "racket":
        ref = cfg.get("ref", "vertical")
        sign = -1 if cfg.get("dir", "open") == "open" else 1     # 공은 오른쪽(네트)으로. 열림 = 윗부분이 뒤로
        rid, refid, arcid, lid = an.id(), an.id(), an.id(), an.id()
        o.append(f'<line id="{refid}" x1="{cx}" y1="{cy - 330}" x2="{cx}" y2="{gy}" style="stroke:{MUT};stroke-width:4;stroke-dasharray:14 12;opacity:0"/>')
        an.add(k="fade", id=refid, a=0.05, b=0.2)
        racket = (f'<g id="{rid}"><rect x="{cx - 15}" y="{cy - 300}" width="30" height="330" rx="15" style="fill:{INK}"/>'
                  f'<rect x="{cx - 9}" y="{cy + 20}" width="18" height="230" rx="6" style="fill:{MUT}"/>'
                  f'<rect x="{cx - 12}" y="{cy + 150}" width="24" height="110" rx="8" style="fill:{INK}"/></g>')
        o.append(racket)
        an.add(k="rot", id=rid, cx=cx, cy=cy, deg=sign * ang, a=0.2, b=0.55)
        # 각도 호 (세로 기준선과 라켓 윗부분 사이)
        an.add(k="arc", id=arcid, cx=cx, cy=cy, r=230, a0=-90, a1=-90 + sign * ang, a=0.2, b=0.55)
        o.append(f'<path id="{arcid}" d="" style="fill:none;stroke:{ACC};stroke-width:8;stroke-linecap:round"/>')
        lab = cfg.get("label", "")
        o.append(f'<g id="{lid}" style="opacity:0">' + an.t(cx + (150 if sign > 0 else -150), cy - 300, f"{ang:g}°", 64, ACC, "middle", 900)
                 + (an.t(cx + (150 if sign > 0 else -150), cy - 250, lab, 32, INK) if lab else "") + "</g>")
        an.add(k="fade", id=lid, a=0.5, b=0.62)
        bid = an.id()
        o.append(f'<circle id="{bid}" cx="{cx + 50}" cy="{cy - 120}" r="34" style="fill:#D7F24A;stroke:#0E1A2B;stroke-width:4;opacity:0"/>')
        if cfg.get("out", True):
            # 공이 나가는 방향 (면에 수직, 단순화)
            sx_, sy_ = cx + 50, cy - 120
            ex_, ey_ = sx_ + 360 * math.cos(math.radians(ang)) , sy_ + (-1 if sign < 0 else 1) * 360 * math.sin(math.radians(ang))
            oid, olid = an.id(), an.id()
            ln = math.hypot(ex_ - sx_, ey_ - sy_)
            o.append(f'<path id="{oid}" d="M{sx_:.1f},{sy_:.1f} L{ex_:.1f},{ey_:.1f} {arrow_head(sx_, sy_, ex_, ey_, 34)}" '
                     f'style="fill:none;stroke:{WARM};stroke-width:9;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:{ln + 80:.0f};stroke-dashoffset:{ln + 80:.0f}"/>')
            o.append(f'<g id="{olid}" style="opacity:0">' + an.t(ex_ - 10, ey_ + (60 if sign > 0 else -36), cfg.get("out_label", "공이 나가는 방향"), 32, WARM, "end") + "</g>")
            an.add(k="draw", id=oid, len=round(ln + 80), a=0.62, b=0.85)
            an.add(k="fade", id=olid, a=0.8, b=0.9)
            an.add(k="move", id=bid, x0=cx + 300, y0=cy - 120, x1=cx + 50, y1=cy - 120, a=0.55, b=0.62, x2=ex_, y2=ey_, a2=0.62, b2=0.92)
    else:   # arrow: 출발 각도
        up = -1 if cfg.get("dir", "up") == "up" else 1
        exg = float(cfg.get("exaggerate", 1))
        ang_true, ang = ang, ang * exg
        ox, oy = 150, gy - 160
        rid, arcid, lid = an.id(), an.id(), an.id()
        o.append(f'<line x1="{ox}" y1="{oy}" x2="{W - 60}" y2="{oy}" style="stroke:{MUT};stroke-width:4;stroke-dasharray:14 12"/>')
        L_ = 620
        o.append(f'<g id="{rid}"><path d="M{ox},{oy} L{ox + L_},{oy} {arrow_head(ox, oy, ox + L_, oy, 40)}" style="fill:none;stroke:{ACC};stroke-width:12;stroke-linecap:round;stroke-linejoin:round"/></g>')
        an.add(k="rot", id=rid, cx=ox, cy=oy, deg=up * ang, a=0.15, b=0.55)
        o.append(f'<path id="{arcid}" d="" style="fill:none;stroke:{WARM};stroke-width:8;stroke-linecap:round"/>')
        an.add(k="arc", id=arcid, cx=ox, cy=oy, r=330, a0=0, a1=up * ang, a=0.15, b=0.55)
        mid = math.radians(up * ang / 2)
        o.append(f'<g id="{lid}" style="opacity:0">' + an.t(ox + L_ + 30, oy + L_ * math.sin(math.radians(up * ang)) + 20, f"{ang_true:g}°", 64, ACC, "start", 900)
                 + (an.t(ox + 20, oy + 70, cfg.get("label", ""), 32, INK, "start") if cfg.get("label") else "") + "</g>")
        an.add(k="fade", id=lid, a=0.5, b=0.62)
        if cfg.get("main_label"):
            ml = an.id()
            o.append(f'<g id="{ml}" style="opacity:0">' + an.t(ox + L_ * math.cos(math.radians(ang)) - 10, oy + up * L_ * math.sin(math.radians(ang)) - 50, cfg["main_label"], 34, ACC, "end", 900) + "</g>")
            an.add(k="fade", id=ml, a=0.5, b=0.62)
        gh = cfg.get("ghost")
        if gh:
            ga = float(gh["angle"]) * exg
            gid2 = an.id()
            gx, gy2 = ox + L_ * math.cos(math.radians(ga)), oy + up * L_ * math.sin(math.radians(ga))
            o.append(f'<g id="{gid2}" style="opacity:0"><path d="M{ox},{oy} L{gx:.1f},{gy2:.1f} {arrow_head(ox, oy, gx, gy2, 40)}" style="fill:none;stroke:{WARM};stroke-width:10;stroke-linecap:round;stroke-linejoin:round"/>'
                     + an.t(gx + 30, gy2 + 22, f'{gh["angle"]:g}°', 56, WARM, "start", 900)
                     + an.t(gx - 10, gy2 + 70, gh.get("label", ""), 34, WARM, "end", 900) + "</g>")
            an.add(k="fade", id=gid2, a=0.66, b=0.8)
        if exg != 1:
            o.append(an.t(W - 20, gy + 120, f"각도 {exg:g}배 확대", 24, MUT, "end", 500))
        o.append(f'<circle cx="{ox}" cy="{oy}" r="22" style="fill:#D7F24A;stroke:#0E1A2B;stroke-width:4"/>')
    return "".join(o)


# ---------- 3) 네트 정면 ----------
def d_net(cfg, an):
    span = 12.8
    L, Rm, gy = 50, 50, HH - 230
    sx = (W - L - Rm) / span
    sy = min(sx * 5, 600 / POST_H)
    ex = sy / sx
    X = lambda m: L + m * sx
    Y = lambda m: gy - m * sy
    top = [(X(t * span / 40), Y(NET_H + (POST_H - NET_H) * ((t - 20) / 20) ** 2)) for t in range(41)]
    o = []
    nid, gid = an.id(), an.id()
    mesh = "".join(f'<line x1="{X(i * span / 32):.1f}" y1="{gy}" x2="{X(i * span / 32):.1f}" y2="{y:.1f}" style="stroke:{MUT};stroke-width:2;opacity:.45"/>'
                   for i, (_, y) in enumerate(top[::40 // 32 if 40 // 32 else 1][:33]))
    o.append(f'<g id="{gid}"><line x1="20" y1="{gy}" x2="{W - 20}" y2="{gy}" style="stroke:{LINE};stroke-width:6"/></g>')
    an.add(k="fade", id=gid, a=0, b=0.08)
    rows = "".join(f'<line x1="{X(0):.1f}" y1="{Y(h_):.1f}" x2="{X(span):.1f}" y2="{Y(h_):.1f}" style="stroke:{MUT};stroke-width:2;opacity:.35"/>' for h_ in (0.2, 0.4, 0.6, 0.8))
    o.append(f'<g id="{nid}" style="opacity:0">{rows}'
             + "".join(f'<line x1="{X(k * span / 24):.1f}" y1="{gy}" x2="{X(k * span / 24):.1f}" y2="{top[round(k * 40 / 24)][1]:.1f}" style="stroke:{MUT};stroke-width:2;opacity:.4"/>' for k in range(25))
             + f'<path d="{poly_d(top)}" style="fill:none;stroke:{INK};stroke-width:12;stroke-linecap:round"/>'
             f'<rect x="{X(0) - 10:.1f}" y="{Y(POST_H) - 6:.1f}" width="20" height="{POST_H * sy + 6:.1f}" rx="6" style="fill:{INK}"/>'
             f'<rect x="{X(span) - 10:.1f}" y="{Y(POST_H) - 6:.1f}" width="20" height="{POST_H * sy + 6:.1f}" rx="6" style="fill:{INK}"/>'
             f'<rect x="{X(span / 2) - 9:.1f}" y="{Y(NET_H):.1f}" width="18" height="{NET_H * sy:.1f}" style="fill:{INK};opacity:.9"/></g>')
    an.add(k="fade", id=nid, a=0.05, b=0.25)
    # 치수
    d1, d2, d3 = an.id(), an.id(), an.id()
    o.append(f'<g id="{d1}" style="opacity:0"><line x1="{X(0) + 40:.1f}" y1="{gy}" x2="{X(0) + 40:.1f}" y2="{Y(POST_H):.1f}" style="stroke:{MUT};stroke-width:4"/>'
             + an.t(X(0) + 60, Y(POST_H) - 24, "1.07m", 40, INK, "start", 900) + an.t(X(0) + 60, Y(POST_H) - 70, "포스트", 30, MUT, "start") + "</g>")
    o.append(f'<g id="{d2}" style="opacity:0"><line x1="{X(span / 2) + 40:.1f}" y1="{gy}" x2="{X(span / 2) + 40:.1f}" y2="{Y(NET_H):.1f}" style="stroke:{ACC};stroke-width:5"/>'
             + an.t(X(span / 2) + 60, Y(NET_H) + 60, "0.914m", 44, ACC, "start", 900) + an.t(X(span / 2) + 60, Y(NET_H) + 100, "가운데", 28, MUT, "start") + "</g>")
    o.append(f'<g id="{d3}" style="opacity:0"><line x1="{X(span / 2) - 90:.1f}" y1="{Y(POST_H):.1f}" x2="{X(span / 2) + 90:.1f}" y2="{Y(POST_H):.1f}" style="stroke:{WARM};stroke-width:4;stroke-dasharray:10 8"/>'
             f'<line x1="{X(span / 2) - 60:.1f}" y1="{Y(POST_H):.1f}" x2="{X(span / 2) - 60:.1f}" y2="{Y(NET_H):.1f}" style="stroke:{WARM};stroke-width:6"/>'
             + an.t(X(span / 2) - 60, Y(POST_H) - 40, cfg.get("diff_label", "약 15cm 낮음"), 44, WARM, "middle", 900) + "</g>")
    an.add(k="fade", id=d1, a=0.25, b=0.35)
    an.add(k="fade", id=d2, a=0.38, b=0.48)
    an.add(k="fade", id=d3, a=0.52, b=0.62)
    o.append(an.t(W - 20, gy + 120, f"높이 약 {ex:.0f}배 확대", 24, MUT, "end", 500))
    if cfg.get("ball", True):
        bid = an.id()
        o.append(f'<circle id="{bid}" cx="0" cy="0" r="26" style="fill:#D7F24A;stroke:#0E1A2B;stroke-width:4;opacity:0"/>')
        pts = [[round(X(span / 2 - 1.8 + 3.6 * t / 30), 1), round(Y(NET_H + 0.12) - 130 * math.sin(math.pi * t / 30), 1)] for t in range(31)]
        an.add(k="ball", id=bid, pts=pts, a=0.68, b=0.92)
    return "".join(o)


# ---------- 4) 코트 (위에서) ----------
def d_court(cfg, an):
    half = cfg.get("half")
    y0m, y1m = (NET_X, BASE_X) if half == "far" else ((0, NET_X) if half == "near" else (0, BASE_X))
    pad = 1.2
    s = min((W - 60) / (10.97 + 2 * pad), (HH - 40) / (y1m - y0m + 2 * pad))
    cw = 10.97 * s
    ox = (W - cw) / 2
    X = lambda m: ox + m * s
    Y = lambda m: (HH - 20) - (m - y0m + pad) * s     # 내 쪽이 아래
    o = []
    cid = an.id()
    ln = lambda x1, y1, x2, y2, w=5, c=INK: f'<line x1="{X(x1):.1f}" y1="{Y(y1):.1f}" x2="{X(x2):.1f}" y2="{Y(y2):.1f}" style="stroke:{c};stroke-width:{w};stroke-linecap:round"/>'
    g = [f'<rect x="{X(0):.1f}" y="{Y(y1m):.1f}" width="{cw:.1f}" height="{(y1m - y0m) * s:.1f}" style="fill:#2B5A8A;opacity:.35"/>']
    for x in (0, 1.37, 9.6, 10.97):
        g.append(ln(x, y0m, x, y1m))
    for yb in (0, BASE_X):
        if y0m <= yb <= y1m:
            g.append(ln(0, yb, 10.97, yb))
    for ys in (NET_X - 6.40, NET_X + 6.40):
        if y0m <= ys <= y1m:
            g.append(ln(1.37, ys, 9.6, ys))
    g.append(ln(5.485, max(y0m, NET_X - 6.4), 5.485, min(y1m, NET_X + 6.4)))
    if y0m <= NET_X <= y1m:
        g.append(ln(-0.9, NET_X, 11.87, NET_X, 9, "var(--muted)"))
    o.append(f'<g id="{cid}">{"".join(g)}</g>')
    an.add(k="fade", id=cid, a=0, b=0.1)
    for z in cfg.get("zones", []):
        zid = an.id()
        x0_, y0_, x1_, y1_ = z["rect"]
        col = ACC if z.get("on", True) else MUT
        o.append(f'<g id="{zid}" style="opacity:0"><rect x="{X(min(x0_, x1_)):.1f}" y="{Y(max(y0_, y1_)):.1f}" width="{abs(x1_ - x0_) * s:.1f}" height="{abs(y1_ - y0_) * s:.1f}" '
                 f'style="fill:{col};opacity:.3;stroke:{col};stroke-width:4"/>'
                 + (an.t(X((x0_ + x1_) / 2), Y((y0_ + y1_) / 2) + 12, z["label"], 34, INK, "middle", 900) if z.get("label") else "") + "</g>")
        an.add(k="fade", id=zid, a=0.1, b=0.22)
    for p in cfg.get("players", []):
        pid = an.id()
        x, y = p["at"]
        o.append(f'<g id="{pid}" style="opacity:0"><circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="24" style="fill:{WARM if p.get("on") else INK};stroke:#0E1A2B;stroke-width:4"/>'
                 + an.t(X(x), Y(y) + 64, p.get("label", ""), 30, INK) + "</g>")
        an.add(k="fade", id=pid, a=0.12, b=0.22)
    shots = cfg.get("shots", [])
    span = 0.72 / max(1, len(shots))
    for j, sh in enumerate(shots):
        a, b = 0.22 + j * span, 0.22 + (j + 1) * span
        (x1, y1), (x2, y2) = sh["from"], sh["to"]
        col = ACC if sh.get("on", True) else MUT
        sx1, sy1, sx2, sy2 = X(x1), Y(y1), X(x2), Y(y2)
        ln_ = math.hypot(sx2 - sx1, sy2 - sy1)
        aid, bid, lid = an.id(), an.id(), an.id()
        dash = ";stroke-dasharray:18 14" if sh.get("dash") else ""
        o.append(f'<path id="{aid}" d="M{sx1:.1f},{sy1:.1f} L{sx2:.1f},{sy2:.1f} {arrow_head(sx1, sy1, sx2, sy2, 30)}" '
                 f'style="fill:none;stroke:{col};stroke-width:8;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:{ln_ + 90:.0f};stroke-dashoffset:{ln_ + 90:.0f}"/>')
        an.add(k="draw", id=aid, len=round(ln_ + 90), a=a, b=b - span * 0.2)
        o.append(f'<circle id="{bid}" cx="{sx1:.1f}" cy="{sy1:.1f}" r="16" style="fill:#D7F24A;stroke:#0E1A2B;stroke-width:3;opacity:0"/>')
        an.add(k="ball", id=bid, pts=[[round(sx1 + (sx2 - sx1) * t / 20, 1), round(sy1 + (sy2 - sy1) * t / 20, 1)] for t in range(21)], a=a, b=b - span * 0.2)
        if sh.get("label"):
            mx, my = (sx1 + sx2) / 2, (sy1 + sy2) / 2
            off = 24 if sx2 >= sx1 else -24
            o.append(f'<g id="{lid}" style="opacity:0">' + an.t(mx + off, my, sh["label"], 36, col, "start" if off > 0 else "end", 900) + "</g>")
            an.add(k="fade", id=lid, a=b - span * 0.3, b=b)
    return "".join(o)


# ---------- 5) 시간 막대 ----------
def d_timeline(cfg, an):
    tot = float(cfg["total"])
    unit = cfg.get("unit", "ms")
    L, Rm, y = 80, 80, HH * 0.5
    X = lambda t: L + (W - L - Rm) * t / tot
    o = []
    bid, fid = an.id(), an.id()
    o.append(f'<rect x="{L}" y="{y - 22}" width="{W - L - Rm}" height="44" rx="22" style="fill:{MUT};opacity:.25"/>')
    o.append(f'<rect id="{fid}" x="{L}" y="{y - 22}" width="0" height="44" rx="22" style="fill:{ACC}"/>')
    an.add(k="width", id=fid, w=W - L - Rm, a=0.05, b=0.9)
    o.append(an.t(L, y + 90, f"0", 30, MUT) + an.t(W - Rm, y + 90, f"{tot:g}{unit}", 30, MUT))
    marks = cfg.get("marks", [])
    for j, m in enumerate(marks):
        mid = an.id()
        x = X(m["t"])
        up = j % 2 == 0
        col = WARM if m.get("on") else INK
        ty = y - 120 if up else y + 150
        o.append(f'<g id="{mid}" style="opacity:0"><line x1="{x:.1f}" y1="{y - 40:.1f}" x2="{x:.1f}" y2="{y + 40:.1f}" style="stroke:{col};stroke-width:6"/>'
                 + an.t(x, ty, f'{m["t"]:g}{unit}', 40, col, "middle", 900) + an.t(x, ty + 44, m.get("label", ""), 30, INK) + "</g>")
        an.add(k="fade", id=mid, a=0.05 + 0.85 * m["t"] / tot - 0.02, b=0.05 + 0.85 * m["t"] / tot + 0.06)
    return "".join(o)


TYPES = {"trajectory": d_trajectory, "angle": d_angle, "net": d_net, "court": d_court, "timeline": d_timeline}

JS_RUNTIME = r"""
function DG(p, items){
  function sm(a,b){var q=(p-a)/(b-a);q=Math.max(0,Math.min(1,q));return q*q*(3-2*q);}
  items.forEach(function(it){
    var el=document.getElementById(it.id); if(!el) return; var e=sm(it.a,it.b);
    if(it.k==='fade'){el.style.opacity=e;}
    else if(it.k==='draw'){el.style.strokeDashoffset=(it.len*(1-e))+'px';}
    else if(it.k==='width'){el.setAttribute('width',it.w*e);}
    else if(it.k==='rot'){el.setAttribute('transform','rotate('+(it.deg*e)+' '+it.cx+' '+it.cy+')');}
    else if(it.k==='arc'){
      if(e<=0){el.setAttribute('d','');return;}
      var a0=it.a0*Math.PI/180, a1=(it.a0+(it.a1-it.a0)*e)*Math.PI/180, n=24, d='';
      for(var i=0;i<=n;i++){var t=a0+(a1-a0)*i/n;d+=(i?'L':'M')+(it.cx+it.r*Math.cos(t)).toFixed(1)+','+(it.cy+it.r*Math.sin(t)).toFixed(1);}
      el.setAttribute('d',d);}
    else if(it.k==='ball'){
      if(p<it.a){el.style.opacity=0;return;}
      var n=it.pts.length-1, f=e*n, i=Math.min(n-1,Math.floor(f)), r=f-i;
      var x=it.pts[i][0]+(it.pts[i+1][0]-it.pts[i][0])*r, y=it.pts[i][1]+(it.pts[i+1][1]-it.pts[i][1])*r;
      el.setAttribute('cx',x); el.setAttribute('cy',y); el.style.opacity=(p>it.b+0.04)?0.0:1;}
    else if(it.k==='move'){
      if(p<it.a){el.style.opacity=0;return;}
      el.style.opacity=1; var x,y;
      if(p<=it.b){x=it.x0+(it.x1-it.x0)*e;y=it.y0+(it.y1-it.y0)*e;}
      else{var q=Math.max(0,Math.min(1,(p-it.a2)/(it.b2-it.a2)));x=it.x1+(it.x2-it.x1)*q;y=it.y1+(it.y2-it.y1)*q;}
      el.setAttribute('cx',x); el.setAttribute('cy',y);}
  });
}
"""


def build(sc, sid):
    """-> (svg html, items list, 화면 글자들)"""
    cfg = sc["diagram"]
    an = Anim(sid)
    body = TYPES[cfg["type"]](cfg, an)
    svg = f'<svg class="dg" id="{sid}-svg" viewBox="0 0 {W} {HH}" width="{W}" height="{HH}" style="overflow:visible">{body}</svg>'
    return svg, an.items, " ".join(an.texts)


def items_json(items):
    return json.dumps(items, ensure_ascii=False, separators=(",", ":"))
