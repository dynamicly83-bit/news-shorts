#!/usr/bin/env python3
"""사격 사냥꾼 롱폼(31문장)·쇼츠(10문장). 조작창 없는 공식 예고편 장면을 배경으로만 깔고, 가운데 반투명 유리판에 얇은 그래픽을 얹는다.
사용: render.py long|short out.mp4 · render.py pv long|short [번호...]"""
import cv2, json, os, re, sys
J = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, J + "/../game-wowf-magemana-long")
import render as m
from render import *
J = os.path.dirname(os.path.abspath(__file__)); OUT = "/tmp/hh"; os.makedirs(OUT, exist_ok=True)
Z = "TZsLFY8w-nw.mp4"; LN = json.load(open(J + "/voice.json"))["lines"]
BLU = GRN = (12, 128, 98); COR = (224, 104, 66); PUR, SKY = (92, 104, 140), (150, 168, 186); NUM = re.compile(r"^[\d.,%초번 ]+$")   # 색은 초록 하나와 강조 주황만
_F = {w: functools.lru_cache(None)(lambda z, w=w: ImageFont.truetype(f"{m.RT}/assets/fonts/Pretendard-{w}.otf", int(z * SS))) for w in ("Light", "Regular", "Medium", "SemiBold", "Bold")}
def t_(s, x, y, q, z, c=INK, a="lm", w="Bold", f=1., mw=None, b=m.BGC):   # 숫자는 얇고 크게, 글은 한 단계 가볍게
    if f <= 0: return
    w = "Light" if NUM.match(q) and z >= 44 else {"ExtraBold": "SemiBold", "Bold": "SemiBold", "SemiBold": "Medium"}.get(w, w); z = z * 1.14 if w == "Light" else z
    while mw and s.d.textlength(q, font=_F[w](z)) > mw * SS and z > 18: z -= 1
    s.d.text((x * SS, (y + 10 * (1 - f)) * SS), q, font=_F[w](z), fill=mix(c, f, b), anchor=a)
def bar_(s, x, y, w, h, f, c, bg=(218, 223, 228)): k = max(8, h * .36); y += (h - k) / 2; s.r(x, y, x + w, y + k, k / 2, bg); f > .004 and s.r(x, y, x + max(k, w * f), y + k, k / 2, c)
P.t, P.bar = t_, bar_
class S(m.S):
    def __init__(s, n, le, vd, v): m.S.__init__(s, n, le, vd, v); s.W, s.H = (860, 545) if v else (1040, 600)
SUBS = [("구백육십삼 대 칠백팔십", "963 대 780"), ("이 분대 전투", "2분대 전투"), ("이십 퍼센트", "20%"), ("삼분의 일", "3분의 1"), ("십오 초", "15초"), ("이십칠 퍼센트", "27%"), ("팔 퍼센트", "8%"), ("일 분에", "1분에"), ("상위는 삼 초", "상위는 3초"), ("하위는 육 초", "하위는 6초"), ("삼십구 퍼센트", "39%"), ("일 위", "1위"), ("팔 야드", "8야드"), ("십사 야드", "14야드"), ("열에 아홉은", "10번 중 9번은"), ("영점구 초", "0.9초"), ("일점삼 초", "1.3초")]
ICN = dict(serp="ability_hunter_quickshot", arc="ability_impalingbolt", aim="inv_spear_07", snipe="hunter_pvp_snipershot", rapid="ability_hunter_runningshot", mark="ability_hunter_snipershot")
NM = dict(serp="독사 쐐기", arc="신비한 사격", aim="조준 사격", snipe="저격", rapid="속사", mark="사냥꾼의 징표")
def A(s, w, d=.3):
    try: return s.at(w)
    except ValueError: return d
T = lambda p, x, y, q, z, c=INK, f=1., **k: p.t(x, y, q, z, c, f=f, w=k.pop("w", "ExtraBold"), **k)
def dot(p, x, y, r, c): p.d.ellipse(((x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS), fill=c)
def order(s, u, ttl, D):   # 누를 순서
    p = s.p(); head(p, ttl, ez(u / .4)); g = 138 if len(D) > 2 else 170; cur = max([i for i, d in enumerate(D) if u > d[2]] or [-1])
    for i, (k, q, tt) in enumerate(D):
        f = ez((u - tt) / .4); y = 160 + g * i; cc = (222, 240, 233) if i == cur and f > 0 else BGC
        if i == cur and f > 0: p.r(0, y - 58, p.W, y + 58, 26, mix((222, 240, 233), f))
        T(p, 26, y, str(i + 1), 44, BLU if f > 0 else (196, 202, 216), b=cc); p.ic(k, 128, y, 88, 1, f <= 0); f > 0 and (T(p, 196, y, NM[k], 48, b=cc), p.t(p.W - 24, y, q, 32, BLU if i == cur else SUB_, "rm", "SemiBold", b=cc))
    return p
def dotbar(p, y, f, lab, c=GRN): p.ic("serp", 44, y, 88); p.t(112, y - 26, lab, 32, SUB_, w="SemiBold"); p.bar(112, y + 4, p.W - 112, 26, f, c)
def lane(p, y, q, dots, segs=(), lab="평타", miss=()):   # 시간 줄: 점 = 평타, 막대 = 이동·시전
    x0 = 0; w = p.W; X = lambda t: x0 + 24 + (w - 48) * t; p.d.line((X(0) * SS, y * SS, X(1) * SS, y * SS), fill=(206, 212, 218), width=3 * SS)
    for a, b, c, t in segs:
        if q > a: e = min(b, q); p.r(X(a), y - 19, max(X(a) + 4, X(e)), y + 19, 19, mix(c, .2)); (q > b or b - a > .2) and X(e) - X(a) > 70 and p.t((X(a) + X(e)) / 2, y, t, 26, c, "mm", "Bold", b=mix(c, .2))
    for t in miss: q >= t and (p.d.ellipse(((X(t) - 15) * SS, (y - 15) * SS, (X(t) + 15) * SS, (y + 15) * SS), fill=BGC, outline=COR, width=4 * SS))
    for t in dots: dot(p, X(t), y, 15 + 9 * max(0, 1 - abs(q - t) * 14) if q >= t else 8, INK if q >= t else (205, 211, 226))
    if 0 < q < 1: p.d.line((X(q) * SS, (y - 46) * SS, X(q) * SS, (y + 46) * SS), fill=INK, width=3 * SS)
    lab and p.t(0, y - 72, lab, 30, SUB_, w="SemiBold")
D6 = [.03 + .188 * i for i in range(6)]; gp = [(t + .028, t + .145, GRN, "이동") for t in D6[:5]]
prog = lambda s, u, a=.2, r=.95: max(0, min(1, (u - a) / max(.5, (s.le + s.vd) * r - a)))
# ---------- 롱폼 ----------
def s1(s, u):
    p = s.p(); head(p, "장비 점수가 비슷한 17쌍", ez(u / .4) if u > 0 else 1)
    for i, (n, c) in enumerate((("상위", BLU), ("하위", COR))): f = ez((u + .1 - i * .25) / .8); y = 170 + 170 * i; p.t(0, y + 24, n + " 사냥꾼", 36, c); p.t(p.W, y + 20, f"{62.5 * f:.1f}", 80, INK, "rm", "ExtraBold"); p.bar(0, y + 70, p.W, 28, .84 * f, c)
    T(p, 0, 560, "장비 점수는 같다", 60, f=ez((u - s.at("짝을")) / .4)); return p
def s2(s, u): return vs(s, u, "초당 딜", ("상위", 963, BLU), ("하위", 780, COR), s.at("구백육십삼") - .2, s.at("칠백팔십") - .2, 1050, note=("왜 차이가 날까?", s.at("칠백팔십") + .7), sub="장비 점수가 비슷한 17쌍")
def s3(s, u): a = s.at("상위도"); return vs(s, u, "끝났을 때 남은 마나", ("상위", 23, BLU), ("하위", 28, COR), a, a + .5, 100, "%", ("마나 탓은 아니었다", s.at("이십 퍼센트")), "전투 시간 2분대 기준")
def s4(s, u): p = s.p(); f = ez((u - .3) / 1.1); head(p, "딜 차이 가운데 손의 몫", ez(u / .4)); p.ring(150, 330, 130, .35 * f, BLU, 34); T(p, 330, 290, "약 3분의 1", 92, BLU, f=ez((u - s.at("삼분의")) / .4), mw=p.W - 330); p.t(330, 385, "기술 횟수 · 평타 유지", 38, SUB_, w="SemiBold", f=ez((u - s.at("손에서")) / .4)); return p
def s5(s, u): p = s.p(); [p.ic(k, p.W / 8 + i * p.W / 4, 200, 150, ez((u - .05 - i * .12) / .4)) for i, k in enumerate(("serp", "arc", "aim", "snipe"))]; T(p, p.W / 2, 400, "무엇부터 누를까?", 96, a="mm", f=ez((u - .3) / .4), mw=p.W); return p
def s6(s, u):
    p = s.p(); b = s.at("신비한"); head(p, "독이 남아 있을 때", ez(u / .4)); dotbar(p, 190, .62 - .05 * u, "독사 쐐기의 독"); f = ez((u - b) / .4); p.ic("arc", 90, 430, 180, f); T(p, 216, 400, "신비한 사격", 84, f=f); p.t(216, 485, "가장 먼저", 44, BLU, f=ez((u - b - .5) / .4)); return p
def s7(s, u): return order(s, u, "독이 남아 있을 때", [("arc", "준비되면 바로", -9), ("aim", "그다음", s.at("조준")), ("snipe", "둘 다 못 쓸 때", s.at("둘 다"))])
def s8(s, u):
    p = s.p(); b, c = s.at("조준"), s.at("독사"); head(p, "독이 끝났을 때", ez(u / .4)); f = max(0, .25 - .25 * u / .9) if u < c else ez((u - c) / .5); dotbar(p, 190, f, "독사 쐐기의 독", GRN if f > .1 else COR); g = ez((u - c) / .4)
    p.ic("serp", 100, 440, 170, g); T(p, 0, 575, "독사 쐐기", 40, f=g); T(p, 250, 440, ">", 100, BLU, f=ez((u - c - .1) / .3)); h = ez((u - b) / .4); p.ic("aim", 430, 440, 170, h); T(p, 340, 575, "조준 사격", 40, SUB_, f=h); p.t(p.W, 440, "먼저 다시", 48, BLU, "rm", "ExtraBold", g); return p
def s9(s, u):
    p = s.p(); a, b = s.at("징표"), s.at("저격"); head(p, "전투 시작", ez(u / .4))
    for x, k, tt, q in ((0, "mark", a, "미리 걸기"), (p.W / 2, "snipe", b - .3, "탱커에 맞춰")): f = ez((u - tt) / .4); p.ic(k, x + 90, 250, 180, ez(u / .4), f <= .5); T(p, x, 395, NM[k], 52, INK if f > .5 else SUB_, f=ez(u / .4)); p.t(x, 460, q, 38, BLU, f=f, w="SemiBold")
    T(p, p.W / 2 - 90, 250, "›", 120, BLU, f=ez((u - b + .2) / .3)); return p
def s10(s, u): p = s.p(); f = ez((u - .05) / .4); p.ic("rapid", 110, 200, 220, f); T(p, 260, 160, "속사", 104, f=f); p.t(260, 255, "공격 속도 증가", 38, SUB_, w="SemiBold", f=f); T(p, 0, 430, "전투 초반에 바로", 104, BLU, f=ez((u - s.at("전투")) / .4), mw=p.W); return p
def s11(s, u):
    p = s.p(); head(p, "독사 쐐기 관리", ez(u / .4)); c = A(s, "바로"); f = 1 - u / c if u < c else ez((u - c) / .45) - .06 * max(0, u - c - .45); dotbar(p, 200, max(0, f), "남은 독", GRN if f > .15 else COR); T(p, 0, 420, "끝나면", 110, f=ez((u - A(s, "끝나면")) / .4)); T(p, 350, 420, "바로 다시", 110, GRN, f=ez((u - c) / .4), mw=p.W - 350); return p
def s12(s, u):
    p = s.p(); a, b = s.at("십오"), s.at("상위도"); head(p, "다시 걸기까지 걸린 시간", ez(u / .4))
    for i, (n, v, c, tt) in enumerate((("독 지속 시간", 15, GRN, a), ("상위가 다시 건 간격", 15.9, BLU, b))): f = ez((u - tt + .2) / .8); y = 170 + 190 * i; p.t(0, y + 24, n, 36, c); f > 0 and p.t(p.W, y + 20, f"{v * f:.0f}초" if i == 0 else f"{v * f:.1f}초", 80, INK, "rm", "ExtraBold"); p.bar(0, y + 70, p.W, 28, v / 18 * f, c)
    return p
def s13(s, u):
    p = s.p(); head(p, "너무 일찍 걸면", ez(u / .4)); f = ez((u - .3) / .8); dotbar(p, 190, .5, "남은 독"); x = 112 + (p.W - 112) * .5; p.r(x * f + 112 * (1 - f), 194, 112 + (p.W - 112) * .5, 220, 13, mix(COR, .8)) if 0 < f else None
    for i, (q, w) in enumerate((("남은 독", "남은 독"), ("마나", "마나도"), ("누를 기회", "누를"))): g = ez((u - s.at(w)) / .35); y = 330 + 92 * i; p.t(0, y, "−", 60, COR, w="ExtraBold", f=g); T(p, 60, y, q, 60, f=g)
    return p
def s14(s, u): return vs(s, u, "너무 일찍 덮어쓴 비율", ("상위", 8, BLU), ("하위", 27, COR), s.at("상위") - .1, s.at("하위") - .1, 32, "%", sub="독이 2초 넘게 남았는데 다시 건 경우")
def s15(s, u): p = s.p(); m_ = p.H / 2; T(p, 0, m_ - 80, "준비된 스킬", 116, f=ez(u / .4)); T(p, 0, m_ + 60, "놀리지 않기", 116, BLU, f=ez((u - .25) / .4)); return p
def s16(s, u):
    p = s.p(); b = s.at("빈손"); head(p, "신비한 사격이 준비됐는데", ez(u / .4)); p.ic("arc", 134, 270, 220, ez((u - .1) / .4)); r = 128; p.d.rounded_rectangle(((134 - r) * SS, (270 - r) * SS, (134 + r) * SS, (270 + r) * SS), 40 * SS, outline=mix(BLU, .5 + .5 * abs((u * 1.6) % 2 - 1)), width=7 * SS); t = max(0, u - .5); T(p, 300, 240, f"{t:.1f}초", 130, COR if u > b else INK); p.t(300, 345, "아직 안 누름", 42, SUB_, w="SemiBold", f=ez((u - b) / .4)); return p
def s17(s, u): return vs(s, u, "신비한 사격을 놀린 시간", ("상위", 3, BLU), ("하위", 6, COR), s.at("상위") - .1, s.at("하위") - .1, 7, "초", ("하위가 두 배", s.at("육 초") + .3), "전투 1분마다")
def s18(s, u):
    p = s.p(); b = s.at("기록을"); head(p, "평타를 기다리지 않는다" if u < b else "시전 중에도 평타는 나간다", ez((u - (0 if u < b else b)) / .35)); q = prog(s, u); sg = [(.06, .30, PUR, "조준 사격"), (.36, .42, SKY, ""), (.47, .80, PUR, "저격")]; lane(p, 250, q, [], sg, "스킬"); lane(p, 430, q, D6, (), "평타"); T(p, 0, 560, "평타는 밀리지 않았다", 54, BLU, f=ez((u - s.at("시전")) / .4)); return p
def s19(s, u):
    p = s.p(); b = A(s, "움직", 1.); head(p, "평타가 멈추는 순간", ez(u / .4)); q = prog(s, u); k = max(.2, prog(s, b)); k = min(k, .5); q = q if u < b else k + (1 - k) * min(1, (u - b) / max(.4, s.le + s.vd - b)); dots = [t for t in (.03, .17, .31, .45) if t < k]; lane(p, 250, q, dots, [(k, .98, COR, "")], "평타 · 주황 구간은 이동 중", [t for t in (.45, .59, .73, .87) if t > k + .03]); T(p, 0, 450, "움직이면 멈춘다", 104, COR, f=ez((u - b) / .4), mw=p.W); return p
def s20(s, u):
    p = s.p(); b = A(s, "삼십구", A(s, "평타", .5)); head(p, "상위 사냥꾼의 딜 비중", ez(u / .4)); D = [("평타 (자동 사격)", 39, BLU, None), ("조준 사격", 18, SKY, "aim"), ("신비한 사격", 15, PUR, "arc"), ("독사 쐐기", 13, (186, 196, 204), "serp")]; y0 = 120 if not s.v else 100; g = (p.H - y0) / 4
    for i, (n, v, c, k) in enumerate(D): f = ez((u - (b - .2 if i == 0 else .1 + .1 * i)) / .7); y = y0 + g * i + g * .4; big = i == 0; p.t(0, y - 10, n if f > 0 else "?", 42 if big else 32, (c if big else INK) if f > 0 else (190, 196, 212), w="ExtraBold" if big else "SemiBold"); f > 0 and p.t(p.W, y - 12, f"{round(v * f)}%", 76 if big else 42, c if big else INK, "rm", "ExtraBold"); p.bar(0, y + 26, p.W, 18, v / 39 * f, c)
    return p
def s21(s, u): p = s.p(); head(p, "움직일 자리는 여기", ez(u / .4)); lane(p, 250, 1, D6, gp if u > .5 else ()); T(p, 0, 450, "평타와 평타 사이", 108, GRN, f=ez((u - s.at("평타와")) / .4), mw=p.W); return p
def s22(s, u):
    p = s.p(); y = 210 if not s.v else 190; head(p, "짧게 움직이는 법", ez(u / .4)); lane(p, y, prog(s, u), D6, gp); w = [("평타", "평타", BLU), ("짧게 이동", "짧게", GRN), ("멈춤", "멈춥", INK)]; tt = [A(s, a, .2 + .5 * i) for i, (_, a, _) in enumerate(w)]; tt = [.1, tt[1], tt[2]] if '멈춥' in s.t else [.1, .7, 1.3]; x = 0
    for i, (q, _, c) in enumerate(w): f = ez((u - tt[i]) / .35); T(p, x, 430 if not s.v else 400, q, 76, c, f=f); x += p.tw(q, 76, "ExtraBold") + 26; i < 2 and (T(p, x, 430 if not s.v else 400, "›", 76, SUB_, f=f), x := x + 52)
    return p
def s23(s, u):
    p = s.p(); head(p, "움직이면서 누를 수 있는 기술", ez(u / .4)); q = prog(s, u); lane(p, 230, q, D6, gp); X = lambda t: 24 + (p.W - 48) * t; [q > t + .06 and p.ic("arc", X(t + .086), 312, 62, ez((q - t - .06) / .05)) for t in (D6[0], D6[2], D6[4])]; f = ez((u - .2) / .4); p.ic("arc", 56, 500, 112, f); T(p, 136, 475, "신비한 사격", 62, f=f); p.t(136, 535, "즉시 나가서 걸으면서 쏠 수 있다", 34, SUB_, w="SemiBold", f=f, mw=p.W - 136); return p
def s24(s, u):
    p = s.p(); head(p, "멈춰 섰을 때 쓰는 기술", ez(u / .4))
    for x, k, w, q in ((0, "aim", "조준", "시전 2초 안팎"), (p.W / 2, "snipe", "저격", "가장 긴 시전")): f = ez((u - A(s, w)) / .4); p.ic(k, x + 90, 240, 180, f); T(p, x, 385, NM[k], 54, f=f); p.t(x, 450, q, 34, SUB_, w="SemiBold", f=f)
    return p
def s25(s, u):
    p = s.p(); b = s.at("짧게"); head(p, "멀리 가야 할 때", ez(u / .4)); q = min(1, u / max(.5, b - .2)); lane(p, 220, q, [.03], [(.07, .93, COR, "")], "한 번에 이동", D6[1:5]); u > b - .3 and lane(p, 440, min(1, (u - b + .3) / max(.5, s.le + s.vd - b)), D6, gp, "짧게 끊어서"); return p
def s26(s, u):
    p = s.p(); a, b = s.at("절반"), s.at("열에"); head(p, "상위 사냥꾼이 움직인 거리별", ez(u / .4))
    for i, (n, q, v, c, tt) in enumerate((("8야드 안쪽", "손해 없음", 56, GRN, a), ("14야드 넘게", "평타 밀림", 89, COR, b))): f = ez((u - tt + .3) / .8); y = 160 + 215 * i; T(p, 0, y + 24, n, 46); f > 0 and p.t(p.W, y + 20, f"{q} {round(v * f)}%", 50, c, "rm", "ExtraBold"); p.bar(0, y + 72, p.W, 30, v / 100 * f, c)
    return p
def s27(s, u):
    p = s.p(); b, c = s.at("상위"), s.at("하위"); t2 = u > b - .7; head(p, "한 번 움직일 때 놓친 시간" if t2 else "1분에 움직인 횟수", ez((u - (b - .7 if t2 else 0)) / .4))
    for i, (n, k, v, tt, mv) in enumerate((("상위", BLU, .9, b, 6.5), ("하위", COR, 1.3, c, 6.3))):
        y = 150 + 215 * i; p.t(0, y + 20, n, 38, k); w = v * ez((u - tt) / .9) if t2 else mv * ez((u - .1) / .8); w > 0 and p.t(p.W, y + 14, f"{w:.1f}" + ("초" if t2 else "번"), 88, INK, "rm", "ExtraBold"); p.bar(0, y + 76, p.W, 28, w / (1.6 if t2 else 8), k)
    return p
CK = [("serp", "독사는 끝나면 바로 다시"), ("arc", "평소엔 신비한 사격부터"), (None, "무빙은 평타 사이에 짧게")]
def chk(n):
    def f_(s, u):
        p = s.p(); head(p, "오늘의 핵심", 1)
        for i, (k, q) in enumerate(CK[:n]):
            f = ez((u - .1) / .4) if i == n - 1 else 1; y = 190 + 140 * i
            if k: p.ic(k, 50, y, 96, f)
            elif f > 0: p.r(2, y - 48, 98, y + 48, 21, mix(GRN, .2 * f)); [dot(p, 22 + 56 * j, y, 11, mix(BLU, f)) for j in (0, 1)]; p.r(36, y - 6, 64, y + 6, 6, mix(GRN, f))
            T(p, 126, y, q, 58, INK if i == n - 1 else SUB_, f=f, mw=p.W - 126)
        return p
    return f_
def s31(s, u): p = s.p(); m_ = p.H / 2; T(p, 0, m_ - 90, "장비를 바꾸기 전에", 84, SUB_, f=ez(u / .4)); T(p, 0, m_ + 50, "이것부터 바꾸세요", 104, BLU, f=ez((u - s.at("이것부터")) / .4), mw=p.W); return p
# ---------- 쇼츠 ----------
def q1(s, u): p = s.p(); T(p, 0, 80, "사격 사냥꾼", 64, BLU); T(p, 0, 215, "딜 1위 기술은", 128, mw=p.W); T(p, 0, 365, "따로 있습니다", 128, mw=p.W); return p
def q3(s, u): return order(s, u, "누르는 순서", [("arc", "준비되면 바로", .05), ("aim", "그다음", s.at("조준")), ("snipe", "둘 다 못 쓸 때", s.at("저격"))])
def q5(s, u): p = s.p(); p.ic("arc", 110, 160, 200, ez(u / .4)); T(p, 250, 120, "준비됐다면", 84, f=ez((u - .1) / .4)); T(p, 250, 225, "바로 누르기", 84, BLU, f=ez((u - s.at("바로")) / .35)); p.t(0, 370, "평타를 기다릴 필요가 없다", 44, SUB_, w="SemiBold", f=ez((u - .8) / .4)); return p
def q10(s, u):
    p = s.p(); lane(p, 110, prog(s, u), D6, gp, "")
    for i, (q, w, c) in enumerate((("쏘고", "쏘고", BLU), ("움직이고", "움직이고", GRN), ("멈추고", "멈추고", INK))): T(p, [0, 245, 590][i], 290, q, 92, c, f=ez((u - s.at(w)) / .35))
    T(p, 0, 430, "이것만 반복", 80, f=ez((u - s.at("이것만")) / .4)); return p
LONG = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19, s20, s21, s22, s23, s24, s25, s26, s27, chk(1), chk(2), chk(3), s31]; SHORT = [q1, s5, q3, s11, q5, s20, s19, s22, s24, q10]
def plan(v):
    t = 0; o = []
    for i, n in enumerate(range(31, 41) if v else range(31)):
        q, vd = m.voice(n); le = .1 if v or i == 0 else .4 if i in (4, 10, 14, 18, 27) else .14; pad = (1. if v else 2.4) if n in (30, 40) else .18 if v else .34; k = round((le + vd + pad) * 30); o.append(dict(i=i, n=n, vf=q, vd=vd, le=le, k=k, t=t)); t += k / 30
    return o, t
TR = m.C + "dg28HuLT2C0_00001_00546.mp4"   # 공식 출시 예고편(조작창 없음)
BGS = [(0, 159.6, 2.8, 640), (2, 163.3, 3., 700), (4, 243.3, 3.5, 560), (6, 120., 3., 420), (8, 62.1, 2., 400), (10, 28., 1.9, 640), (12, 251.6, 3., 640), (14, 186., 2.3, 800), (16, 9., 2.6, 640), (18, 232.4, 3.6, 640), (19, 236.5, 2.7, 640), (20, 25.3, 2.2, 640), (22, 87.5, 3., 420), (24, 14.5, 3., 640), (25, 194.8, 3., 700), (26, 173.3, 2.6, 560), (27, 37.4, 2.3, 700), (29, 324.8, 2.2, 700)]
BGV = [(0, 159.6, 2.8, 560), (2, 62.1, 2., 420), (4, 120., 3., 420), (6, 232.4, 3.6, 760), (8, 87.5, 3., 420), (9, 25.3, 2.2, 640)]; XF = 15
def bgs(v, Ps):   # 장면마다 필요한 길이만큼 천천히 늘려 둔다
    B = BGV if v else BGS; N = sum(p["k"] for p in Ps); fr = {p["i"]: round(p["t"] * 30) for p in Ps}; o = []
    for j, (i, ss, d, cx) in enumerate(B): a = fr[i]; b = fr[B[j + 1][0]] if j + 1 < len(B) else N; o.append((a, b + XF, ss, d, cx, f"{OUT}/bg{'s' if v else 'l'}{j:02d}_{ss}_{b - a}.mp4"))
    return o
def bgmake(a):
    (f0, f1, ss, d, cx, out), v = a; n = f1 - f0; W, H = m.WH(v); k = n / 30 / d
    if os.path.exists(out): return out
    c = f"crop=406:720:{cx - 203}:0," if v else ""
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", str(ss), "-t", str(d), "-i", TR, "-an", "-vf", f"{c}setpts={k:.4f}*(PTS-STARTPTS),minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:scd=none,tpad=stop_mode=clone:stop_duration=3,scale={W}:{H}:flags=lanczos,unsharp=5:5:0.6:3:3:0,eq=gamma=1.14:saturation=1.08", "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", out + ".t.mp4"], check=True); os.rename(out + ".t.mp4", out); return out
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
PD = lambda v: (46, 44) if v else (72, 60); SC = lambda v: .94 if v else 1.16
@functools.lru_cache(64)
def mask(w, h, r=44): return np.asarray(m.rrect(w, h, r, 255)).astype(np.float32)[..., None] / 255
@functools.lru_cache(16)
def capl(ls, z, v):   # 자막: 상자 없이 흰 글씨와 부드러운 그림자
    f = _F["SemiBold"](z / SS * 1.0); d = ImageDraw.Draw(Image.new("L", (4, 4))); lh = int(z * 1.36); w = int(max(d.textlength(l, font=f) for l in ls)) + 160; h = lh * len(ls) + 120; a = Image.new("L", (w, h), 0); d = ImageDraw.Draw(a); [d.text((w / 2, 60 + lh * (i + .5)), l, font=f, fill=255, anchor="mm") for i, l in enumerate(ls)]; o = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for r, k in ((20, 1.5), (5, .95)): b = a.filter(ImageFilter.GaussianBlur(r)).point(lambda q, k=k: min(225, int(q * k))); l = Image.new("RGBA", (w, h), (10, 20, 24, 0)); l.putalpha(b); o.alpha_composite(l)
    l = Image.new("RGBA", (w, h), (255, 255, 255, 0)); l.putalpha(a); o.alpha_composite(l); return o
def info(v, p): fn = (SHORT if v else LONG)[p["i"]]; s = S(p["n"], p["le"], p["vd"], v); return fn, s, m.cardh(fn, s), caps(LN[p["n"]], p["vd"], p["le"], 800 if v else 1500, 54 if v else 52)
def frame(v, p, I, ph, u, fr):
    fn, s, ch, cs = I; W, H = m.WH(v); q = fn(s, u); k = SC(v); px, py = PD(v); w = int(q.W * k); h = int(ch * k); e = ez((u + .03) / .45); hh = int(ph + (h - ph) * e) if ph else h; cw, cH = w + px * 2, hh + py * 2; x = (W - cw) // 2; y = (770 if v else 462) - cH // 2; o = fr.copy()
    R = o[y:y + cH, x:x + cw]; sm = cv2.resize(R, (cw // 10, cH // 10), interpolation=cv2.INTER_AREA); gl = cv2.resize(cv2.GaussianBlur(sm, (0, 0), 3.2), (cw, cH), interpolation=cv2.INTER_CUBIC).astype(np.float32); gl = gl * .17 + 255 * .83   # 유리
    im = np.asarray(q.im.crop((0, 0, q.W * SS, ch * SS)).resize((w, h), Image.LANCZOS)).astype(np.float32) / np.array(m.BGC, np.float32); f = e if p["i"] else 1.; c = gl[py:py + min(h, hh + py), px:px + w]; c *= np.clip(1 - (1 - im[:c.shape[0]]) * f, 0, 1); M = mask(cw, cH); g = 50; xa, xb, ya, yb = max(0, x - g), min(W, x + cw + g), max(0, y - g), min(H, y + cH + g + 14); sh = np.zeros((yb - ya, xb - xa), np.float32); sh[y + 14 - ya:y + 14 - ya + cH, x - xa:x - xa + cw] = M[..., 0]; sh = cv2.resize(cv2.GaussianBlur(cv2.resize(sh, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (0, 0), 6), (sh.shape[1], sh.shape[0]))[..., None] * .26; A_ = o[ya:yb, xa:xb]; A_[:] = (A_ * (1 - sh) + np.array((14, 26, 30)) * sh).astype(np.uint8); R = o[y:y + cH, x:x + cw]; M2 = np.zeros_like(M); M2[2:-2, 2:-2] = mask(cw - 4, cH - 4, 42); gl = gl * M2 + 255 * (1 - M2); R[:] = (R * (1 - M) + gl * M).astype(np.uint8)
    for a, b, ls in cs:
        if a <= u < b or (u < cs[0][0] and a == cs[0][0]): t = capl(tuple(ls), 54 if v else 52, v); i = Image.fromarray(o); i.paste(t, (W // 2 - t.width // 2, (1330 if v else 972) - t.height // 2), t); return np.asarray(i)
    return o
def ctx(v):
    Ps, t = plan(v); B = bgs(v, Ps); I = [info(v, p) for p in Ps]; return Ps, t, B, I
def chunk(a):
    v, f0, f1, out = a; Ps, t, B, I = ctx(v); W, H = m.WH(v); R = Rd(B, v, f0); e = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709", out], stdin=subprocess.PIPE); k = 0
    for p, i in zip(Ps, I):
        for j in range(p["k"]):
            if f0 <= k < f1: e.stdin.write(frame(v, p, i, int(I[p["i"] - 1][2] * SC(v)) if p["i"] else 0, j / 30, R.get(k)).tobytes())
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
    Ps, t, B, I = ctx(v); W, H = m.WH(v); ims = []
    for i in ([q - 1 for q in sel] or range(len(Ps))):
        p = Ps[i]; f = round(p["t"] * 30); b = [b for b in B if b[0] <= f][-1]
        for r in (.55, .98): u = (p["le"] + p["vd"]) * r; raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(b[2] + b[3] * .5), "-i", TR, "-vf", (f"crop=406:720:{b[4] - 203}:0," if v else "") + f"scale={W}:{H}:flags=lanczos,eq=gamma=1.14:saturation=1.08", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout; ims.append(Image.fromarray(frame(v, p, I[i], 0, u, np.frombuffer(raw, np.uint8).reshape(H, W, 3))).resize((270, 480) if v else (640, 360), Image.LANCZOS))
    c = 7 if v else 4; w, h = ims[0].size; o = Image.new("RGB", (w * c, h * -(-len(ims) // c))); [o.paste(x, (i % c * w, i // c * h)) for i, x in enumerate(ims)]; o.save(f"{OUT}/pv_{'s' if v else 'l'}.jpg", quality=90)
if __name__ == "__main__": pv(sys.argv[2] == "short", [int(q) for q in sys.argv[3:]]) if sys.argv[1] == "pv" else make(sys.argv[1] == "short", sys.argv[2])
