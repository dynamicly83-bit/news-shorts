#!/usr/bin/env python3
"""잠행 도적 롱폼(28문장)·쇼츠(8문장). 사냥꾼편과 같은 디자인: 게임 장면 전체 화면, 판 없이 흰 글씨 + 노랑.
사용: render.py long|short out.mp4 · render.py pv long|short [번호...]"""
import cv2, json, os, sys
J = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, J + "/../game-wowf-magemana-long")
import render as m
from render import *
J = os.path.dirname(os.path.abspath(__file__)); OUT = m.OUT = "/tmp/ro"; os.makedirs(OUT, exist_ok=True)
LN = json.load(open(J + "/voice.json"))["lines"]; NL = 28
_F = {w: functools.lru_cache(None)(lambda z, w=w: ImageFont.truetype(f"{m.RT}/assets/fonts/Pretendard-{w}.otf", int(z * SS))) for w in ("Medium", "SemiBold", "Bold")}
WT, YE, RE = (255, 255, 255), (255, 216, 77), (255, 138, 108)
SUBS = [("초당 천이백삼십육", "초당 1,236"), ("초당 천사십육", "초당 1,046"), ("육 초", "6초"), ("십일 퍼센트", "11%"), ("두 점을", "2점을"), ("두 점", "2점"), ("네 점이나", "4점이나"), ("네 점", "4점"), ("네다섯 점", "4~5점"), ("다섯 점", "5점"), ("칠 초", "7초"), ("일이 초", "1~2초"), ("일 초", "1초"), ("서른 명 중 스물여섯 명", "30명 중 26명")]
ICN = dict(dm="ability_creature_cursed_02", garr="ability_rogue_garrote", rup="ability_rogue_rupture", hemo="ro_hemo", hemo2="ro_hemo", shank="ro_shank", ghost="ro_ghost", premed="ro_premed", vanish="ro_vanish", snd="ro_snd", evis="ro_evis", tea="ro_tea")
NM = dict(dm="죽음의 징표", garr="목조르기", rup="파열", hemo="과다출혈", hemo2="과다출혈", shank="찌르기", ghost="그림자 일격", premed="사전계획", vanish="소멸", snd="난도질", evis="절개", tea="엉겅퀴 차")
def A(s, w, d=.3):
    try: return s.at(w)
    except ValueError: return d
class P:   # 투명 그림판. 가운데 정렬이 기본
    def __init__(s, W, H): s.W, s.H = W, H; s.im = Image.new("RGBA", (W * SS, H * SS), (255, 255, 255, 0)); s.d = ImageDraw.Draw(s.im)
    def t(s, x, y, q, z, c=WT, f=1., a="mm", w="Bold", o=1.):
        if f > 0: s.d.text((x * SS, (y + 12 * (1 - f)) * SS), q, font=_F[w](z), fill=c + (int(255 * f * o),), anchor=a)
    def tw(s, q, z, w="Bold"): return s.d.textlength(q, font=_F[w](z)) / SS
    def r(s, x0, y0, x1, y1, c, o=1.): x1 - x0 > 1 and o > 0 and s.d.rounded_rectangle((x0 * SS, y0 * SS, x1 * SS, y1 * SS), min((y1 - y0) / 2, (x1 - x0) / 2) * SS, fill=c + (int(255 * o),))
    def dot(s, x, y, r, c, o=1., hol=False): s.d.ellipse(((x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS), fill=(255, 255, 255, 0) if hol else c + (int(255 * o),), outline=c + (int(255 * o),) if hol else None, width=5 * SS)
    def ic(s, k, x, y, z, f=1., o=1., ring=0.):
        if f <= 0: return
        i = m.IM(k, z).copy(); i.putalpha(i.getchannel("A").point(lambda v: int(v * f * o))); X, Y = int((x - z / 2) * SS), int((y - z / 2 + 12 * (1 - f)) * SS); s.im.paste(i, (X, Y), i.getchannel("A")); g = 7
        if ring > 0: s.d.rounded_rectangle((X - g * SS, Y - g * SS, X + (z + g) * SS, Y + (z + g) * SS), int(z * .22 + g) * SS, outline=YE + (int(255 * ring),), width=5 * SS)
class S(m.S):
    def __init__(s, n, le, vd, v): m.S.__init__(s, n, le, vd, v); s.W, s.H = (980, 470) if v else (1500, 300); s.c = s.W / 2
    def p(s): return P(s.W, s.H)
    def a(s, w, d=.1, b=0.): return ez((s.u - A(s, w, d) - b) / .4)
LB = lambda s, p, q, f=1.: p.t(s.c, 24, q, 44 if s.v else 42, f=f, w="Bold")
def duel(lab, A_, B_, ca=YE, cb=WT):   # 두 숫자를 나란히. 이긴 쪽만 노랑
    def f_(s):
        p = s.p(); LB(s, p, lab, ez(s.u / .4)); g = 225
        for x, (n, v, w, b), c in ((s.c - g, A_, ca), (s.c + g, B_, cb)): f = s.a(w, .2, b); p.t(x, 132, v, 128, c, f); p.t(x, 234, n, 40, f=f)
        f = s.a(B_[2], .2, B_[3]); p.r(s.c - 1.5, 92, s.c + 1.5, 92 + 130 * f, WT, .6 * f); return p
    return f_
def one(lab, big, w, b=0., c=YE, z=136):
    def f_(s): p = s.p(); LB(s, p, lab, ez(s.u / .4)); p.t(s.c, 140, big, z, c, s.a(w, .2, b)); return p
    return f_
def big(a, b, w, z=112):   # 한 줄 문구. 뒤쪽 말만 노랑
    def f_(s):
        p = s.p(); g = z * .26; x = s.c - (p.tw(a, z) + g + p.tw(b, z)) / 2; p.t(x, 150, a, z, WT, ez(s.u / .4), "lm"); p.t(x + p.tw(a, z) + g, 150, b, z, YE, s.a(w, .4), "lm"); return p
    return f_
def flow(lab, D, sep=True):   # 아이콘 차례. 지금 말하는 것만 밝게 + 노란 테
    def f_(s):
        p = s.p(); n = len(D); g = min(330, (s.W - 60) / n); z = 124 if not s.v else 136; LB(s, p, lab, ez(s.u / .4)); ts = [A(s, w, .1) + b for _, w, b in D]; cur = max([i for i, t in enumerate(ts) if s.u > t] or [-1], key=lambda i: ts[i] if i >= 0 else -1)
        for i, (k, _, _) in enumerate(D):
            x = s.c + g * (i - (n - 1) / 2); on = ez((s.u - ts[i]) / .35); p.ic(k, x, 140, z, ez((s.u - .05 * i) / .4), .5 + .5 * on, on if i == cur and sep else 0); p.t(x, 246, NM[k], 40, YE if (i == cur or not sep) and on > .5 else WT, max(.0, on)); i and sep and p.t(x - g / 2, 138, "›", 84, WT, min(on, ez((s.u - ts[i - 1]) / .35)), o=.9)
        return p
    return f_
def bar(p, x, y, w, f, c, h=16): p.r(x, y - h / 2, x + w, y + h / 2, WT, .38); f > .01 and p.r(x, y - h / 2, x + max(h, w * f), y + h / 2, c)
prog = lambda s, a=.2, r=.95: max(0, min(1, (s.u - a) / max(.5, (s.le + s.vd) * r - a)))
def pips(s, p, y, n0, adds, z=17, zero=None, lab=True):   # 연계 점수 다섯 칸. adds = (시각, 늘어나는 점수)
    n = n0
    for t, k in adds: n = k if s.u > t else n
    g = z * 3.1; x = s.c - g * 2
    for i in range(5): p.dot(x + g * i, y, z, YE if i < n else WT, 1, i >= n)
def icons(s, p, D, y=128, z=124, g=None, sep="›", nm=True, hold=False):   # (그림, 시각, 이름)
    n = len(D); g = g or min(330, (s.W - 40) / n); cur = max([i for i, d in enumerate(D) if s.u > d[1]] or [-1], key=lambda i: D[i][1] if i >= 0 else -9)
    for i, d in enumerate(D):
        x = s.c + g * (i - (n - 1) / 2); on = ez((s.u - d[1]) / .35); p.ic(d[0], x, y, z, ez((s.u - .05 * i) / .4), .5 + .5 * on, on if i == cur or hold else 0); nm and p.t(x, y + z / 2 + 40, d[2] if len(d) > 2 else NM[d[0]], 40, YE if (i == cur or hold) and on > .5 else WT, on); i and sep and p.t(x - g / 2, y - 2, sep, 84, WT, min(on, ez((s.u - D[i - 1][1]) / .35)), o=.9)
def store(s, p, y, f, w=None, cap=None, c=YE, lab="징표에 쌓인 피해"):   # 차오르는 징표 막대
    w = w or (700 if s.v else 760); x = s.c - w / 2; bar(p, x, y, w, max(0, min(1, f)), c, 30); lab and p.t(s.c, y - 48, lab, 40)
def k1(k, a, b, wa, wb, z=92):   # 아이콘 + 문구. 좁으면 두 줄
    def f_(s):
        p = s.p(); i = 176 if k else 0
        if s.v: k and p.ic(k, s.c, 84, 150, ez(s.u / .4)); p.t(s.c, 222, a, z, WT, s.a(wa, .1)); p.t(s.c, 340, b, z, YE, s.a(wb, .4)); return p
        g = 26 if a else 0; x = s.c - (i + p.tw(a, z) + g + p.tw(b, z)) / 2; k and p.ic(k, x + 70, 140, 140, ez(s.u / .4)); p.t(x + i, 140, a, z, WT, s.a(wa, .1), "lm"); p.t(x + i + p.tw(a, z) + g, 140, b, z, YE, s.a(wb, .4), "lm"); return p
    return f_
def fl(lab, D, hold=False, sep="›", z=None, g=None):   # 이름표 + 아이콘 차례
    def f_(s):
        p = s.p(); lab and LB(s, p, lab, ez(s.u / .4)); icons(s, p, [(d[0], A(s, d[1], .1) + (d[2] if len(d) > 2 else 0)) + tuple(d[3:]) for d in D], 144 if lab else 120, z or (136 if s.v else 124), g, sep, True, hold); return p
    return f_
def l3(s):   # 쌓이고 → 터진다
    p = s.p(); b = A(s, "한꺼번에"); a = .3; k = ez((s.u - b) / .45); f = min(1, max(0, (s.u - a) / max(.5, b - .4 - a))); t = 6 * f
    if s.u < b: store(s, p, 110, f * .92); p.t(s.c, 210, f"{t:.0f}초", 84, WT)
    else: p.ic("dm", s.c, 90, int(130 + 26 * (1 - k)), 1, 1, 1); p.t(s.c, 226, "한꺼번에 터진다", 84, YE, k)
    return p
def l4(s): p = s.p(); t = [A(s, "목조르기"), A(s, "파열"), A(s, "두 배로")]; icons(s, p, [("garr", t[0]), ("rup", t[1])], 110, 136 if s.v else 124, 300, None, True, True); return dbl(s, p, t[2])
def dbl(s, p, t, dx=None): f = ez((s.u - t) / .35); dx = 360 if s.v else 400; p.t(s.c + dx, 112, "×2", 100, YE, f); return p
def l6(s): p = s.p(); a, b, c = A(s, "사전계획"), A(s, "목조르기"), A(s, "네 점"); icons(s, p, [("premed", a), ("garr", b)], 72, 116); pips(s, p, 236, 0, [(a + .2, 2), (b + .2, 4)]); return p
def l7(s): p = s.p(); a, b, c = A(s, "과다출혈"), A(s, "다섯 점"), A(s, "첫 징표"); icons(s, p, [("hemo", a), ("dm", c)], 72, 116); pips(s, p, 236, 4, [(b, 5), (c + .35, 0)]); return p
def l8(s): p = s.p(); a, b = A(s, "찌르기"), A(s, "과다출혈"); icons(s, p, [("shank", a), ("hemo", b), ("hemo2", b + .7)], 72, 116, 300); pips(s, p, 236, 0, [(a + .2, 2), (b + .2, 3), (b + .9, 4)]); return p
def l9(s):
    p = s.p(); a, b = A(s, "넣을"), A(s, "십일"); f = .22 + .3 * ez((s.u - a - .2) / .4) + .3 * ez((s.u - a - 1.1) / .4); store(s, p, 84, f); p.t(s.c, 206, "두 번 넣으면 +11%", 92, YE, ez((s.u - b + .5) / .4)); return p
def l10(s): p = s.p(); a, b = A(s, "파열을"), A(s, "이제"); icons(s, p, [("garr", b if s.u < b else b), ("rup", a if s.u < b else b)], 120, 130, 320, "+", True, s.u > b); return p
def l11(s): p = s.p(); b = A(s, "터집니다") - .3; k = ez((s.u - b) / .4); p.ic("dm", s.c, 84, int(130 + 24 * k), ez(s.u / .3), 1, k); p.t(s.c, 226, "첫 징표가 터진다", 88, YE, ez((s.u - .2) / .4)); return p
def l12(s): p = s.p(); a, b, c = A(s, "네 점"), A(s, "다섯 점"), A(s, "바로"); icons(s, p, [("dm", c)], 72, 120, nm=False); p.t(s.c, 262, "준비되면 바로", 64, YE, ez((s.u - c) / .4)); pips(s, p, 176, 0, [(.4, 1), (.8, 2), (1.2, 3), (a, 4), (b, 5)]); return p
def l14(s): p = s.p(); a, b = A(s, "파열은 건너"), A(s, "다음 징표"); p.ic("rup", s.c - 330, 78, 116, ez(s.u / .4), 1 if s.u < a else .55); p.t(s.c - 240, 46, "남은 파열", 38, a="lm", f=ez(s.u / .4)); bar(p, s.c - 240, 96, 570, .62 - .03 * s.u, YE, 20); p.t(s.c, 216, "건너뛰고 다음 징표", 84, YE, ez((s.u - a) / .4)); return p
def l17(s, zoom=False):   # 시간 줄: 목조르기가 끝나는 지점과 두 기술의 자리
    p = s.p(); w = 840 if s.v else 1000; x0 = s.c - w / 2; e = .64; g = .17; q = prog(s, .2, .98); a, b = A(s, "그림자"), A(s, "끝나면" if "끝나면" in s.t else "다시"); y = 190; X = lambda t: x0 + w * t
    if zoom: a, b = .2, .5
    p.r(x0, y - 9, x0 + w, y + 9, WT, .34); p.r(x0, y - 9, X(e), y + 9, WT, .95); p.t(X(.0), y + 44, "목조르기", 36, a="lm"); nb = ez((s.u - b) / .35); p.r(X(e + .012), y - 9, X(e + .012 + (1 - e - .012) * nb), y + 9, YE)
    fa = ez((s.u - a) / .35); p.ic("ghost", X(e - g), y - 92, 112, fa, 1, fa if s.u < b or zoom else 0); p.ic("garr", X(e + .012), y - 92, 112, nb, 1, nb); p.t(X(e), y + 44, "끝남", 36, a="mm", f=ez((s.u - .2) / .4))
    if zoom: c = A(s, "일 초"); f = ez((s.u - c) / .4); p.t((X(e - g) + X(e)) / 2, y + 44 if 0 else y - 172, "1초", 40, YE, f); p.r(X(e - g), y - 1000, X(e - g) + 1, y - 1000, WT)
    else: p.t(X(e - g), y + 44, "1~2초 전", 36, YE, fa)
    return p
def l19(s): p = s.p(); b = A(s, "일 초"); c = A(s, "미리"); icons(s, p, [("ghost", .2), ("garr", b + .6)], 120, 130, 420, None); p.t(s.c, 92, "1초", 64, YE, ez((s.u - b) / .4)); p.r(s.c - 110, 132, s.c - 110 + 220 * ez((s.u - b) / 1.), 138, YE); return p
def l21(s):
    p = s.p(); a = A(s, "한도가"); b = A(s, "한도를"); w = 760; x = s.c - w / 2; L_ = .78; f = min(L_, .1 + (L_ - .1) * max(0, s.u - .2) / max(.6, a + .3)); store(s, p, 100, f); k = ez((s.u - a) / .4); p.r(x + w * L_ - 2, 66, x + w * L_ + 3, 134, WT, k); p.t(x + w * L_, 160, "한도", 40, WT, k); g = ez((s.u - b) / .4); p.t(s.c, 236, "넘은 만큼은 안 쌓인다", 72, YE, g); return p
def l23(s):   # 30명 중 26명
    p = s.p(); b = A(s, "스물여섯", .8); x = s.c - 330; p.ic("snd", x, 130, 140, ez(s.u / .4)); p.t(x, 236, "난도질", 40, f=ez(s.u / .4))
    for i in range(30): on = s.u > b + i * .02 and i < 26; p.dot(x + 150 + (i % 10) * 46, 62 + (i // 10) * 46, 15, YE if on else WT, 1 if on else .5)
    p.t(x + 136, 222, "30명 중 26명은 거의 안 씀", 46, YE, ez((s.u - b) / .4), "lm"); return p
def seq(s, K, t0, dt, y, z, g, nm=False):
    for i, k in enumerate(K): f = ez((s.u - t0 - i * dt) / .35); x = s.c + g * (i - (len(K) - 1) / 2); p_ = s.q; p_.ic(k, x, y, z, f, 1, f if k == "dm" else 0); i and p_.t(x - g / 2, y - 2, "›", 52, WT, f, o=.9); nm and p_.t(x, y + z / 2 + 32, NM[k], 30, YE if k == "dm" else WT, f)
def l28(s): p = s.q = s.p(); seq(s, ("premed", "garr", "hemo", "dm", "shank", "hemo", "hemo", "rup", "dm"), .1, .12, 120, 104, 162, True); return p
LONG = [duel("초당 딜", ("상위", "1,236", "천이백삼십육", -.1), ("하위", "1,046", "천사십육", -.1)), k1("dm", "", "죽음의 징표", "죽음의", "죽음의", 104), l3, l4, fl(None, [("dm", "그래서", 0), ("garr", "그래서", .2), ("rup", "그래서", .4)], True, None), l6, l7, l8, l9, l10,
    l11, l12, k1(None, "기력이 다 차길", "기다리지 않기", "기력이", "기다리지"), l14, fl("징표 두 번에 파열 한 번", [("dm", "징표", 0), ("rup", "파열", 0), ("dm", "파열", .5)], True), k1("garr", "목조르기는", "은신이 필요", "목조르기는", "은신해야"), k1("ghost", "은신 없이", "7초", "칠 초", "칠 초", 104), l17, l19, fl("빗나갔다면", [("ghost", "그림자", 0), ("vanish", "소멸", 0), ("garr", "목조르기", 0)]),
    l21, k1("tea", "기력이 바닥나면", "바로", "기력이 바닥", "바로 드"), l23, k1("evis", "징표 대신", "절개", "징표 대신", "절개"), fl(None, [("dm", "징표", 0), ("hemo", "과다출혈", 0), ("hemo2", "두 번", 0)]), fl(None, [("rup", "파열", 0), ("dm", "다시 징표", 0)]), fl(None, [("ghost", "그림자", 0), ("garr", "그림자", .5)]), l28]
def q1(s): p = s.p(); p.t(s.c, 40, "잠행 도적", 64, w="SemiBold"); p.t(s.c, 160, "딜 안 나온다면", 138); p.t(s.c, 318, "이 순서대로", 138, YE); return p
def q2(s):
    p = s.p(); a, b = A(s, "육 초"), A(s, "한꺼번에"); k = ez((s.u - b) / .45)
    if s.u < a - .15: p.ic("dm", s.c, 90, 150, ez(s.u / .3), 1, 1); p.t(s.c, 242, "죽음의 징표", 104, YE, ez((s.u - .1) / .4))
    elif s.u < b: f = min(1, max(0, (s.u - a) / max(.5, b - .25 - a))); store(s, p, 110, f * .92); p.t(s.c, 210, f"{6 * f:.0f}초", 84, WT)
    else: p.ic("dm", s.c, 90, int(150 + 26 * (1 - k)), 1, 1, 1); p.t(s.c, 242, "한꺼번에 터진다", 104, YE, k)
    return p
def q3(s): p = s.p(); a, b, c, d = A(s, "사전계획"), A(s, "목조르기"), A(s, "과다출혈"), A(s, "다섯 점"); icons(s, p, [("premed", a), ("garr", b), ("hemo", c), ("dm", d + .5)], 90, 124); pips(s, p, 262, 0, [(a + .2, 2), (b + .2, 4), (c + .2, 5)]); return p
def q5(s):
    p = s.p(); a, b, c = A(s, "파열"), A(s, "목조르기와"), A(s, "두 배로"); z = s.u > b
    if not z: k = A(s, "네 점"); icons(s, p, [("rup", a - .1)], 84, 136); pips(s, p, 262, 0, [(.1, 2), (.35, 3), (k, 4)]); return p
    icons(s, p, [("garr", b if z else 99), ("rup", b if z else a)], 110, 136, 300, None, True, z); return dbl(s, p, c)
def q6(s): p = s.p(); a, b = A(s, "네다섯"), A(s, "징표"); pips(s, p, 30, 0, [(.2, 2), (.5, 3), (a, 4), (a + .3, 5)]); p.ic("dm", s.c, 154, 140, ez((s.u - .2) / .4), .5 + .5 * ez((s.u - b + .6) / .3), ez((s.u - b + .6) / .3)); p.t(s.c, 300, "기다리지 말고 바로", 92, YE, s.a("기다리지")); return p
def q8(s):
    p = s.q = s.p(); seq(s, ("premed", "garr", "hemo", "dm", "shank"), .0, .1, 80, 116, 188); K = ("hemo", "hemo", "rup", "dm")
    for i, k in enumerate(K): f = ez((s.u - .5 - i * .1) / .35); x = s.c + 188 * (i - 1.5); p.ic(k, x, 232, 116, f, 1, f if k == "dm" else 0); p.t(x - 94, 230, "›", 52, WT, f, o=.9)
    p.t(s.c, 366, "이 순서만 반복", 84, YE, ez((s.u - .2) / .4)); return p
SHORT = [q1, q2, q3, l8, q5, q6, l17, q8]
def plan(v):
    t = 0; o = []
    for i, n in enumerate(range(NL, len(LN)) if v else range(NL)):
        q, vd = m.voice(n); le = .1 if v or i == 0 else .4 if i in (5, 7, 11, 15, 20, 24) else .14; pad = (1.2 if v else 2.4) if n in (NL - 1, len(LN) - 1) else .18 if v else .34; k = round((le + vd + pad) * 30); o.append(dict(i=i, n=n, vf=q, vd=vd, le=le, k=k, t=t)); t += k / 30
    return o, t
TR = m.C + "dg28HuLT2C0_00001_00546.mp4"   # 공식 출시 예고편(조작창 없음)
# (문장, 그 문장 안 위치 0~1, 시작 초, 쓸 수 있는 길이, 세로 자르기 중심) 되도록 실제 속도로 보여 준다
BGS = [(0, 0, 314.5, 1.75, 0), (0, .36, 87.6, 5.2, 0), (1, 0, 232.45, 3.6, 0), (2, 0, 45., 3.8, 0), (2, .55, 120., 3.3, 0), (3, 0, 212.8, 3.2, 0), (4, 0, 9.0, 5.0, 0), (4, .7, 251.6, 2.4, 0), (5, 0, 62.1, 2.2, 0), (5, .45, 154.7, 3.2, 0), (6, 0, 223.95, 1.45, 0), (6, .5, 163.4, 3.3, 0), (7, 0, 181.5, 4.1, 0), (7, .5, 207.6, 4.7, 0), (8, 0, 236.55, 2.5, 0), (8, .45, 53., 2.2, 0), (9, 0, 14.5, 3.5, 0), (9, .5, 134.5, 2.5, 0), (10, 0, 37.5, 2.3, 0), (11, 0, 219.45, 3.5, 0), (11, .5, 243.5, 3.8, 0), (12, 0, 195.1, 6.5, 0), (13, 0, 93.6, 2.9, 0), (13, .5, 202.4, 2.2, 0), (14, 0, 25.3, 2.2, 0), (14, .5, 161.45, 1.5, 0), (15, 0, 216.5, 2.5, 0), (15, .5, 159., 1.7, 0), (16, 0, 173.4, 2.65, 0), (17, 0, 168., 4.9, 0), (18, 0, 247.9, 2.7, 0), (18, .5, 124.1, 2.8, 0), (19, 0, 324.95, 2.2, 0), (20, 0, 191., 3.3, 0), (20, .5, 186.05, 2.3, 0), (21, 0, 131.2, 2.5, 0), (21, .5, 254.9, 1.5, 0), (22, 0, 9.0, 5.0, 0), (23, 0, 282., 1.85, 0), (23, .45, 195.1, 6.5, 0), (24, 0, 232.45, 3.6, 0), (25, 0, 46.3, 2.4, 0), (26, 0, 159., 1.7, 0), (27, 0, 14.5, 3.5, 0)]
BGV = [(0, 0, 314.5, 1.75, 640), (1, 0, 120., 3.3, 420), (1, .5, 232.45, 3.6, 860), (2, 0, 62.1, 2.2, 420), (3, 0, 236.55, 2.5, 640), (4, 0, 88.6, 3.4, 420), (4, .5, 161.45, 1.5, 560), (5, 0, 14.5, 3.5, 640), (6, 0, 25.3, 2.2, 640), (7, 0, 219.6, 3.3, 400)]; XF = 10
def bgs(v, Ps):
    B = BGV if v else BGS; N = sum(p["k"] for p in Ps); at = lambda b: round(Ps[b[0]]["t"] * 30 + Ps[b[0]]["k"] * b[1]); o = []
    for j, b in enumerate(B): a = at(b); e = at(B[j + 1]) if j + 1 < len(B) else N; o.append((a, e + XF, b[2], b[3], b[4], f"{OUT}/w{'s' if v else 'l'}{j:02d}_{b[2]}_{b[4]}_{e - a}.mp4"))
    return o
def slow(fr, n, k):   # 화면 전체의 움직임을 계산해 사이 장면을 만든다. 계산이 어긋나면 가까운 원본 장면을 그대로 쓴다
    D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); h, w = fr[0].shape[:2]; gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); G = lambda x: cv2.cvtColor(x, cv2.COLOR_RGB2GRAY); C = (-1, None); wp = lambda x, f: cv2.remap(x, gx + f[..., 0], gy + f[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    for i in range(n):
        q = min(i / k, len(fr) - 1.001); a = int(q); t = q - a; A_, B_ = fr[a], fr[a + 1]
        if t < .02: yield A_; continue
        if C[0] != a: g, l = G(A_), G(B_); C = (a, (D.calc(g, l, None), D.calc(l, g, None)))
        f, b = C[1]; x, y = wp(A_, -t * f), wp(B_, -(1 - t) * b); e = cv2.GaussianBlur(np.abs(x.astype(np.float32) - y).mean(2), (0, 0), 4)[..., None]; z = (x if t < .5 else y).astype(np.float32); m_ = np.clip((e - 10) / 14, 0, 1); yield (cv2.addWeighted(x, 1 - t, y, t, 0) * (1 - m_) + z * m_).astype(np.uint8)
def bgmake(a):
    (f0, f1, ss, d, cx, out), v = a; n = f1 - f0; W, H = m.WH(v); k = max(1., n / 30 / d)
    if os.path.exists(out): return out
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(ss), "-t", str(min(d, n / 30 + .1) + .04), "-i", TR, "-an", "-vf", "hqdn3d=1.5:1.5:3:3", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout; fr = np.frombuffer(raw, np.uint8).reshape(-1, 720, 1280, 3); k = max(1., n / (len(fr) - 1)) if k > 1.04 else 1.
    e = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1280x720", "-r", "30", "-i", "-", "-vf", (f"crop=406:720:{cx - 203}:0," if v else "") + f"scale={W}:{H}:flags=lanczos,unsharp=5:5:0.8:3:3:0,eq=gamma=1.16:saturation=1.1", "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-pix_fmt", "yuv420p", out + ".t.mp4"], stdin=subprocess.PIPE)
    for x in (slow(fr, n, k) if k > 1 else (fr[min(i, len(fr) - 1)] for i in range(n))): e.stdin.write(x.tobytes())
    e.stdin.close(); e.wait(); os.rename(out + ".t.mp4", out); return out
class Rd:
    def __init__(s, B, v, a): s.B, s.v, s.p = B, v, {}; s.W, s.H = m.WH(v)
    def raw(s, j, n):
        if j not in s.p: s.p[j] = [subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{max(0, n / 30 - .001):.4f}", "-i", s.B[j][5], "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, bufsize=1 << 24), None]
        q = s.p[j][0].stdout.read(s.W * s.H * 3); s.p[j][1] = np.frombuffer(q, np.uint8).reshape(s.H, s.W, 3) if len(q) == s.W * s.H * 3 else s.p[j][1]; return s.p[j][1]
    def get(s, f):
        L = [j for j, b in enumerate(s.B) if b[0] <= f < b[1]]; x = s.raw(L[-1], f - s.B[L[-1]][0])
        if len(L) > 1: y = s.raw(L[0], f - s.B[L[0]][0]); k = (f - s.B[L[-1]][0] + 1) / (XF + 1); x = cv2.addWeighted(x, k, y, 1 - k, 0)
        for j in list(s.p):
            if j not in L: s.p.pop(j)[0].kill()
        return x
@functools.lru_cache(16)
def capl(ls, z, v):   # 자막: 상자 없이 흰 글씨와 부드러운 그림자
    f = _F["SemiBold"](z / SS * 1.0); d = ImageDraw.Draw(Image.new("L", (4, 4))); lh = int(z * 1.36); w = int(max(d.textlength(l, font=f) for l in ls)) + 160; h = lh * len(ls) + 120; a = Image.new("L", (w, h), 0); d = ImageDraw.Draw(a); [d.text((w / 2, 60 + lh * (i + .5)), l, font=f, fill=255, anchor="mm") for i, l in enumerate(ls)]; o = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for r, k in ((20, 1.5), (5, .95)): b = a.filter(ImageFilter.GaussianBlur(r)).point(lambda q, k=k: min(225, int(q * k))); l = Image.new("RGBA", (w, h), (10, 20, 24, 0)); l.putalpha(b); o.alpha_composite(l)
    l = Image.new("RGBA", (w, h), (255, 255, 255, 0)); l.putalpha(a); o.alpha_composite(l); return o
def info(v, p): fn = (SHORT if v else LONG)[p["i"]]; return fn, S(p["n"], p["le"], p["vd"], v), caps(LN[p["n"]], p["vd"], p["le"], 840 if v else 1500, 54 if v else 50)
@functools.lru_cache(4)
def shade(v):   # 글자가 놓인 띠만 아주 살짝 눌러 준다(최대 30%)
    W, H = m.WH(v); y = np.arange(H, dtype=np.float32) / H; g = lambda c, w: np.exp(-((y - c) / w) ** 2); return 1 - (np.maximum(.20 * g(.2, .13), .22 * g(.695, .05)) if v else .36 * np.clip((y - .5) / .45, 0, 1) ** 1.2)[:, None, None]
TOP = lambda v: 215 if v else 618
def frame(v, p, I, u, fr):
    fn, s, cs = I; W, H = m.WH(v); s.u = u; q = fn(s); o = (fr * shade(v)).astype(np.uint8); w, h = s.W, s.H; x, y = (W - w) // 2, TOP(v); out = (p["k"] / 30 - u) / .2; fo = 1. if p["i"] == len(SHORT if v else LONG) - 1 else min(1., max(0., out))
    a = np.asarray(q.im.convert("RGBa").resize((w, h), Image.LANCZOS)).astype(np.float32) / 255 * fo; g = 40; A4 = cv2.copyMakeBorder(a[..., 3], g, g, g, g, cv2.BORDER_CONSTANT); sm = cv2.resize(A4, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); up = lambda z: cv2.resize(z, (A4.shape[1], A4.shape[0]), interpolation=cv2.INTER_LINEAR)
    sh = np.clip(up(cv2.GaussianBlur(sm, (0, 0), 5)) * .95, 0, .58); sh = np.maximum(sh, np.clip(cv2.GaussianBlur(A4, (0, 0), 3) * 1.1, 0, .7)); xa, ya = x - g, y - g; R = o[ya:ya + h + 2 * g, xa:xa + w + 2 * g]; cx = R.shape[1]; sh = sh[:, :cx, None]; B = R * (1 - sh) + np.array((10, 16, 24), np.float32) * sh; c = B[g:g + h, g:g + w]; c *= 1 - a[..., 3:]; c += a[..., :3] * 255; R[:] = np.clip(B, 0, 255).astype(np.uint8)
    for t0, t1, ls in cs:
        if t0 <= u < t1 or (u < cs[0][0] and t0 == cs[0][0]): t = capl(tuple(ls), 54 if v else 50, v); i = Image.fromarray(o); i.paste(t, (W // 2 - t.width // 2, (1335 if v else 985) - t.height // 2), t); return np.asarray(i)
    return o
def ctx(v):
    Ps, t = plan(v); B = bgs(v, Ps); I = [info(v, p) for p in Ps]; return Ps, t, B, I
def chunk(a):
    v, f0, f1, out = a; Ps, t, B, I = ctx(v); W, H = m.WH(v); R = Rd(B, v, f0); e = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709", out], stdin=subprocess.PIPE); k = 0
    for p, i in zip(Ps, I):
        for j in range(p["k"]):
            if f0 <= k < f1: e.stdin.write(frame(v, p, i, j / 30, R.get(k)).tobytes())
            k += 1
    e.stdin.close(); e.wait(); return out
def make(v, out):
    Ps, t, B, I = ctx(v); N = sum(p["k"] for p in Ps); print("길이", round(t, 1), flush=True)
    with ProcessPoolExecutor(2) as ex: list(ex.map(bgmake, [(b, v) for b in B])); print("배경 완료", flush=True); segs = list(ex.map(chunk, [(v, 0, N // 2, f"{OUT}/c0{v}.mp4"), (v, N // 2, N, f"{OUT}/c1{v}.mp4")]))
    q = out[:-4]; open(q + ".txt", "w").write("".join(f"file '{g}'\n" for g in segs)); a = np.zeros(int((t + .1) * 48000), np.float32)
    for p in Ps: x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p["vf"], "-f", "f32le", "-ac", "1", "-ar", "48000", "-"], capture_output=True).stdout, np.float32); i = int((p["t"] + p["le"]) * 48000); x = x[:len(a) - i]; a[i:i + len(x)] += x
    a.tofile(q + ".f32"); subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", q + ".txt", "-f", "f32le", "-ar", "48000", "-ac", "1", "-i", q + ".f32", "-ss", "12" if v else "0", "-i", m.MUS, "-filter_complex", f"[1:a]loudnorm=I=-15:TP=-1.5,aresample=48000[a];[2:a]loudnorm=I=-29:TP=-6,aresample=48000,afade=t=in:d=0.6,afade=t=out:st={t - 2:.2f}:d=2[m];[a][m]amix=inputs=2:duration=first:normalize=0[x]", "-map", "0:v", "-map", "[x]", "-t", f"{t:.3f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True); os.remove(q + ".f32"); os.remove(q + ".txt")
for k in ("J", "OUT", "LN", "SUBS", "ICN", "NM"): setattr(m, k, globals()[k])
def pv(v, sel):
    Ps, t, B, I = ctx(v); W, H = m.WH(v); ims = []; [print(b[2], "느리게 x%.2f" % max(1, (b[1] - b[0]) / 30 / b[3])) for b in B if (b[1] - b[0]) / 30 / b[3] > 1.6]
    for i in ([q - 1 for q in sel] or range(len(Ps))):
        p = Ps[i]; f = round(p["t"] * 30)
        for r in (.5, .98): u = (p["le"] + p["vd"]) * r; n = f + int(u * 30); b = [b for b in B if b[0] <= n][-1]; raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(b[2] + (n - b[0]) / 30 / max(1, (b[1] - b[0]) / 30 / b[3])), "-i", TR, "-vf", (f"crop=406:720:{b[4] - 203}:0," if v else "") + f"scale={W}:{H}:flags=lanczos,eq=gamma=1.16:saturation=1.1", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout; ims.append(Image.fromarray(frame(v, p, I[i], u, np.frombuffer(raw, np.uint8).reshape(H, W, 3))).resize((324, 576) if v else (600, 338), Image.LANCZOS))
    c = 7 if v else 4; w, h = ims[0].size; o = Image.new("RGB", (w * c, h * -(-len(ims) // c))); [o.paste(x, (i % c * w, i // c * h)) for i, x in enumerate(ims)]; o.save(f"{OUT}/pv_{'s' if v else 'l'}.jpg", quality=90)
if __name__ == "__main__": pv(sys.argv[2] == "short", [int(q) for q in sys.argv[3:]]) if sys.argv[1] == "pv" else make(sys.argv[1] == "short", sys.argv[2])
