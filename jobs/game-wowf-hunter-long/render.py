#!/usr/bin/env python3
"""사격 사냥꾼 롱폼(31문장)·쇼츠(10문장). 공식 예고편 화면을 가리지 않는다: 판·상자 없이, 롱폼은 아래쪽·쇼츠는 위쪽 띠에만 흰 글씨와 얇은 그래픽을 얹는다.
사용: render.py long|short out.mp4 · render.py pv long|short [번호...]"""
import cv2, json, os, sys
J = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, J + "/../game-wowf-magemana-long")
import render as m
from render import *
J = os.path.dirname(os.path.abspath(__file__)); OUT = "/tmp/hh"; os.makedirs(OUT, exist_ok=True)
LN = json.load(open(J + "/voice.json"))["lines"]
_F = {w: functools.lru_cache(None)(lambda z, w=w: ImageFont.truetype(f"{m.RT}/assets/fonts/Pretendard-{w}.otf", int(z * SS))) for w in ("Medium", "SemiBold", "Bold")}
WT, YE, RE = (255, 255, 255), (255, 216, 77), (255, 138, 108)
SUBS = [("구백육십삼 대 칠백팔십", "963 대 780"), ("이 분대 전투", "2분대 전투"), ("이십 퍼센트", "20%"), ("삼분의 일", "3분의 1"), ("십오 초", "15초"), ("이십칠 퍼센트", "27%"), ("팔 퍼센트", "8%"), ("일 분에", "1분에"), ("상위는 삼 초", "상위는 3초"), ("하위는 육 초", "하위는 6초"), ("삼십구 퍼센트", "39%"), ("일 위", "1위"), ("팔 야드", "8야드"), ("십사 야드", "14야드"), ("열에 아홉은", "10번 중 9번은"), ("영점구 초", "0.9초"), ("일점삼 초", "1.3초")]
ICN = dict(serp="ability_hunter_quickshot", arc="ability_impalingbolt", aim="inv_spear_07", snipe="hunter_pvp_snipershot", rapid="ability_hunter_runningshot", mark="ability_hunter_snipershot")
NM = dict(serp="독사 쐐기", arc="신비한 사격", aim="조준 사격", snipe="저격", rapid="속사", mark="사냥꾼의 징표")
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
def lane(s, p, y, q, dots, segs=(), miss=(), w=None, lab=None):   # 시간 줄: 점 = 평타, 띠 = 이동·시전
    w = w or s.W * (.9 if s.v else .66); x0 = s.c - w / 2; X = lambda t: x0 + w * t; p.r(x0, y - 2, x0 + w, y + 2, WT, .55)
    for a, b, c, t in segs:
        if q > a: e = min(b, q); p.r(X(a), y - 22, X(e), y + 22, c, .92); t and X(e) - X(a) > p.tw(t, 28) + 16 and p.t((X(a) + X(e)) / 2, y, t, 28, (24, 26, 34))
    for t in miss: q >= t and p.dot(X(t), y, 17, WT, 1, True)
    for t in dots: p.dot(X(t), y, 18 + 10 * max(0, 1 - abs(q - t) * 14) if q >= t else 9, WT, 1 if q >= t else .6)
    lab and p.t(x0 - 30, y, lab, 36, a="rm", w="SemiBold"); return X
D6 = [.0 + .2 * i for i in range(6)]; gp = [(t + .035, t + .15, YE, "이동") for t in D6[:5]]
prog = lambda s, a=.2, r=.95: max(0, min(1, (s.u - a) / max(.5, (s.le + s.vd) * r - a)))
def row5(s): p = s.p(); g = 210 if s.v else 200; [p.ic(k, s.c + g * (i - 1.5), 150, 136, ez((s.u - .05 - i * .1) / .4)) for i, k in enumerate(("serp", "arc", "aim", "snipe"))]; return p
def venom(s):   # 독이 줄어 끝나면 다시 가득
    p = s.p(); c = A(s, "바로", 1.); f = 1 - s.u / c if s.u < c else ez((s.u - c) / .45) - .05 * max(0, s.u - c - .45); w = 620; x = s.c - (w + 170) / 2; p.ic("serp", x + 66, 90, 132, ez(s.u / .4), 1, ez((s.u - c) / .3)); p.t(x + 170, 56, "남은 독", 38, f=ez(s.u / .4), a="lm", w="SemiBold"); bar(p, x + 170, 110, w, max(0, f), YE if s.u > c else WT, 20); p.t(s.c, 232, "끝나면 바로 다시", 80, YE, ez((s.u - c) / .4)); return p
def s4(s): p = s.p(); LB(s, p, "딜 차이에서 손이 만든 몫", ez(s.u / .4)); p.t(s.c, 140, "약 3분의 1", 132, YE, s.a("삼분의")); p.t(s.c, 236, "기술 횟수 · 평타 유지", 40, f=s.a("손에서")); return p
def s10(s): p = s.p(); z = 96; w = p.tw("전투 초반에 바로", z); x = s.c - (w + 180) / 2; p.ic("rapid", x + 72, 140, 144, ez(s.u / .4)); p.t(x + 180, 140, "전투 초반에 바로", z, YE, s.a("전투"), "lm"); return p
def s13(s):
    p = s.p(); LB(s, p, "너무 일찍 다시 걸면 버리는 것", ez(s.u / .4)); z = 88; W_ = [("남은 독", "남은 독"), ("마나", "마나도"), ("누를 기회", "누를")]; g = 76; x = s.c - (sum(p.tw(q, z) for q, _ in W_) + g * 2) / 2
    for q, w in W_: p.t(x, 145, q, z, YE, s.a(w), "lm"); x += p.tw(q, z) + g
    return p
def s16(s): p = s.p(); b = A(s, "빈손"); t = max(0, s.u - .4); p.ic("arc", s.c - 190, 140, 150, ez(s.u / .4), 1, .5 + .5 * abs((s.u * 1.6) % 2 - 1)); p.t(s.c - 70, 140, f"{t:.1f}초", 136, YE if s.u > b else WT, ez(s.u / .4), "lm"); LB(s, p, "준비됐는데 안 누른 시간", ez(s.u / .4)); return p
def s18(s):
    p = s.p(); q = prog(s); f = ez(s.u / .4); lane(s, p, 70, q, [], [(.05, .34, YE, "조준 사격"), (.44, .9, YE, "저격")], lab="스킬"); lane(s, p, 165, q, D6, lab="평타"); p.t(s.c, 258, "시전 중에도 평타는 나간다", 52, YE, s.a("시전")); return p
def stop(s):
    p = s.p(); b = A(s, "움직", 1.); q = prog(s); k = min(.48, max(.2, prog(s) if s.u < b else max(0, min(1, (b - .2) / max(.5, (s.le + s.vd) * .95 - .2))))); q = q if s.u < b else k + (1 - k) * min(1, (s.u - b) / max(.4, s.le + s.vd - b)); q = min(q, k) if s.u < b else q; T_ = [.0, .15, .3, .45, .6, .75, .9]; lane(s, p, 70, q, [t for t in T_ if t < k], [(k, 1., RE, "")], [t for t in T_ if t > k + .03]); p.t(s.c, 200, "움직이면 평타가 멈춘다", 84, WT, ez((s.u - b) / .4)); return p
def gap(txt, w):
    def f_(s): p = s.p(); lane(s, p, 70, 1 if txt[0] == "!" else prog(s), D6, gp if txt[0] != "!" or s.u > .4 else ()); p.t(s.c, 200, txt.lstrip("!"), 84, YE, s.a(w, .3)); return p
    return f_
def s22(s):
    p = s.p(); lane(s, p, 70, prog(s), D6, gp); z = 80; W_ = [("평타", "평타", WT, 0), ("짧게 이동", "짧게", YE, 0), ("멈춤", "멈춥", WT, 0)]; g = 110; x = s.c - (sum(p.tw(w[0], z) for w in W_) + 2 * g) / 2
    for i, (q, w, c, _) in enumerate(W_): f = s.a(w, .3 + .6 * i); i and p.t(x - g / 2, 196, "›", 80, WT, f, o=.9); p.t(x, 200, q, z, c, f, "lm"); x += p.tw(q, z) + g
    return p
def s23(s): p = s.p(); q = prog(s); X = lane(s, p, 70, q, D6, gp); [q > t + .07 and p.ic("arc", X(t + .0925), 146, 70, ez((q - t - .07) / .05)) for t in (D6[0], D6[2], D6[4])]; p.t(s.c, 240, "신비한 사격은 걸으면서", 64, YE, s.a("움직")); return p
def s25(s):
    p = s.p(); b = A(s, "짧게"); lane(s, p, 70, min(1, s.u / max(.5, b - .2)), [0.], [(.04, 1., RE, "")], D6[1:], lab="한 번에"); k = ez((s.u - b + .3) / .3); k > 0 and lane(s, p, 190, min(1, max(0, s.u - b + .3) / max(.5, s.le + s.vd - b)), D6, gp, lab="끊어서"); return p
def s27(s): b = A(s, "상위"); return duel("1분에 움직인 횟수", ("상위", "6.5번", "움직인", 0), ("하위", "6.3번", "움직인", .2), WT, WT)(s) if s.u < b - .5 else late(s, b - .5, duel("한 번 움직일 때 놓친 평타 시간", ("상위", "0.9초", "상위", 0), ("하위", "1.3초", "하위", 0)))
def late(s, t, fn): return fn(s)
def key(k, a, b, w):
    def f_(s): p = s.p(); z = 92; g = 24; i = 170 if k else 0; x = s.c - (i + p.tw(a, z) + g + p.tw(b, z)) / 2; k and p.ic(k, x + 68, 140, 136, ez(s.u / .4)); p.t(x + i, 140, a, z, WT, ez(s.u / .4), "lm"); p.t(x + i + p.tw(a, z) + g, 140, b, z, YE, s.a(w, .4), "lm"); return p
    return f_
LONG = [duel("장비 점수", ("상위", "62.5", "장비", 0), ("하위", "62.5", "장비", .25), WT, WT), duel("초당 딜", ("상위", "963", "구백육십삼", -.1), ("하위", "780", "칠백팔십", -.1)), duel("끝났을 때 남은 마나", ("상위", "23%", "상위도", 0), ("하위", "28%", "하위도", 0), WT, WT), s4, row5,
    flow("독이 남아 있을 때", [("arc", "신비한", 0), ("aim", "없음", 99), ("snipe", "없음", 99)]), flow("독이 남아 있을 때", [("arc", "없음", -9), ("aim", "조준", 0), ("snipe", "저격", -.5)]), flow("독이 끝났을 때", [("serp", "독사", 0), ("aim", "조준", 0)]), flow("전투 시작", [("mark", "징표", 0), ("snipe", "저격", -.3)]), s10,
    venom, duel("독사 쐐기", ("독 지속 시간", "15초", "십오", 0), ("상위가 다시 건 간격", "15.9초", "상위도", 0), WT, YE), s13, duel("너무 일찍 덮어쓴 비율", ("상위", "8%", "상위", 0), ("하위", "27%", "하위", 0)), big("준비된 스킬은", "바로", "낭비"), s16, duel("1분마다 신비한 사격을 놀린 시간", ("상위", "3초", "상위", 0), ("하위", "6초", "하위", 0)), s18, stop, one("상위 사냥꾼 딜에서 평타의 몫", "39%", "삼십구"),
    gap("!평타와 평타 사이", "평타와"), s22, s23, flow("멈춰 섰을 때", [("aim", "조준", 0), ("snipe", "저격", 0)], False), s25, duel("상위 사냥꾼이 움직인 거리별", ("8야드 안쪽 · 손해 없음", "56%", "절반", 0), ("14야드 넘게 · 평타 밀림", "89%", "열에", 0)), s27, key("serp", "끝나면", "바로 다시", "바로"), key("arc", "평소엔", "신비한 사격부터", "신비한"), gap("평타 사이에 짧게", "짧게"), big("장비 바꾸기 전에", "이것부터", "이것부터", 124)]
def q1(s): p = s.p(); p.t(s.c, 40, "사격 사냥꾼", 60, w="SemiBold"); p.t(s.c, 160, "딜 1위 기술은", 138); p.t(s.c, 318, "따로 있습니다", 138, YE); return p
def q5(s): p = s.p(); p.ic("arc", s.c, 90, 160, ez(s.u / .4), 1, s.a("바로")); p.t(s.c, 260, "준비되면 바로", 112, YE, s.a("바로")); return p
def q7(s): p = s.p(); LB(s, p, "상위 사냥꾼 딜 1위", ez(s.u / .4)); b = A(s, "평타"); p.t(s.c, 140, "평타", 136, YE, ez((s.u - b + .1) / .4)); p.t(s.c, 262, "전체 딜의 39%", 56, WT, ez((s.u - b - .3) / .4), w="SemiBold"); return p
def q10(s):
    p = s.p(); lane(s, p, 60, prog(s), D6, gp); z = 88; W_ = ("쏘고", "움직이고", "멈추고"); g = 40; x = s.c - (sum(p.tw(w, z) for w in W_) + 2 * g) / 2
    for w in W_: p.t(x, 200, w, z, YE if w == "움직이고" else WT, s.a(w), "lm"); x += p.tw(w, z) + g
    p.t(s.c, 316, "이것만 반복", 64, YE, s.a("이것만")); return p
SHORT = [q1, row5, flow("누르는 순서", [("arc", "신비한", 0), ("aim", "조준", 0), ("snipe", "저격", 0)]), venom, q5, q7, stop, gap("평타 사이에 짧게", "짧게"), flow("멈춰 섰을 때", [("aim", "조준", 0), ("snipe", "저격", 0)], False), q10]
def plan(v):
    t = 0; o = []
    for i, n in enumerate(range(31, 41) if v else range(31)):
        q, vd = m.voice(n); le = .1 if v or i == 0 else .4 if i in (4, 10, 14, 18, 27) else .14; pad = (1. if v else 2.4) if n in (30, 40) else .18 if v else .34; k = round((le + vd + pad) * 30); o.append(dict(i=i, n=n, vf=q, vd=vd, le=le, k=k, t=t)); t += k / 30
    return o, t
TR = m.C + "dg28HuLT2C0_00001_00546.mp4"   # 공식 출시 예고편(조작창 없음)
# (문장, 그 문장 안 위치 0~1, 시작 초, 쓸 수 있는 길이, 세로 자르기 중심) 되도록 실제 속도로 보여 준다
BGS = [(0, 0, 9.0, 5.0, 0), (1, 0, 37.5, 2.3, 0), (1, .5, 124.1, 2.8, 0), (2, 0, 243.5, 3.8, 0), (2, .6, 247.9, 2.7, 0), (3, 0, 195.1, 6.5, 0), (4, 0, 62.1, 2.2, 0), (5, 0, 120., 3.3, 0), (6, 0, 45., 3.8, 0), (7, 0, 93.6, 2.9, 0), (8, 0, 168., 4.9, 0), (9, 0, 216.5, 2.5, 0), (10, 0, 181.5, 4.1, 0), (11, 0, 53., 2.2, 0), (12, 0, 207.6, 4.7, 0), (13, 0, 163.4, 3.3, 0), (14, 0, 186.05, 2.3, 0), (15, 0, 173.4, 2.65, 0), (16, 0, 282., 1.85, 0), (17, 0, 212.8, 3.2, 0), (17, .5, 251.6, 2.4, 0), (18, 0, 232.45, 3.6, 0), (18, .52, 236.55, 2.5, 0), (19, 0, 131.2, 2.5, 0), (20, 0, 25.3, 2.2, 0), (21, 0, 87.6, 5.2, 0), (22, 0, 14.5, 3.5, 0), (23, 0, 159., 1.7, 0), (24, 0, 219.45, 3.5, 0), (25, 0, 191., 3.3, 0), (25, .47, 202.4, 2.2, 0), (26, 0, 176.5, 2.2, 0), (26, .42, 134.5, 2.5, 0), (27, 0, 254.9, 1.5, 0), (28, 0, 161.45, 1.5, 0), (29, 0, 223.95, 1.45, 0), (30, 0, 324.95, 2.2, 0)]
BGV = [(0, 0, 314.5, 1.75, 640), (1, 0, 161.45, 1.5, 560), (2, 0, 62.1, 2.2, 420), (3, 0, 14.4, 3.6, 640), (4, 0, 120., 3., 420), (5, 0, 25.3, 2.2, 640), (6, 0, 232.45, 3.6, 860), (7, 0, 236.55, 2.5, 640), (8, 0, 88.6, 3.4, 420), (9, 0, 219.6, 3.3, 400)]; XF = 10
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
