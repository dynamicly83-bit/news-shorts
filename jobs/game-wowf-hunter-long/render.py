#!/usr/bin/env python3
"""사격 사냥꾼 롱폼(31문장)·쇼츠(10문장). 법사편 render.py 의 디자인(전체 화면 + 카드)을 그대로 쓰고 장면만 새로 그린다.
사용: render.py long|short out.mp4 · render.py pv long|short [번호...]"""
import json, os, sys
J = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, J + "/../game-wowf-magemana-long")
import render as m
from render import *
J = os.path.dirname(os.path.abspath(__file__)); OUT = "/tmp/hh"; os.makedirs(OUT, exist_ok=True)
Z = "TZsLFY8w-nw.mp4"; LN = json.load(open(J + "/voice.json"))["lines"]
SEC = [(0, "", Z, 441), (4, "", Z, 297.5), (10, "", Z, 385), (14, "", Z, 344), (18, "", Z, 62), (22, "", Z, 83), (27, "", Z, 151)]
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
        f = ez((u - tt) / .4); y = 160 + g * i; cc = (226, 233, 255) if i == cur and f > 0 else BGC
        if i == cur and f > 0: p.r(0, y - 58, p.W, y + 58, 26, mix((226, 233, 255), f))
        T(p, 26, y, str(i + 1), 44, BLU if f > 0 else (196, 202, 216), b=cc); p.ic(k, 128, y, 88, 1, f <= 0); f > 0 and (T(p, 196, y, NM[k], 48, b=cc), p.t(p.W - 24, y, q, 32, BLU if i == cur else SUB_, "rm", "SemiBold", b=cc))
    return p
def dotbar(p, y, f, lab, c=GRN): p.ic("serp", 44, y, 88); p.t(112, y - 26, lab, 32, SUB_, w="SemiBold"); p.bar(112, y + 4, p.W - 112, 26, f, c)
def lane(p, y, q, dots, segs=(), lab="평타", miss=()):   # 시간 줄: 점 = 평타, 막대 = 이동·시전
    x0 = 0; w = p.W; X = lambda t: x0 + 24 + (w - 48) * t; p.d.line((X(0) * SS, y * SS, X(1) * SS, y * SS), fill=LINE, width=5 * SS)
    for a, b, c, t in segs:
        if q > a: e = min(b, q); p.r(X(a), y - 21, max(X(a) + 4, X(e)), y + 21, 21, mix(c, .32)); (q > b or b - a > .2) and X(e) - X(a) > 70 and p.t((X(a) + X(e)) / 2, y, t, 26, c, "mm", "Bold", b=mix(c, .32))
    for t in miss: q >= t and (p.d.ellipse(((X(t) - 15) * SS, (y - 15) * SS, (X(t) + 15) * SS, (y + 15) * SS), fill=BGC, outline=COR, width=4 * SS))
    for t in dots: dot(p, X(t), y, 19 + 10 * max(0, 1 - abs(q - t) * 14) if q >= t else 11, BLU if q >= t else (205, 211, 226))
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
def s5(s, u): p = s.p(); [p.ic(k, 84 + i * 205, 210, 160, ez((u - .05 - i * .12) / .4)) for i, k in enumerate(("serp", "arc", "aim", "snipe"))]; T(p, 0, 430, "무엇부터 누를까?", 112, f=ez((u - .3) / .4), mw=p.W); return p
def s6(s, u):
    p = s.p(); b = s.at("신비한"); head(p, "독이 남아 있을 때", ez(u / .4)); dotbar(p, 190, .62 - .05 * u, "독사 쐐기의 독"); f = ez((u - b) / .4); p.ic("arc", 90, 430, 180, f); T(p, 216, 400, "신비한 사격", 84, f=f); p.t(216, 485, "가장 먼저", 44, BLU, f=ez((u - b - .5) / .4)); return p
def s7(s, u): return order(s, u, "독이 남아 있을 때", [("arc", "준비되면 바로", -9), ("aim", "그다음", s.at("조준")), ("snipe", "둘 다 못 쓸 때", s.at("둘 다"))])
def s8(s, u):
    p = s.p(); b, c = s.at("조준"), s.at("독사"); head(p, "독이 끝났을 때", ez(u / .4)); f = max(0, .25 - .25 * u / .9) if u < c else ez((u - c) / .5); dotbar(p, 190, f, "독사 쐐기의 독", GRN if f > .1 else COR); g = ez((u - c) / .4)
    p.ic("serp", 100, 440, 170, g); T(p, 0, 575, "독사 쐐기", 40, f=g); T(p, 250, 440, ">", 100, BLU, f=ez((u - c - .1) / .3)); h = ez((u - b) / .4); p.ic("aim", 430, 440, 170, h); T(p, 340, 575, "조준 사격", 40, SUB_, f=h); p.t(p.W, 440, "먼저 다시", 48, BLU, "rm", "ExtraBold", g); return p
def s9(s, u):
    p = s.p(); a, b = s.at("징표"), s.at("저격"); head(p, "전투 시작", ez(u / .4))
    for x, k, tt, q in ((0, "mark", a, "미리 걸기"), (420, "snipe", b - .3, "탱커에 맞춰")): f = ez((u - tt) / .4); p.ic(k, x + 90, 250, 180, ez(u / .4), f <= .5); T(p, x, 395, NM[k], 52, INK if f > .5 else SUB_, f=ez(u / .4)); p.t(x, 460, q, 38, BLU, f=f, w="SemiBold")
    T(p, 272, 250, "›", 120, BLU, f=ez((u - b + .2) / .3)); return p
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
    p = s.p(); b = s.at("빈손"); head(p, "신비한 사격이 준비됐는데", ez(u / .4)); p.ic("arc", 120, 270, 220, ez((u - .1) / .4)); r = 128; p.d.rounded_rectangle(((120 - r) * SS, (270 - r) * SS, (120 + r) * SS, (270 + r) * SS), 40 * SS, outline=mix(BLU, .5 + .5 * abs((u * 1.6) % 2 - 1)), width=7 * SS); t = max(0, u - .5); T(p, 300, 240, f"{t:.1f}초", 130, COR if u > b else INK); p.t(300, 345, "아직 안 누름", 42, SUB_, w="SemiBold", f=ez((u - b) / .4)); return p
def s17(s, u): return vs(s, u, "신비한 사격을 놀린 시간", ("상위", 3, BLU), ("하위", 6, COR), s.at("상위") - .1, s.at("하위") - .1, 7, "초", ("하위가 두 배", s.at("육 초") + .3), "전투 1분마다")
def s18(s, u):
    p = s.p(); b = s.at("기록을"); head(p, "평타를 기다리지 않는다" if u < b else "시전 중에도 평타는 나간다", ez((u - (0 if u < b else b)) / .35)); q = prog(s, u); sg = [(.06, .30, PUR, "조준 사격"), (.36, .42, SKY, ""), (.47, .80, PUR, "저격")]; lane(p, 250, q, [], sg, "스킬"); lane(p, 430, q, D6, (), "평타"); T(p, 0, 560, "평타는 밀리지 않았다", 54, BLU, f=ez((u - s.at("시전")) / .4)); return p
def s19(s, u):
    p = s.p(); b = A(s, "움직", 1.); head(p, "평타가 멈추는 순간", ez(u / .4)); q = prog(s, u); k = max(.2, prog(s, b)); k = min(k, .5); q = q if u < b else k + (1 - k) * min(1, (u - b) / max(.4, s.le + s.vd - b)); dots = [t for t in (.03, .17, .31, .45) if t < k]; lane(p, 250, q, dots, [(k, .98, COR, "")], "평타 · 빨간 구간은 이동 중", [t for t in (.45, .59, .73, .87) if t > k + .03]); T(p, 0, 450, "움직이면 멈춘다", 104, COR, f=ez((u - b) / .4), mw=p.W); return p
def s20(s, u):
    p = s.p(); b = A(s, "삼십구", A(s, "평타", .5)); head(p, "상위 사냥꾼의 딜 비중", ez(u / .4)); D = [("평타 (자동 사격)", 39, BLU, None), ("조준 사격", 18, SKY, "aim"), ("신비한 사격", 15, PUR, "arc"), ("독사 쐐기", 13, GRN, "serp")]; y0 = 120 if not s.v else 100; g = (p.H - y0) / 4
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
    for x, k, w, q in ((0, "aim", "조준", "시전 2초 안팎"), (420, "snipe", "저격", "가장 긴 시전")): f = ez((u - A(s, w)) / .4); p.ic(k, x + 90, 240, 180, f); T(p, x, 385, NM[k], 54, f=f); p.t(x, 450, q, 34, SUB_, w="SemiBold", f=f)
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
def bgcmd(v, f, ss, n):   # 방송인 얼굴이 없는 영상이라 거의 원본 크기
    c = "404:718:438:0" if v else "1180:664:50:0"; W, H = m.WH(v)
    return ["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{ss:.2f}", "-t", f"{n / 30 + 1:.3f}", "-i", m.C + f, "-vf", f"crop={c},fps=30,tpad=stop_mode=clone:stop_duration=30,scale={W}:{H}:flags=lanczos,unsharp=5:5:0.8:3:3:0.0,eq=gamma=1.42:contrast=1.08:saturation=1.12", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
def groups(v, Ps):
    sc = [(0, "", Z, 441), (3, "", Z, 300), (6, "", Z, 62)] if v else SEC; return [(v, i, [p for p in Ps if c[0] <= p["i"] < (sc[i + 1][0] if i + 1 < len(sc) else 99)], c, f"{OUT}/{'S' if v else 'L'}{i}.mp4") for i, c in enumerate(sc)]
for k in ("J", "OUT", "LN", "SUBS", "ICN", "NM", "LONG", "SHORT", "plan", "bgcmd", "groups"): setattr(m, k, globals()[k])
def pv(v, sel):
    ims = [m.still(v, i, r).resize((270, 480) if v else (640, 360), Image.LANCZOS) for i in ([q - 1 for q in sel] or range(10 if v else 31)) for r in ((.5, .98) if v else (.55, .98))]; c = 7 if v else 4; w, h = ims[0].size; o = Image.new("RGB", (w * c, h * -(-len(ims) // c))); [o.paste(x, (i % c * w, i // c * h)) for i, x in enumerate(ims)]; o.save(f"{OUT}/pv_{'s' if v else 'l'}.jpg", quality=88)
if __name__ == "__main__": pv(sys.argv[2] == "short", [int(q) for q in sys.argv[3:]]) if sys.argv[1] == "pv" else m.make(sys.argv[1] == "short", sys.argv[2])
