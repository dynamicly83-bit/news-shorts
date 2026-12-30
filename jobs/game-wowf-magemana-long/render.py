#!/usr/bin/env python3
"""비전 법사 롱폼(30문장)·쇼츠(9문장) — 전체 화면판.
게임 화면을 전체에 깔고(확대 최소) 그 위에 밝은 카드 하나와 자막만 얹는다. 외곽선·그림자 글씨를 쓰지 않는다.
사용: render.py long|short out.mp4 · render.py pv long|short [번호...]"""
import functools, json, os, re, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
J = os.path.dirname(os.path.abspath(__file__)); RT = J + "/../.."; C = "/mnt/user-data/uploads/뉴스쇼츠/클립/"; IC = "/tmp/rt/ic/ri_"; OUT = "/tmp/mg2"; os.makedirs(OUT, exist_ok=True); MUS = RT + "/music/strength_of_the_titans.mp3"
SS = 2; BGC = (250, 251, 254); INK, SUB_, LINE, TRK = (22, 27, 46), (122, 131, 152), (222, 226, 236), (230, 233, 242); BLU, COR, GRN, PUR, ORG, YEL, SKY = (61, 99, 255), (255, 92, 92), (18, 178, 128), (128, 94, 250), (255, 145, 64), (245, 184, 40), (56, 170, 245)
ICN = dict(ab="spell_arcane_blast", fb="spell_fire_fireball", pyro="spell_fire_fireball02", wrath="ability_mage_netherwindpresence", am="spell_nature_starfall", jow="spell_holy_righteousnessaura", ruby="inv_misc_gem_ruby_01", blink="spell_arcane_blink", cc="spell_shadow_manaburn", evo="spell_nature_purge", manap="inv_potion_76")
NM = dict(ab="비전 작렬", fb="화염 작렬", pyro="불덩이 작렬", wrath="비전 격노", am="신비한 화살", blink="점멸", ruby="마나 루비", manap="마나 물약")
H1, H2, MG = "O5vzOHxUlOQ_00751_01828.mp4", "O5vzOHxUlOQ_00210_00755.mp4", "23DdPYi_Ydk.mp4"
SEC = [(0, "비전 법사", H1, 26), (3, "마나 계산", H2, 138), (9, "비전 작렬", H1, 48), (13, "비전 작렬", H1, 571), (15, "누르는 순서", H1, 324), (18, "딜 차이", H2, 180), (20, "딜 차이", H2, 233), (23, "움직임", H1, 240), (27, "핵심", MG, 0)]; SECS = [(0, "비전 법사", H2, 138)]
SUBS = [("일 분 동안", "1분 동안"), ("서른여섯 명", "36명"), ("구천이백", "9,200"), ("삼천칠백", "3,700"), ("이천육백", "2,600"), ("천이백", "1,200"), ("오천백", "5,100"), ("이천칠백", "2,700"), ("천오백", "1,500"), ("사천백", "4,100"), ("일 분마다", "1분마다"), ("일 분에", "1분에"), ("일 분으로", "1분으로"), ("마나통은 팔천", "마나통은 8,000"), ("이 분을 못", "2분을 못"), ("이 분 삼십칠 초", "2분 37초"), ("약 사 퍼센트", "약 4%"), ("십팔 초", "18초"), ("구백십이와 구백십구", "912와 919"), ("딱 칠 차이", "딱 7 차이"), ("구백칠십", "970"), ("약 천을", "약 1,000을"), ("사백오십", "450"), ("삼중첩", "3중첩"), ("구백오십팔 대 칠백팔십", "958 대 780"), ("열한 번과 열 번", "11번과 10번"), ("사십육 퍼센트", "46%"), ("십삼 퍼센트", "13%"), ("이십일 퍼센트", "21%"), ("팔 퍼센트", "8%"), ("이 퍼센트", "2%"), ("영점 육 초", "0.6초"), ("일점 일 초", "1.1초"), ("영점 오 초", "0.5초"), ("여섯 번쯤", "6번쯤")]
LN = json.load(open(J + "/voice.json"))["lines"]
@functools.lru_cache(None)
def F(w, s): return ImageFont.truetype(f"{RT}/assets/fonts/Pretendard-{w}.otf", int(s * SS))
@functools.lru_cache(None)
def IM(k, s, g=False):
    n = int(s * SS); i = Image.open(IC + ICN[k] + ".jpg").convert("RGB"); w = i.width; i = i.crop((3, 3, w - 3, w - 3)).resize((n, n), Image.LANCZOS)
    if g: i = Image.blend(i.convert("L").convert("RGB"), Image.new("RGB", i.size, BGC), .62)
    m = Image.new("L", (n * 2, n * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, n * 2 - 1, n * 2 - 1), int(n * .44), fill=255); i.putalpha(m.resize((n, n), Image.LANCZOS)); return i
ez = lambda t: 0. if t <= 0 else 1. if t >= 1 else 1 - (1 - t) ** 4
def mix(c, f, b=BGC): return tuple(int(b[i] + (c[i] - b[i]) * f) for i in range(3))
class P:   # 오른쪽(아래) 그림판. 좌표는 실제 픽셀, 안에서는 두 배로 그려 매끈하게 줄인다
    def __init__(s, W, H): s.W, s.H = W, H; s.im = Image.new("RGB", (W * SS, H * SS), BGC); s.d = ImageDraw.Draw(s.im)
    def t(s, x, y, q, z, c=INK, a="lm", w="Bold", f=1., mw=None, b=BGC):
        if f <= 0: return
        while mw and s.d.textlength(q, font=F(w, z)) > mw * SS and z > 18: z -= 1
        s.d.text((x * SS, (y + 14 * (1 - f)) * SS), q, font=F(w, z), fill=mix(c, f, b), anchor=a)
    def tw(s, q, z, w="Bold"): return s.d.textlength(q, font=F(w, z)) / SS
    def r(s, x0, y0, x1, y1, k, c): 
        if x1 - x0 > 1: s.d.rounded_rectangle((x0 * SS, y0 * SS, x1 * SS, y1 * SS), min(k, (x1 - x0) / 2) * SS, fill=c)
    def bar(s, x, y, w, h, f, c, bg=TRK): s.r(x, y, x + w, y + h, h / 2, bg); f > .004 and s.r(x, y, x + max(h, w * f), y + h, h / 2, c)
    def ic(s, k, x, y, z, f=1., g=False):
        if f <= 0: return
        i = IM(k, z, g)
        if f < 1: i = i.copy(); i.putalpha(i.getchannel("A").point(lambda v: int(v * f)))
        s.im.paste(i, (int((x - z / 2) * SS), int((y - z / 2 + 14 * (1 - f)) * SS)), i)
    def ring(s, x, y, r, f, c, w=14): b = ((x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS); s.d.ellipse(b, outline=TRK, width=w * SS); f > 0 and s.d.arc(b, -90, -90 + 360 * min(1, f), fill=c, width=w * SS)
    def ln(s, y, x0=0, x1=None): s.d.line((x0 * SS, y * SS, (x1 or s.W) * SS, y * SS), fill=LINE, width=2 * SS)
class S:
    def __init__(s, n, le, vd, v): s.t = LN[n]; s.le, s.vd, s.v = le, vd, v; s.W, s.H = (860, 545) if v else (800, 620)
    def at(s, w):
        i = s.t.index(w); f = lambda q: sum(3 if c in ".?" else 2 if c == "," else 0 if c == " " else 1 for c in q); return s.le + s.vd * f(s.t[:i]) / f(s.t)
    def p(s): return P(s.W, s.H)
nf = lambda v: f"{int(round(v)):,}"
ms = lambda t: f"{int(t + .5) // 60}분 {int(t + .5) % 60:02d}초"
def head(p, q, f=1., sub=None): p.t(0, 26, q, 46, INK, f=f, mw=p.W); sub and p.t(0, 80, sub, 29, SUB_, w="Medium", f=f, mw=p.W)
# ---------- 롱폼 ----------
def s1(s, u):
    p = s.p(); head(p, "딜사이클대로 치면", ez(u / .4)); f = max(.03, 1 - max(0, u - .4) / (s.vd * .85)); p.t(0, 260, "마나", 30, SUB_); p.t(p.W, 250, f"{round(f * 100)}%", 84, INK if f > .2 else COR, "rm", "ExtraBold"); p.bar(0, 320, p.W, 34, f, BLU if f > .2 else COR)
    for i, q in enumerate(("ab", "fb", "ab", "pyro", "ab", "am", "ab")): p.ic(q, 40 + i * 120, 470, 80, 1, u < .5 + i * .38)
    return p
def s2(s, u): p = s.p(); m = p.H * .5; head(p, "마나로 버틸 수 있는 시간", ez(u / .4)); p.ring(110, m + 20, 88, (u * .3) % 1, BLU, 18); p.t(250, m + 20, "?분 ??초", 118, w="ExtraBold", f=ez((u - .2) / .5)); return p
def s3(s, u):
    p = s.p(); a, b = s.at("상위와"), s.at("전혀 다른"); f = ez((u - a) / .5); p.t(0, 60, "계산하다 보니", 40, SUB_, w="SemiBold", f=ez(u / .4)); x = 0; [(p.t(x, 230, q, z, k, w="ExtraBold", f=f), x := x + p.tw(q, z, "ExtraBold") + g) for q, z, k, g in (("상위", 92, BLU, 4), ("와", 60, SUB_, 24), ("하위", 92, COR, 4), ("를 가르는 건", 60, SUB_, 0))]; p.t(0, 390, "전혀 다른 곳", 124, w="ExtraBold", f=ez((u - b) / .5)); return p
def s4(s, u):
    p = s.p(); b = s.at("구천이백"); head(p, "1분 동안 쓰는 마나", ez(u / .4), "상위 법사 36명 평균 · 보스 하나"); f = ez((u - b + .4) / 1.2); p.t(0, 330, nf(9200 * f), 230, COR if f > 0 else TRK, w="ExtraBold"); return p
SPD = [("ab", 3700, "삼천칠백", PUR), ("fb", 2600, "이천육백", ORG), ("wrath", 1200, "천이백씩", BLU), ("pyro", 1200, "천이백씩", COR), ("blink", 500, "나머지는", SKY)]
def rows(s, u, D, ttl, mx, hc, nm=None):
    p = s.p(); run = 0; n = len(D); g = (p.H - 130) / n
    for i, (k, v, wd, c) in enumerate(D):
        f = ez((u - s.at(wd) + .15 - (.3 if k == "pyro" else 0)) / .7); y = 130 + g * i + g * .42; run += v * f; x = 84 if k in ICN else 0; k in ICN and p.ic(k, 32, y + 8, 64, 1, f <= 0); p.t(x, y - 14, (nm or {}).get(k) or NM.get(k, k), 32, INK if f > 0 else SUB_, w="SemiBold"); f > 0 and p.t(p.W, y - 16, nf(v * f), 42, INK, "rm", "ExtraBold"); p.bar(x, y + 20, p.W - x, 16, v / mx * f, c)
    p.t(0, 40, ttl, 38, INK); p.t(p.W, 38, nf(run), 74, hc, "rm", "ExtraBold"); return p
def s5(s, u): return rows(s, u, SPD, "1분에 쓰는 마나", 3700, COR, {"blink": "점멸 등"})
def s6(s, u):
    p = s.p(); b = s.at("오천백"); a = s.at("일 분마다"); head(p, "마나는 돌아오기도 한다", ez(u / .4)); p.t(0, 190, "쓰는 마나", 32, SUB_, w="SemiBold"); p.t(p.W, 186, "9,200", 64, COR, "rm", "ExtraBold"); p.bar(0, 230, p.W, 34, 1, COR); f = ez((u - b + .3) / .9); g = ez((u - a) / .4); p.t(0, 390, "돌아오는 마나", 32, SUB_, w="SemiBold", f=g); f > 0 and p.t(p.W, 386, nf(5100 * f), 64, GRN, "rm", "ExtraBold"); g > 0 and p.bar(0, 430, p.W, 34, 5100 / 9200 * f, GRN); return p
def s7(s, u): return rows(s, u, [("자연 회복", 2700, "가만히", SKY), ("jow", 1500, "성기사가", YEL), ("축복 · 토템 등", 900, "나머지는", GRN)], "1분에 돌아오는 마나", 2700, GRN, {"jow": "지혜의 심판"})
def s8(s, u):
    p = s.p(); a, b, c, e = s.at("구천이백"), s.at("오천백"), s.at("일 분에"), s.at("마나통"); head(p, "1분마다 줄어드는 마나", ez(u / .4))
    for x, q, z, k, tt, an in ((0, "9,200", 72, COR, a, "lm"), (240, "−", 56, SUB_, b, "mm"), (276, "5,100", 72, GRN, b, "lm"), (506, "=", 56, SUB_, c, "mm"), (p.W, "4,100", 84, INK, c, "rm")): p.t(x, 160, q, z, k, an, "ExtraBold", ez((u - tt) / .4))
    if u > e:
        g = ez((u - e) / .4); f = max(0, 1 - max(0, u - e - .5) / 1.6); p.ln(260); p.t(0, 330, "마나", 30, SUB_, f=g); p.t(p.W, 330, nf(8000 * f), 52, INK, "rm", "ExtraBold", g); p.bar(0, 370, p.W, 30, f, BLU); p.t(0, 520, ms(117 * (1 - f)), 120, COR if f <= 0 else INK, w="ExtraBold", f=g)
    return p
def s9(s, u):
    p = s.p(); a, b, c = s.at("루비와"), s.at("마나 물약"), s.at("이 분 삼십칠"); t = 117 + 16 * ez((u - a - .2) / .6) + 24 * ez((u - b - .2) / .8); head(p, "비전 법사의 한계 시간", ez(u / .4))
    for i, (k, tt, q) in enumerate((("ruby", a, "+16초"), ("manap", b, "+24초"))): x = 44 + i * 410; f = ez((u - tt) / .4); p.ic(k, x, 190, 88, f); p.t(x + 66, 170, NM[k], 32, w="SemiBold", f=f); p.t(x + 66, 214, q, 34, GRN, w="ExtraBold", f=f)
    p.t(0, 420, ms(t), 160, COR if u > c else INK, w="ExtraBold", mw=p.W); return p
def s10(s, u): p = s.p(); p.ic("ab", 90, 180, 180, ez(u / .4)); p.t(220, 180, "비전 작렬", 72, w="ExtraBold", f=ez((u - .15) / .4)); p.t(0, 420, "몇 번 쏴야 할까?", 108, BLU, w="ExtraBold", f=ez((u - s.at("몇 번")) / .5), mw=p.W); return p
def s11(s, u):
    p = s.p(); b = s.at("비용은"); tt = [s.at("한 번 쏠"), b + .5, b + 1.1, b + 1.7]; f = ez((u - s.at("약 사")) / .4); head(p, "비전 작렬 한 발의 마나", ez(u / .4)); p.t(0, 86, "대신 다른 주문이 4%씩 세진다", 28, GRN, w="SemiBold", f=f); g = p.W / 4
    for i, v in enumerate((182, 364, 546, 728)):
        f = ez((u - tt[i]) / .55); x = g * i; h = 340 * v / 728 * f; p.t(x + g / 2 - 8, 595, f"{i + 1}번째", 28, SUB_, "mm", "SemiBold")
        if f > 0: p.r(x, 560 - h, x + g - 16, 560, 16, mix(COR, .35 + .65 * i / 3) if i else mix(COR, .35)); p.t(x + g / 2 - 8, 560 - h - 34, str(v), 46, INK, "mm", "ExtraBold")
    return p
def vs(s, u, ttl, A, B, ta, tb, mx, un="", note=None, sub=None):
    p = s.p(); head(p, ttl, ez(u / .4), sub); y0 = 150 if not s.v else 130; g = 170 if not s.v else 130
    for i, ((n, v, c), tt) in enumerate(((A, ta), (B, tb))): f = ez((u - tt) / .9); y = y0 + i * g; p.t(0, y + 24, n, 36, c, w="Bold"); f > 0 and p.t(p.W, y + 20, nf(v * f) + un, 80 if not s.v else 72, INK, "rm", "ExtraBold"); p.bar(0, y + 70, p.W, 28, v / mx * f, c)
    if note: p.t(0, p.H - 60, note[0], 60 if not s.v else 54, INK, w="ExtraBold", f=ez((u - note[1]) / .4), mw=p.W)
    return p
def s12(s, u): return vs(s, u, "18초 동안의 디피에스", ("세 번 쏠 때", 912, SKY), ("네 번 쏠 때", 919, PUR), s.at("구백십이") - .3, s.at("구백십구") - .3, 1000, note=("차이는 단 7", s.at("딱 칠")))
def bal(s, u, l, r, m=0):
    p = s.p(); head(p, "네 번째 비전 작렬의 손익", 1); x = p.W * .5; p.d.line((x * SS, 130 * SS, x * SS, 470 * SS), fill=LINE, width=2 * SS); p.t(0, 150, "번 딜", 32, SUB_, w="SemiBold"); p.t(x + 40, 150, "잃은 딜", 32, SUB_, w="SemiBold"); p.ic("ab", 44, 240, 84, l); p.ic("wrath", x + 84, 240, 84, r); p.ic("pyro", x + 184, 240, 84, r); l > 0 and p.t(0, 370, "+" + nf(970 * l), 100, GRN, w="ExtraBold"); r > 0 and p.t(x + 40, 370, "−" + nf(1000 * r), 100, COR, w="ExtraBold"); m > 0 and (p.ln(480), p.t(0, 550, "마나는 450 더 썼다", 46, BLU, w="ExtraBold", f=m)); return p
def s13(s, u): return bal(s, u, ez((u - s.at("네 번째")) / 1.), 0)
def s14(s, u): return bal(s, u, 1, ez((u - s.at("비전 격노와")) / 1.), ez((u - s.at("마나는")) / .4))
def s15(s, u):
    p = s.p(); a, b, c = s.at("세 번까지"), s.at("금방"), s.at("정신 집중"); q, tt = ("마나가 빠듯한 긴 전투", 0) if u < b else ("금방 잡을 보스", b) if u < c else ("정신 집중이 떴을 때", c); head(p, q, ez((u - tt) / .4)); g = p.W / 4
    for i in range(4): on = i < 3 or u > b; p.ic("ab", g * i + 76, 230, 152, ez((u - .15 - i * .12) / .4), not on); p.t(g * i + 76, 345, str(i + 1), 40, INK if on else SUB_, "mm", "Bold")
    if u > a and u < b: p.t(0, 500, "세 번까지", 108, BLU, w="ExtraBold", f=ez((u - a) / .4))
    elif u > b: p.t(0, 500, "네 번째도 쏜다", 108, GRN, w="ExtraBold", f=ez((u - b) / .4) if u < c else 1)
    return p
PRI = [("pyro", "열기 3중첩일 때"), ("fb", "쿨마다"), ("am", "화살 탄막이 떴을 때"), ("ab", "셋 다 없으면 중첩 쌓기"), ("wrath", "되도록 3중첩 뒤에")]
def prio(s, u, tm):
    p = s.p(); head(p, "먼저 누를 순서", ez(u / .4)); g = 106; cur = max([i for i, t in enumerate(tm) if u > t] or [-1])
    for i, (k, q) in enumerate(PRI):
        f = ez((u - tm[i]) / .4); y = 140 + g * i; cc = (226, 233, 255)
        if i == cur and f > 0: p.r(0, y - 47, p.W, y + 47, 24, mix((226, 233, 255), f))
        p.t(24, y, str(i + 1), 36, BLU if f > 0 else (196, 202, 216), w="ExtraBold"); p.ic(k, 104, y, 68, 1, f <= 0); b = cc if i == cur else BGC; f > 0 and (p.t(158, y, NM[k], 40, INK, f=1, b=b), p.t(p.W - 24, y, q, 32, BLU if i == cur else SUB_, "rm", "SemiBold", b=b))
    return p
def s16(s, u): return prio(s, u, [s.at("열기가"), s.at("화염 작렬"), 99, 99, 99])
def s17(s, u): return prio(s, u, [-9, -9, s.at("화살 탄막"), s.at("셋 다"), s.at("비전 격노")])
def s18(s, u):
    p = s.p(); b, c, e = s.at("다 퍼붓고"), s.at("바닥났을"), s.at("보스가"); q = u > c + .6; f = .42 if u < b else max(.03, .42 - .4 * (u - b) / max(.3, c - b + .2)) if not q else .03 + .75 * ez((u - c - .6) / 1.3)
    if u < e: p.ic("evo", 60, 70, 120, 1, not q); t, tt, k = ("미리 쓰지 않는다", 0, COR) if u < b else ("다 퍼붓고", b, INK) if not q else ("바닥났을 때 환기", c + .6, GRN); p.t(150, 70, t, 60, k, w="ExtraBold", f=ez((u - tt) / .35), mw=p.W - 150); p.t(0, 290, "마나", 30, SUB_); p.t(p.W, 280, f"{round(f * 100)}%", 84, INK if f > .2 else COR, "rm", "ExtraBold"); p.bar(0, 350, p.W, 34, f, BLU if f > .2 else COR)
    else: g = max(.01, .08 * (1 - (u - e) / 3.4)); h = ez((u - e) / .4); p.t(0, 60, "보스가 곧 죽는다면", 48, INK, f=h); p.t(0, 210, "보스 체력", 30, SUB_, f=h); p.t(p.W, 200, f"{round(g * 100)}%", 84, COR, "rm", "ExtraBold", h); p.bar(0, 270, p.W, 34, g, COR); p.t(0, 470, "끝까지 딜", 124, w="ExtraBold", f=ez((u - s.at("그냥")) / .4))
    return p
def s19(s, u):
    b = s.at("쉬지")
    if u < b:
        p = s.p(); p.t(0, 60, "여기까지는", 40, SUB_, w="SemiBold", f=ez(u / .4)); [p.ic(k, 58 + i * 145, 220, 116, ez((u - .2 - i * .12) / .4)) for i, k in enumerate(("pyro", "fb", "am", "ab", "wrath"))]; p.t(0, 420, "하위 법사도 비슷하다", 104, w="ExtraBold", f=ez((u - s.at("하위")) / .4), mw=p.W); return p
    return vs(s, u, "비전 작렬 횟수", ("상위", 11, BLU), ("하위", 10, COR), s.at("열한") - .4, s.at("열한") + .1, 13, "번", ("거의 같다", s.at("열 번") + .4), "쉬지 않고 친 1분 기준")
def s20(s, u): return vs(s, u, "디피에스", ("상위", 958, BLU), ("하위", 780, COR), s.at("구백오십팔") - .2, s.at("칠백팔십") - .2, 1000)
PC = [("시전을 멈춘 시간", 46, COR), ("장비 주문력", 21, ORG), ("치명타", 13, YEL), ("스킬 횟수", 8, SKY), ("중첩 활용", 8, PUR), ("도핑 물약", 2, GRN)]
def split(s, u, tm):
    p = s.p(); head(p, "디피에스 178 차이의 원인", 1); y0 = 115 if not s.v else 92; g = (p.H - y0) / 6
    for i, (n, v, c) in enumerate(PC):
        f = ez((u - tm[i]) / .6); y = y0 + g * i + g * .4; big = i == 0 and f > 0
        p.t(0, y - 8, n if f > 0 else "?", 38 if big else 32, (COR if big else INK) if f > 0 else (190, 196, 212), w="ExtraBold" if big else "SemiBold"); f > 0 and p.t(p.W, y - 9, f"{round(v * f)}%", 60 if big else 40, COR if big else INK, "rm", "ExtraBold"); p.bar(0, y + 22, p.W, 14, v / 46 * f, c)
    return p
def s21(s, u): return split(s, u, [99, 99, 99, s.at("스킬 횟수"), s.at("중첩 활용"), s.at("도핑")])
def s22(s, u): return split(s, u, [99, s.at("장비에서"), s.at("치명타"), -9, -9, -9])
def s23(s, u): return split(s, u, [s.at("사십육") - .3, -9, -9, -9, -9, -9])
def steps(s, u):
    p = s.p(); a, b, c = s.at("움직인"), s.at("상위는"), s.at("하위는"); t2 = u > b - .7; head(p, "한 번 움직일 때 놓친 시간" if t2 else "움직인 횟수와 거리", ez((u - (b - .7 if t2 else 0)) / .4)); y0 = 150 if not s.v else 130; g = 230 if not s.v else 190
    for i, (n, k, v, tt) in enumerate((("상위", BLU, .6, b), ("하위", COR, 1.1, c))):
        y = y0 + g * i; p.t(0, y + 20, n, 38, k)
        if not t2:
            m = 12; f = min(m, max(0, (u - a) * 8)); [p.r(q * p.W / m + 6, y + 74 - (8 if q % 2 else -8), q * p.W / m + 40, y + 92 - (8 if q % 2 else -8), 9, k if q < f else TRK) for q in range(m)]; u > a + 1.2 and p.t(p.W, y + 20, "똑같다", 38, SUB_, "rm")
        else: w = min(v, max(0, u - tt) * 1.3); p.t(p.W, y + 14, f"{w:.1f}초", 92, INK if w > 0 else (200, 205, 218), "rm", "ExtraBold"); p.bar(0, y + 76, p.W, 28, w / 1.3, k)
    return p
def s25(s, u):
    p = s.p(); b = s.at("딜 차이"); a = .3 if not s.v else .2; n = 6; st = (b - a) / n; head(p, "움직일 때마다 0.5초씩", ez(u / .4)); g = p.W / n; k = sum(ez((u - a - i * st) / .4) for i in range(n)) / n; y = 140 if not s.v else 118
    for i in range(n): f = ez((u - a - i * st) / .35); p.r(g * i, y - 34, g * i + g - 10, y + 34, 16, mix(COR, f, TRK)); p.t(g * i + g / 2 - 5, y, "0.5초", 30, (255, 255, 255) if f > .4 else (190, 196, 212), "mm", "Bold")
    y0 = 260 if not s.v else 210; h = 170 if not s.v else 140
    for i, (q, v, c) in enumerate((("상위", 958, BLU), ("하위", 958 - 178 * k, COR))): y = y0 + h * i; p.t(0, y + 24, q, 36, c); p.t(p.W, y + 20, nf(v), 76, INK, "rm", "ExtraBold"); p.bar(0, y + 68, p.W, 28, v / 1000, c)
    return p
def run(s, u, a, b, two=True):
    p = s.p(); mv = u < b; head(p, "움직이는 동안" if mv else "발이 멈추면 곧바로", ez((u - (0 if mv else b)) / .35)); q = min(1, max(0, (u - .1) / max(.5, b - .1))); y = 210 if not s.v else 180; x = 40 + (p.W * .62) * q; p.d.line((0, (y + 70) * SS, p.W * SS, (y + 70) * SS), fill=LINE, width=4 * SS); p.d.line((0, (y + 70) * SS, x * SS, (y + 70) * SS), fill=BLU, width=6 * SS); R_ = 16; p.d.ellipse(((x - R_) * SS, (y + 70 - R_) * SS, (x + R_) * SS, (y + 70 + R_) * SS), fill=BLU); p.t(x, y + 116, "나", 28, BLU, "mm"); p.t(p.W, y + 116, "보스", 28, SUB_, "rm", "SemiBold")
    if mv and u > a: g = min(1, ((u - a) % 1.) / .6); p.ic("fb", x + (p.W - 30 - x) * g, y + 20, 64)
    y2 = 430 if not s.v else 390
    if mv: f = ez((u - a) / .4); p.ic("fb", 46, y2 + 40, 92, f); p.t(116, y2 + 22, "화염 작렬", 46, w="ExtraBold", f=f); p.t(116, y2 + 68, "움직이면서 즉시 시전", 28, SUB_, w="SemiBold", f=f)
    else: g = min(1, (u - b) / 1.5); p.ic("ab", 46, y2 + 40, 92, ez((u - b) / .3)); two and p.ic("pyro", 150, y2 + 40, 92, ez((u - s.at("불덩이")) / .3)); x0 = 222 if two else 116; p.t(x0, y2 + 18, "1.5초 시전", 40, w="ExtraBold"); p.bar(x0, y2 + 54, p.W - x0, 24, g, PUR)
    return p
def s26(s, u): return run(s, u, s.at("화염 작렬"), s.at("발이 멈추면"))
def s27(s, u):
    p = s.p(); a, b, c = s.at("시전이 긴"), s.at("줄이고"), s.at("점멸은"); head(p, "움직임이 많을 때", ez(u / .4)); f = ez((u - a) / .4); p.ic("wrath", 60, 220, 120, f, u > b); p.t(150, 190, "비전 격노", 46, INK if u < b else SUB_, w="ExtraBold", f=f); p.t(p.W, 190, "줄이기", 40, COR, "rm", "ExtraBold", ez((u - b) / .3)); f > 0 and p.bar(150, 236, p.W - 150, 24, min(1, (u - a) / 3.5), (170, 178, 198) if u > b else BLU); p.t(150, 290, "3.5초 시전", 28, SUB_, w="SemiBold", f=f); f = ez((u - c) / .4); p.ic("blink", 60, 470, 120, f); p.t(150, 440, "점멸", 46, w="ExtraBold", f=f); p.t(p.W, 440, "아껴 두기", 40, GRN, "rm", "ExtraBold", f); p.t(150, 495, "움직여야 하는 순간에 쓴다", 28, SUB_, w="SemiBold", f=f); return p
def s28(s, u): p = s.p(); m = p.H / 2; b = s.at("얼마나"); f = ez((u - b) / .5); p.t(0, m - 160, "딜사이클보다 중요한 건", 46, SUB_, w="SemiBold", f=ez(u / .4)); p.t(0, m - 20, "움직이면서", 128, BLU, w="ExtraBold", f=f); p.t(0, m + 130, "넣는 딜", 128, BLU, w="ExtraBold", f=ez((u - b - .15) / .5)); return p
def s29(s, u): p = s.p(); m = p.H / 2; b = s.at("이동하면서도" if "이동하면서도" in s.t else "손을"); p.t(0, m - 130, "손을", 128, w="ExtraBold", f=ez((u - .1) / .4)); p.t(0, m + 20, "멈추지 마세요", 128, w="ExtraBold", f=ez((u - .2) / .4), mw=p.W); p.t(0, m + 160, "이동하면서도 사이클 안에 딜을", 42, BLU, f=ez((u - b) / .4), mw=p.W); return p
def s30(s, u): p = s.p(); [p.ic(k, 62 + i * 170, 130, 124, ez((u - .1 - i * .12) / .4)) for i, k in enumerate(("fb", "blink", "am", "ab"))]; p.t(0, 300, "피할 때", 92, w="ExtraBold", f=ez(u / .4)); p.t(0, 410, "무엇을 누르시나요?", 92, w="ExtraBold", f=ez((u - .1) / .4), mw=p.W); p.t(0, 530, "댓글로 알려 주세요", 42, BLU, f=ez((u - s.at("댓글로")) / .4)); return p
# ---------- 쇼츠 ----------
def q1(s, u): p = s.p(); p.t(0, 90, "비전 작렬 횟수는 비슷한데", 62, INK, w="ExtraBold", mw=p.W); p.t(0, 220, "왜 딜이 낮을까?", 118, BLU, w="ExtraBold", mw=p.W); p.t(0, 370, "차이는 딱 한 가지", 46, SUB_, w="SemiBold"); return p
def q2(s, u): return vs(s, u, "비전 작렬 횟수", ("상위", 11, BLU), ("하위", 10, COR), .2, s.at("하위 법사"), 13, "번", ("거의 같다", s.at("거의")))
def q4(s, u): b = s.at("가장 큰"); return split(s, u, [s.at("사십육") - .3, s.at("장비"), b - .6, b - .4, b - .2, s.at("도핑")])
def q7(s, u):
    c = s.at("점멸은")
    if u < c: return run(s, u, s.at("화염 작렬"), s.at("발이 멈추면"), False)
    p = s.p(); p.ic("blink", 100, 200, 200, ez((u - c) / .3)); p.t(240, 165, "점멸", 84, w="ExtraBold", f=ez((u - c) / .4)); p.t(240, 250, "이럴 때 쓴다", 50, BLU, f=ez((u - c - .1) / .4)); return p
def q8(s, u): b = s.at("움직이면서도"); return s29(s, u) if u > b else s28b(s, u)
def s28b(s, u): p = s.p(); p.t(0, p.H / 2 - 80, "딜사이클보다", 110, w="ExtraBold", f=ez(u / .4)); p.t(0, p.H / 2 + 60, "중요한 건", 110, w="ExtraBold", f=ez((u - .15) / .4)); return p
LONG = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19, s20, s21, s22, s23, steps, s25, s26, s27, s28, s29, s30]; SHORT = [q1, q2, s20, q4, steps, s25, q7, q8, s2]
# ---------- 배치 ----------
WH = lambda v: (1080, 1920) if v else (1920, 1080)
CS = lambda v: .9 if v else .84   # 카드 안 그림 배율
PAD = 40
def capt(q):
    for a, b in SUBS: q = q.replace(a, b)
    return q
def caps(text, vd, le, mw, z):   # 자막: 한 번에 최대 두 줄
    f = F("SemiBold", z); d = ImageDraw.Draw(Image.new("L", (4, 4))); W = lambda q: d.textlength(q, font=f) / SS; out = []
    for ph in re.split(r"(?<=[.,?])\s+", capt(text)):
        ls = [""]
        for w in ph.split():
            if W(ls[-1] + " " + w) > mw and ls[-1]: ls.append("")
            ls[-1] = (ls[-1] + " " + w).strip()
        if len(ls) == 2 and len(ls[1]) < len(ls[0]) * .45:   # 외톨이 줄 고르게
            w = ph.split(); k = min(range(1, len(w)), key=lambda i: abs(len(" ".join(w[:i])) - len(" ".join(w[i:])))); ls = [" ".join(w[:k]), " ".join(w[k:])]
        out += [ls[i:i + 2] for i in range(0, len(ls), 2)]
    m = []
    for c in out:
        if m and len(m[-1]) == 1 and len(c) == 1 and W(m[-1][0] + " " + c[0]) < mw: m[-1] = [m[-1][0] + " " + c[0]]
        else: m.append(c)
    k = [len("".join(c).replace(" ", "")) + 3 for c in m]; t = le; o = []
    for c, q in zip(m, k): e = t + (vd + .12) * q / sum(k); o.append((t, e, c)); t = e
    return o
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
def voice(n):
    q = f"{OUT}/v{n:02d}.wav"; src = f"{J}/voice/voice_{n + 1:02d}.wav"
    if not os.path.exists(q): subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", src, "-af", "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse", "-ar", "48000", "-ac", "1", q], check=True)
    return q, dur(q)
def plan(v):
    t = 0; o = []
    for i, n in enumerate(range(30, 39) if v else range(30)):
        q, vd = voice(n); le = .1 if v or i == 0 else .4 if i in (3, 9, 15, 18, 23, 27) else .14; pad = (1. if v else 2.4) if n in (29, 38) else .18 if v else .3; k = round((le + vd + pad) * 30); o.append(dict(i=i, n=n, vf=q, vd=vd, le=le, k=k, t=t)); t += k / 30
    return o, t
def bgcmd(v, f, ss, n):   # 전체 화면. 방송인 얼굴(오른쪽 아래)과 채팅창(왼쪽 아래)만 벗어나는 최소한의 자르기
    c = "404:718:%d:0" % (440 if f == MG else 400) if v else "954:536:%d:0" % (200 if f == MG else 0); W, H = WH(v)
    return ["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{ss:.2f}", "-t", f"{n / 30 + 1:.3f}", "-i", C + f, "-vf", f"crop={c},fps=30,tpad=stop_mode=clone:stop_duration=30,scale={W}:{H}:flags=lanczos,unsharp=5:5:0.8:3:3:0.0,eq=gamma=1.25:contrast=1.06:saturation=1.1", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
def rrect(w, h, r, a): m = Image.new("L", (w * 2, h * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), r * 2, fill=a); return m.resize((w, h), Image.LANCZOS)
def cardh(fn, s):   # 내용이 끝나는 곳까지만 카드를 만든다
    b = 0
    for k in (.35, .55, .75, .9, 1.):
        a = np.asarray(fn(s, s.le + s.vd * k).im.convert("RGB")).astype(int); y = np.where(np.abs(a - np.array(BGC)).sum(2).max(1) > 12)[0]; b = max(b, y.max() if len(y) else 0)
    return int(b / SS) + 6
@functools.lru_cache(8)
def plate(w, h):
    g = 60; q = Image.new("RGBA", (w + g * 2, h + g * 2), (14, 18, 40, 0)); sh = Image.new("L", q.size, 0); sh.paste(rrect(w, h, 32, 95), (g, g + 10)); q.putalpha(sh.filter(ImageFilter.GaussianBlur(22))); c = Image.new("RGBA", (w, h), BGC + (0,)); c.putalpha(rrect(w, h, 32, 255)); q.alpha_composite(c, (g, g)); return q
@functools.lru_cache(4)
def capim(ls, z):
    f = F("Bold", z); d = ImageDraw.Draw(Image.new("L", (4, 4))); w = int(max(d.textlength(l, font=f) for l in ls) / SS) + 60; lh = int(z * 1.36); h = lh * len(ls) + 26; q = Image.new("RGBA", (w * SS, h * SS), (18, 22, 38, 0)); d = ImageDraw.Draw(q); d.rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), 22 * SS, fill=(18, 22, 38, 178)); [d.text((w * SS / 2, (13 + lh * (i + .5)) * SS), l, font=f, fill=(255, 255, 255, 255), anchor="mm") for i, l in enumerate(ls)]; return q.resize((w, h), Image.LANCZOS)
def paint(v, p, cs, ch, u, fr):
    s = S(p["n"], p["le"], p["vd"], v); q = (SHORT if v else LONG)[p["i"]](s, u); k = CS(v); W, H = WH(v); w, h = int(q.W * k), int(ch * k); im = q.im.crop((0, 0, q.W * SS, ch * SS)).resize((w, h), Image.LANCZOS); o = Image.fromarray(fr).convert("RGBA"); cw, hh = w + PAD * 2, h + PAD * 2; x = 44 if v else 70; y = 1385 - hh if v else (900 - hh) // 2 + 20; pl = plate(cw, hh); f = ez((u + .02) / .3) if p["i"] else 1.
    o.alpha_composite(pl, (x - 60 if x >= 60 else 0, y - 60), (0 if x >= 60 else 60 - x, 0)); m = Image.new("L", (w, h), int(255 * f)); o.paste(im, (x + PAD, y + PAD), m)
    for a, e, ls in cs:
        if a <= u < e or (u < cs[0][0] and a == cs[0][0]): c = capim(tuple(ls), 54 if v else 50); o.alpha_composite(c, ((934 if v else W) // 2 - c.width // 2, 1412 if v else 1015 - c.height)); break
    return np.asarray(o.convert("RGB"))
MW = lambda v: 780 if v else 1300
def section(a):
    v, k, Ps, (_, name, f, ss), out = a; n = sum(p["k"] for p in Ps); W, H = WH(v); r = subprocess.Popen(bgcmd(v, f, ss, n), stdout=subprocess.PIPE, bufsize=1 << 24); e = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709", out], stdin=subprocess.PIPE); last = None
    for p in Ps:
        cs = caps(LN[p["n"]], p["vd"], p["le"], MW(v), 54 if v else 50); ch = cardh((SHORT if v else LONG)[p["i"]], S(p["n"], p["le"], p["vd"], v))
        for j in range(p["k"]):
            q = r.stdout.read(W * H * 3); last = q if len(q) == W * H * 3 else last; e.stdin.write(paint(v, p, cs, ch, j / 30, np.frombuffer(last, np.uint8).reshape(H, W, 3)).tobytes())
    e.stdin.close(); e.wait(); r.kill(); return out
def groups(v, Ps):
    sc = SECS if v else SEC; o = []
    for i, c in enumerate(sc): e = sc[i + 1][0] if i + 1 < len(sc) else 99; o.append((v, i, [p for p in Ps if c[0] <= p["i"] < e], c, f"{OUT}/{'S' if v else 'L'}{i}.mp4"))
    if v: Q = o[0][2]; h1 = sum(p["k"] for p in Q[:5]) / 30; o = [(v, 0, Q[:5], SECS[0], f"{OUT}/S0.mp4"), (v, 1, Q[5:], (5, "", H2, SECS[0][3] + h1), f"{OUT}/S1.mp4")]
    return o
def make(v, out):
    Ps, t = plan(v); G = groups(v, Ps); print("길이", round(t, 1), flush=True)
    with ProcessPoolExecutor(2) as ex: segs = list(ex.map(section, sorted(G, key=lambda g: -sum(p["k"] for p in g[2]))))
    q = out[:-4]; open(q + ".txt", "w").write("".join(f"file '{g[4]}'\n" for g in G)); m = np.zeros(int((t + .1) * 48000), np.float32)
    for p in Ps: a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p["vf"], "-f", "f32le", "-ac", "1", "-ar", "48000", "-"], capture_output=True).stdout, np.float32); i = int((p["t"] + p["le"]) * 48000); a = a[:len(m) - i]; m[i:i + len(a)] += a
    m.tofile(q + ".f32"); subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", q + ".txt", "-f", "f32le", "-ar", "48000", "-ac", "1", "-i", q + ".f32", "-ss", "12" if v else "0", "-i", MUS, "-filter_complex", f"[1:a]loudnorm=I=-15:TP=-1.5,aresample=48000[a];[2:a]loudnorm=I=-29:TP=-6,aresample=48000,afade=t=in:d=0.6,afade=t=out:st={t - 2:.2f}:d=2[m];[a][m]amix=inputs=2:duration=first:normalize=0[x]", "-map", "0:v", "-map", "[x]", "-t", f"{t:.3f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    os.remove(q + ".f32"); os.remove(q + ".txt")
def still(v, i, r):
    Ps, t = plan(v); p = Ps[i]; g = [g for g in groups(v, Ps) if p in g[2]][0]; u = (p["le"] + p["vd"]) * r; _, name, f, ss = g[3]; W, H = WH(v); raw = subprocess.run(bgcmd(v, f, ss + p["t"] - g[2][0]["t"] + u, 1), capture_output=True).stdout; return Image.fromarray(paint(v, p, caps(LN[p["n"]], p["vd"], p["le"], MW(v), 54 if v else 50), cardh((SHORT if v else LONG)[i], S(p["n"], p["le"], p["vd"], v)), u, np.frombuffer(raw, np.uint8).reshape(H, W, 3)))
def pv(v, sel):
    ims = [still(v, i, r).resize((270, 480) if v else (640, 360), Image.LANCZOS) for i in ([q - 1 for q in sel] or range(9 if v else 30)) for r in (.5, .98)]; c = 6 if v else 4; w, h = ims[0].size; o = Image.new("RGB", (w * c, h * -(-len(ims) // c)))
    for i, m in enumerate(ims): o.paste(m, (i % c * w, i // c * h))
    o.save(f"{OUT}/pv_{'s' if v else 'l'}.jpg", quality=90)
if __name__ == "__main__":
    if sys.argv[1] == "pv": pv(sys.argv[2] == "short", [int(q) for q in sys.argv[3:]])
    else: make(sys.argv[1] == "short", sys.argv[2])
