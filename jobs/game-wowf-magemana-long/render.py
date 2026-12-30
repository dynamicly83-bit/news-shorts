#!/usr/bin/env python3
"""비전 법사 마나·딜사이클·무빙 롱폼(30문장)과 쇼츠(9문장).
사용: render.py long out.mp4 | short out.mp4 | pv long|short (미리보기) | thumb
화면 = 게임 영상(배경) 위에 매 프레임 직접 그리는 움직이는 그림."""
import functools, importlib.util, json, os, re, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw
J = os.path.dirname(os.path.abspath(__file__)); sp = importlib.util.spec_from_file_location("rr", J + "/../game-wowf-rotation-long/render.py"); R = importlib.util.module_from_spec(sp); sys.modules["rr"] = R; sp.loader.exec_module(R)
from rr import GOLD, WHT, RED, GRN, BLU, Lay, cv, tx, panel, icon, K, C
_f, _s = R.font, R.serif; font = functools.lru_cache(None)(_f); serif = functools.lru_cache(None)(_s); R.font, R.serif = font, serif; R.r.font = font; R.r.serif = serif
K.update(blink=("점멸", "spell_arcane_blink"), cc=("정신 집중", "spell_shadow_manaburn"), evo=("환기", "spell_nature_purge")); K["manap"] = ("마나 물약", "inv_potion_76")
CY, MAN, PUR, GRY, ORG = (105, 204, 240), (60, 135, 255), (190, 120, 255), (150, 155, 170), (255, 160, 60); OUT = "/tmp/mg"; os.makedirs(OUT, exist_ok=True); R.r.MUS = J + "/../../music/strength_of_the_titans.mp3"
H1, H2, MG = ("O5vzOHxUlOQ_00751_01828.mp4", .26, .1, .47), ("O5vzOHxUlOQ_00210_00755.mp4", .26, .1, .47), ("23DdPYi_Ydk.mp4", .14, .04, .62)
BG = [(H1, 28), (H2, 138), (H1, 540), (H2, 147), (H2, 155), (H1, 328), (H1, 364), (H2, 164), (H1, 52), (MG, 13), (MG, 26), (H2, 174), (H2, 181), (H2, 186), (MG, 18), (H1, 374), (H1, 381), (H1, 240), (H2, 195), (H1, 556), (H2, 233), (H2, 240), (H2, 245), (H1, 505), (H1, 514), (H1, 560), (H1, 570), (H2, 252), (H2, 258), (MG, 22)]
BGS = [(H1, 556), (H2, 138), (H2, 148), (H2, 233), (H1, 362), (H2, 245), (H1, 570), (H2, 165), (H1, 374)]
SUB = [("일 분 동안", "1분 동안"), ("서른여섯 명", "36명"), ("구천이백", "9,200"), ("삼천칠백", "3,700"), ("이천육백", "2,600"), ("천이백", "1,200"), ("오천백", "5,100"), ("이천칠백", "2,700"), ("천오백", "1,500"), ("사천백", "4,100"), ("일 분마다", "1분마다"), ("일 분에", "1분에"), ("일 분으로", "1분으로"), ("마나통은 팔천", "마나통은 8,000"), ("이 분을 못", "2분을 못"), ("이 분 삼십칠 초", "2분 37초"), ("약 사 퍼센트", "약 4%"), ("십팔 초", "18초"), ("구백십이와 구백십구", "912와 919"), ("딱 칠 차이", "딱 7 차이"), ("구백칠십", "970"), ("약 천을", "약 1,000을"), ("사백오십", "450"), ("삼중첩", "3중첩"), ("구백오십팔 대 칠백팔십", "958 대 780"), ("열한 번과 열 번", "11번과 10번"), ("사십육 퍼센트", "46%"), ("십삼 퍼센트", "13%"), ("이십일 퍼센트", "21%"), ("팔 퍼센트", "8%"), ("이 퍼센트", "2%"), ("영점 육 초", "0.6초"), ("일점 일 초", "1.1초"), ("영점 오 초", "0.5초"), ("여섯 번쯤", "6번쯤")]
def capt(s):
    for a, b in SUB: s = s.replace(a, b)
    return s
LN = json.load(open(J + "/voice.json"))["lines"]
ez = lambda t: 0 if t <= 0 else 1 if t >= 1 else 1 - (1 - t) ** 3
class S:   # 한 문장: 말이 나오는 때를 글자 비율로 어림
    def __init__(s, n, le, vd, v): s.t = LN[n]; s.le, s.vd, s.L = le, vd, Lay(1080, 1920) if v else Lay(1920, 1080); s.v = v
    def at(s, w, k=0):
        i = s.t.index(w, k); f = lambda q: sum(3 if c in ".?" else 2 if c == "," else 0 if c == " " else 1 for c in q); return s.le + s.vd * f(s.t[:i]) / f(s.t)
@functools.lru_cache(None)
def plate(w, h):   # 밝은 남보라 판 (어둡지 않게)
    g = np.linspace(0, 1, h)[:, None]; a = np.zeros((h, w, 4), np.uint8); c0, c1 = np.array([74, 84, 168]), np.array([44, 50, 118]); a[..., :3] = (c0 + (c1 - c0) * g)[:, None, :].reshape(h, 1, 3); a[..., 3] = 196; m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 30, fill=196); q = Image.fromarray(a, "RGBA"); q.putalpha(m); ImageDraw.Draw(q).rounded_rectangle((2, 2, w - 3, h - 3), 30, outline=(150, 175, 255, 235), width=4); return q
def box(L, w=None, h=None, a=205, o=None, cy=None):
    im = cv(L); w = w or (920 if L.v else 1420); h = h or (640 if L.v else 640); cy = cy or L.cy; x, y = L.cx - w // 2, cy - h // 2; im.alpha_composite(plate(w, h), (x, y)); return im, ImageDraw.Draw(im), x, y, w, h
def T_(d, x, y, s, size, c=WHT, a="mm", sw=6, mw=None, fam=None):
    fam = fam or font; f = fam("Black", size)
    while mw and d.textlength(s, font=f) > mw and size > 24: size -= 2; f = fam("Black", size)
    d.text((x, y), s, font=f, fill=c, anchor=a, stroke_width=sw, stroke_fill=(0, 0, 0))
def bar(d, x, y, w, h, f, c, bg=(24, 28, 66)):
    d.rounded_rectangle((x, y, x + w, y + h), h // 3, fill=bg, outline=(0, 0, 0), width=4)
    if f * w > 8: d.rounded_rectangle((x + 4, y + 4, x + max(12, w * f) - 4, y + h - 4), h // 3, fill=c)
def ic(im, k, x, y, s, a=1.0, on=True, c=GOLD):
    if a <= 0: return
    q = Image.new("RGBA", (s + 40, s + 40), (0, 0, 0, 0)); icon(q, k, s // 2 + 20, s // 2 + 20, s, on, c)
    if a < 1: z = max(8, int((s + 40) * (.6 + .4 * a))); q = q.resize((z, z)); q.putalpha(q.getchannel("A").point(lambda v: int(v * a)))
    im.alpha_composite(q, (int(x - q.width / 2), int(y - q.height / 2)))
def mana(im, d, x, y, w, h, f, lab=None):
    bar(d, x, y, w, h, f, MAN if f > .2 else (235, 70, 70))
    if lab: T_(d, x + w / 2, y + h / 2, lab, int(h * .62), WHT, sw=5)
def clock(d, x, y, r, f, c=GOLD):
    d.ellipse((x - r, y - r, x + r, y + r), fill=(20, 24, 44), outline=(0, 0, 0), width=6); d.pieslice((x - r + 10, y - r + 10, x + r - 10, y + r - 10), -90, -90 + 360 * max(.001, f), fill=c); d.ellipse((x - r * .55, y - r * .55, x + r * .55, y + r * .55), fill=(20, 24, 44))
def ms(t): return f"{int(t) // 60}분 {int(t) % 60:02d}초"
def cnt(v, f): return f"{int(round(v * f)):,}"
# ---------- 장면 ----------
def s1(s, u):
    im, d, x, y, w, h = box(s.L, h=560); k = ez((u - .2) / .5); T_(d, s.L.cx, y + 85, "딜사이클대로 치면", 74); f = max(.04, 1 - max(0, u - .5) / (s.vd * .82)); mana(im, d, x + 60, y + 390, w - 120, 110, f, f"마나 {round(f * 100)}%")
    for i, q in enumerate(("ab", "fb", "ab", "pyro", "ab", "am", "ab")): on = u > .5 + i * .42; ic(im, q, x + w / 2 + (i - 3) * (w - 160) / 7, y + 255, 130 if not s.v else 100, 1 if on else .35, on)
    return im
def s2(s, u):
    im, d, x, y, w, h = box(s.L, h=600); T_(d, s.L.cx, y + 85, "마나로 버틸 수 있는 시간", 74, mw=w - 60); clock(d, x + (w * .2 if not s.v else w / 2), y + (355 if not s.v else 270), 150 if not s.v else 100, (u * .35) % 1, CY); T_(d, x + (w * .62 if not s.v else w / 2), y + (345 if not s.v else 470), "?분 ??초", 200 if not s.v else 150, GOLD, sw=10, fam=serif); return im
def s3(s, u):
    im, d, x, y, w, h = box(s.L, h=600); a, b = s.at("상위와"), s.at("전혀 다른")
    if u < a: T_(d, s.L.cx, y + 230, "계산하다 보니", 110, WHT, sw=9, fam=serif, mw=w - 60); T_(d, s.L.cx, y + 390, "이상한 게 나왔다", 110, GOLD, sw=9, fam=serif, mw=w - 60) if u > a * .5 else None; return im
    for i, (n, c, v) in enumerate((("상위 법사", GRN, 1), ("하위 법사", RED, .81))):
        X = x + w * (.25 + .5 * i)
        if u > a + i * .35: T_(d, X, y + 100, n, 80, c, mw=w * .42); ic(im, "classicon_mage", X, y + 270, 190, ez((u - a - i * .35) / .4), True, c)
    if u > b: k = ez((u - b) / .4); T_(d, s.L.cx, y + 480, "진짜 차이는 ???", int(60 + 60 * k), GOLD, sw=9, fam=serif)
    return im
def s4(s, u):
    im, d, x, y, w, h = box(s.L, h=600); T_(d, s.L.cx, y + 80, "상위 법사 36명 평균 · 보스 하나 · 1분", 62, WHT, mw=w - 70); b = s.at("구천이백"); f = ez((u - b + .5) / 1.1); T_(d, s.L.cx, y + 270, "쓰는 마나", 72, RED)
    if f > 0: T_(d, s.L.cx, y + 430, cnt(9200, f), 210, RED, sw=11)
    return im
SPD = [("ab", 3700, "삼천칠백", PUR), ("fb", 2600, "이천육백", ORG), ("wrath", 1200, "천이백씩", (120, 160, 255)), ("pyro", 1200, "천이백씩", RED), ("blink", 500, "나머지는", CY)]
def rows(s, u, D, tot, head, mx, hc):
    n = len(D); rh = 112 if not s.v else 128; im, d, x, y, w, h = box(s.L, h=130 + rh * n + 30); T_(d, x + 50, y + 72, head, 62, hc, "lm", mw=w * .6); run = 0
    for i, (k, v, wd, c) in enumerate(D):
        f = ez((u - s.at(wd) + .15 - (.35 if k == "pyro" else 0)) / .7); Y = y + 130 + rh * i + rh // 2; run += v * f
        if f <= 0: continue
        ks = k.split("|")
        if len(ks) == 1: ic(im, k, x + 95, Y, rh - 34, f); nm = K[k][0] if k != "blink" else "점멸 등"
        else: nm = ks[1]
        X = x + (165 if len(ks) == 1 else 50); T_(d, X, Y, nm, 54, WHT, "lm", 5, mw=(330 if not s.v else 270)); bx = X + (360 if not s.v else 290); bw = x + w - 262 - bx; bar(d, bx, Y - 34, bw, 68, v / mx * f, c); T_(d, x + w - 40, Y, cnt(v, f), 70, WHT, "rm")
    T_(d, x + w - 40, y + 72, cnt(1, run), 82, hc, "rm"); return im
def s5(s, u): return rows(s, u, SPD, 9200, "1분에 쓰는 마나", 3900, RED)
def drop(d, x, y, c, r=13): d.ellipse((x - r, y - r, x + r, y + r), fill=c); d.polygon(((x - r * .85, y - r * .4), (x, y - r * 2.1), (x + r * .85, y - r * .4)), fill=c)
def tank(d, X, y, w, h, lv, u, inn, out):
    d.rounded_rectangle((X - w / 2, y, X + w / 2, y + h), 30, fill=(24, 28, 48), outline=(210, 215, 230), width=8); L = h * lv
    if L > 26: d.rounded_rectangle((X - w / 2 + 10, y + h - L, X + w / 2 - 10, y + h - 10), 20, fill=MAN)
    for q in range(5):
        p = (u * 1.4 + q / 5) % 1
        if inn: drop(d, X - w * .27 + (q % 2) * 24, y - 90 + p * (90 + h - L), (120, 230, 160))
        if out: drop(d, X + w / 2 + 25 + p * 120, y + h - 40 + p * p * 110, (255, 120, 110))
def s6(s, u):
    im, d, x, y, w, h = box(s.L, h=640); b = s.at("오천백"); on = u > s.at("일 분마다"); X = s.L.cx; tank(d, X, y + 170, 330, 340, .55 + .05 * np.sin(u * 2), u, on, True); T_(d, x + w - 50, y + 480 if not s.v else y + 580, "쓰는 마나 9,200", 64 if not s.v else 52, RED, "rm")
    if u > b - .3: T_(d, x + 50, y + 90, "돌아오는 마나 " + cnt(5100, ez((u - b + .3) / .8)), 78 if not s.v else 66, GRN, "lm")
    return im
def s7(s, u): return rows(s, u, [("_|자연 회복", 2700, "가만히", CY), ("jow", 1500, "성기사가", GOLD), ("_|축복·토템 등", 900, "나머지는", (150, 220, 150))], 5100, "1분에 돌아오는 마나", 2900, GRN)
def s8(s, u):
    im, d, x, y, w, h = box(s.L, h=660); a, b, c, e, g = s.at("구천이백"), s.at("오천백"), s.at("일 분에"), s.at("마나통"), s.at("이 분을"); z = (110 if not s.v else 82); P = [(.17, "9,200", RED, a), (.335, "−", WHT, b), (.49, "5,100", GRN, b), (.655, "=", WHT, c), (.83, "4,100", GOLD, c)]
    for q, t, k, tt in P:
        if u > tt: T_(d, x + w * q, y + 110, t, int(z * (1.25 - .25 * ez((u - tt) / .3))), k, sw=8)
    if u > c: T_(d, s.L.cx, y + 225, "1분마다 4,100씩 줄어든다", 58, GOLD, mw=w - 60)
    if u > e:
        f = 1 - min(1, max(0, (u - e - .5) / 1.6)); mana(im, d, x + 60, y + 330, w - 120, 110, f, f"마나 {int(8000 * f):,}"); T_(d, s.L.cx, y + 550, ms(117 * (1 - f)), 130, RED if f < .05 else WHT, sw=9, fam=serif)
    return im
def s9(s, u):
    im, d, x, y, w, h = box(s.L, h=620); a, b, c = s.at("루비와"), s.at("마나 물약"), s.at("이 분 삼십칠"); t = 117 + 16 * ez((u - a - .2) / .6) + 24 * ez((u - b - .2) / .8); st = u > c; T_(d, s.L.cx, y + 80, "비전 법사의 한계 시간" if u > s.at("이게") else "회복 아이템까지 다 쓰면", 70, GOLD, mw=w - 60)
    for i, (k, tt) in enumerate((("ruby", a), ("manap", b))):
        X = x + w * (.32 + .36 * i); q = ez((u - tt) / .4); ic(im, k, X, y + 230, 150, q)
        if q > 0: T_(d, X, y + 345, K[k][0], 46, WHT, sw=5)
    T_(d, s.L.cx, y + 485, ms(t), 190 if not s.v else 150, RED if st else WHT, sw=11, fam=serif); return im
def s10(s, u):
    im, d, x, y, w, h = box(s.L, h=560); ic(im, "ab", s.L.cx, y + 190, 230, ez(u / .4)); T_(d, s.L.cx, y + 355, "비전 작렬", 72)
    if u > s.at("몇 번"): T_(d, s.L.cx, y + 470, "몇 번 쏴야 할까?", 100, GOLD, sw=9, fam=serif, mw=w - 60)
    return im
def s11(s, u):
    im, d, x, y, w, h = box(s.L, h=680); T_(d, x + 50, y + 70, "비전 작렬 한 발의 마나", 60, WHT, "lm", mw=w * .6); b = s.at("비용은"); tt = [s.at("한 번 쏠"), b + .5, b + 1.1, b + 1.7]; bw = w / 4 - 50
    for i, v in enumerate((182, 364, 546, 728)):
        f = ez((u - tt[i]) / .5)
        if f <= 0: continue
        X = x + 25 + (w - 50) * (i + .5) / 4; H = 370 * v / 728 * f; d.rounded_rectangle((X - bw / 2, y + 580 - H, X + bw / 2, y + 580), 14, fill=(PUR, (205, 105, 230), (235, 95, 170), RED)[i]); T_(d, X, y + 580 - H - 42, str(v), 74 if not s.v else 60); T_(d, X, y + 630, f"{i + 1}번째", 48, GOLD, sw=5)
    f = ez((u - s.at("약 사")) / .4)
    if f > 0: T_(d, x + w - 40, y + (70 if not s.v else 135), "다른 주문 +4%씩", 56, GRN, "rm")
    return im
def vs(s, u, ttl, A, B, mx, ta, tb, fmt="{:,}", ex=None):
    im, d, x, y, w, h = box(s.L, h=560 if not ex else 640); T_(d, s.L.cx, y + 78, ttl, 64, GOLD, mw=w - 60)
    for i, ((n, v, c), t0) in enumerate(((A, ta), (B, tb))):
        f = ez((u - t0) / .8); Y = y + 220 + i * 170; T_(d, x + 45, Y, n, 62, c, "lm", mw=230)
        if f > 0: bx = x + 290; bw = w - 290 - (270 if not s.v else 230); bar(d, bx, Y - 52, bw, 104, v / mx * f, c); T_(d, x + w - 35, Y, fmt.format(int(round(v * f))), 104 if not s.v else 84, WHT, "rm", 8)
    if ex and u > ex[1]: T_(d, s.L.cx, y + 565, ex[0], 82, ex[2], sw=8, mw=w - 60)
    return im
def s12(s, u): return vs(s, u, "18초 동안 디피에스", ("3번", 912, CY), ("4번", 919, PUR), 1000, s.at("구백십이"), s.at("구백십구"), ex=("차이는 딱 7", s.at("딱 칠"), RED))
def scale(s, u, l, r, tl=None):
    im, d, x, y, w, h = box(s.L, h=660); X, Y = s.L.cx, y + 190; ang = (-9 * l + 9.5 * r) * (1 + .12 * np.sin(u * 5) * np.exp(-max(0, u - 1))); a = np.radians(ang); R_ = w * .3; d.polygon(((X, Y), (X - 70, y + 600), (X + 70, y + 600)), fill=(95, 100, 125)); q = []
    for g in (-1, 1): px, py = X + g * R_ * np.cos(a), Y + g * R_ * np.sin(a); q.append((px, py))
    d.line((*q[0], *q[1]), fill=(225, 228, 240), width=18); d.ellipse((X - 26, Y - 26, X + 26, Y + 26), fill=GOLD)
    for px, py in q: d.line((px, py, px, py + 80), fill=(200, 205, 220), width=6); d.rounded_rectangle((px - 170, py + 80, px + 170, py + 96), 8, fill=(200, 205, 220))
    if l > 0: px, py = q[0]; ic(im, "ab", px, py + 175, 110, l); T_(d, px, py + 275, "+970", int(100 * (.7 + .3 * l)), GRN, sw=8)
    if r > 0: px, py = q[1]; ic(im, "wrath", px - 62, py + 175, 100, r); ic(im, "pyro", px + 62, py + 175, 100, r); T_(d, px, py + 275, "−1,000", int(100 * (.7 + .3 * r)), RED, sw=8)
    T_(d, X, y + 65, "네 번째 비전 작렬, 번 딜과 잃은 딜", 58, GOLD, mw=w - 60); return im, d, x, y, w
def s13(s, u): return scale(s, u, ez((u - s.at("네 번째")) / .7), 0)[0]
def s14(s, u):
    im, d, x, y, w = scale(s, u, 1, ez((u - s.at("비전 격노와")) / .7))
    if u > s.at("마나는"): T_(d, s.L.cx, y + 595, "마나는 450 더 썼다", 74, (130, 190, 255), sw=8, mw=w - 60)
    return im
def s15(s, u):
    im, d, x, y, w, h = box(s.L, h=600); a, b, c = s.at("세 번까지"), s.at("금방"), s.at("정신 집중"); op = ez((u - b) / .4); t = "마나가 빠듯한 긴 전투" if u < b else "금방 잡을 보스라면" if u < c else "정신 집중으로 공짜라면"; T_(d, s.L.cx, y + 80, t, 74, GOLD, mw=w - 60); g = (w - 100) / 4; sz = min(210, int(g - 40))
    for i in range(4):
        X = x + 50 + g * (i + .5); on = i < 3 or op > 0; f = ez((u - .2 - i * .2) / .4) if i < 3 else 1; ic(im, "ab", X, y + 270, sz, max(.05, f), on, GOLD if i < 3 else GRN if on else GRY); T_(d, X, y + 430, f"{i + 1}번째", 52, WHT if on else GRY, sw=5)
        if i == 3 and op <= 0 and u > a: d.arc((X - 34, y + 205, X + 34, y + 285), 180, 360, fill=(235, 235, 245), width=14); d.rounded_rectangle((X - 52, y + 250, X + 52, y + 330), 14, fill=RED, outline=(0, 0, 0), width=5)
    if u > c: ic(im, "cc", s.L.cx - 210, y + 525, 90, ez((u - c) / .3)); T_(d, s.L.cx - 140, y + 525, "마나 0으로 발사", 62, GRN, "lm")
    elif u > a: T_(d, s.L.cx, y + 525, "네 번째도 OK" if u > b else "세 번까지만", 70, GRN if u > b else RED)
    return im
PRI = [("pyro", "열기 3중첩이면"), ("fb", "쿨마다"), ("am", "화살 탄막이 뜨면"), ("ab", "셋 다 없으면, 중첩 쌓기"), ("wrath", "되도록 3중첩 뒤에")]
def prio(s, u, tm, ttl="먼저 누를 순서"):
    rh = 118 if not s.v else 138; im, d, x, y, w, h = box(s.L, w=1240 if not s.v else 920, h=120 + rh * 5 + 20); T_(d, s.L.cx, y + 62, ttl, 62, GOLD); cur = max([i for i, t in enumerate(tm) if u > t] or [-1])
    for i, (k, t) in enumerate(PRI):
        f = ez((u - tm[i]) / .35); Y = y + 120 + rh * i + rh // 2
        if f <= 0: T_(d, x + 70, Y, str(i + 1), 60, (110, 115, 130), sw=4); continue
        if i == cur: d.rounded_rectangle((x + 20, Y - rh // 2 + 4, x + w - 20, Y + rh // 2 - 4), 20, fill=(70, 60, 20, 235), outline=GOLD, width=4)
        T_(d, x + 70, Y, str(i + 1), 66, GOLD, sw=5); ic(im, k, x + 170, Y, rh - 32, f); T_(d, x + 250, Y, K[k][0], 58, WHT, "lm", 5); T_(d, x + w - 45, Y, t, 50, GOLD if i == cur else (215, 218, 228), "rm", 5, mw=w - 250 - (290 if not s.v else 250) - 60)
    return im
def s16(s, u): return prio(s, u, [s.at("열기가"), s.at("화염 작렬"), 99, 99, 99])
def s17(s, u): return prio(s, u, [-9, -9, s.at("화살 탄막"), s.at("셋 다"), s.at("비전 격노")])
def s18(s, u):
    im, d, x, y, w, h = box(s.L, h=620); b, c, e = s.at("다 퍼붓고"), s.at("바닥났을"), s.at("보스가"); q = u > c + .7; f = .42 if u < b else max(.03, .42 - .4 * (u - b) / max(.3, c - b + .3)); f = f if not q else .03 + .75 * ez((u - c - .7) / 1.2)
    if u < e:
        T_(d, s.L.cx, y + 80, "미리 쓰지 말고" if u < b else "다 퍼붓고" if not q else "바닥났을 때 환기", 80, GOLD, mw=w - 60); ic(im, "evo", s.L.cx, y + 260, 210, 1, q or u < b)
        if u < b and u > .5: k = 95; d.line((s.L.cx - k, y + 260 - k, s.L.cx + k, y + 260 + k), fill=RED, width=22); d.line((s.L.cx + k, y + 260 - k, s.L.cx - k, y + 260 + k), fill=RED, width=22)
        mana(im, d, x + 60, y + 440, w - 120, 110, f, f"마나 {round(f * 100)}%")
    else:
        g = max(.01, .08 * (1 - (u - e) / 3.4)); T_(d, s.L.cx, y + 100, "보스가 곧 죽는다면", 80, GOLD, mw=w - 60); bar(d, x + 60, y + 220, w - 120, 110, g, RED); T_(d, s.L.cx, y + 275, f"보스 체력 {round(g * 100)}%", 66, sw=5); T_(d, s.L.cx, y + 460, "환기 말고 끝까지!", 110, WHT, sw=9, fam=serif, mw=w - 60)
    return im
def s19(s, u):
    if u < s.at("쉬지"):
        im, d, x, y, w, h = box(s.L, h=560); T_(d, s.L.cx, y + 100, "여기까지는", 80, GOLD); [ic(im, k, x + w * (i + 1) / 6, y + 270, 150, ez((u - .3 - i * .15) / .3)) for i, k in enumerate(("pyro", "fb", "am", "ab", "wrath"))]
        if u > s.at("하위"): T_(d, s.L.cx, y + 460, "하위 법사도 비슷하다", 92, WHT, sw=8, mw=w - 60)
        return im
    return vs(s, u, "비전 작렬 횟수 · 쉬지 않고 친 1분 기준", ("상위", 11, GRN), ("하위", 10, RED), 13, s.at("열한") - .3, s.at("열한") + .4, "{}번", ex=("거의 같다", s.at("열 번") + .5, WHT))
def s20(s, u): return vs(s, u, "그런데 디피에스는", ("상위", 958, GRN), ("하위", 780, RED), 1000, s.at("구백오십팔"), s.at("칠백팔십"))
PC = [("멈춘 시간", 46, RED), ("장비 주문력", 21, ORG), ("치명타", 13, GOLD), ("스킬 횟수", 8, CY), ("중첩 활용", 8, PUR), ("도핑 물약", 2, GRN), ("기타", 2, GRY)]
def split(s, u, tm):
    im, d, x, y, w, h = box(s.L, h=640 if not s.v else 780); T_(d, s.L.cx, y + 72, "디피에스 178 차이, 어디서 왔나", 62, GOLD, mw=w - 60); X = x + 50; W_ = w - 100
    for i, (n, v, c) in enumerate(PC):
        f = ez((u - tm[i]) / .5); ww = W_ * v / 100; hi = i == 0 and f > 0; col = c if f > 0 else (62, 66, 86); d.rectangle((X, y + 140 - (14 if hi else 0), X + ww - 4, y + 290 + (14 if hi else 0)), fill=col, outline=(0, 0, 0), width=3)
        if f <= 0 and v > 5: T_(d, X + ww / 2, y + 215, "?", 70, GRY, sw=4)
        elif f > 0 and v > 5: T_(d, X + ww / 2, y + 215, f"{v}%", 92 if i == 0 else 56 if v > 10 else 34, WHT, sw=5)
        X += ww
        if n == "기타": continue
        g = i if not s.v else i; cx = x + 60 + (g % 3) * (w - 90) / 3 if not s.v else x + 60 + (g % 2) * (w - 90) / 2; cy = y + (400 + (g // 3) * 120 if not s.v else 400 + (g // 2) * 120)
        if f > 0: d.rounded_rectangle((cx, cy - 22, cx + 44, cy + 22), 8, fill=c); T_(d, cx + 58, cy, f"{n} {v}%", 47 if not s.v else 44, WHT if i else RED, "lm", 5)
    return im
def s21(s, u): return split(s, u, [99, 99, 99, s.at("스킬 횟수"), s.at("중첩 활용"), s.at("도핑"), 0])
def s22(s, u): return split(s, u, [99, s.at("장비에서"), s.at("치명타"), -9, -9, -9, -9])
def s23(s, u): return split(s, u, [s.at("사십육"), -9, -9, -9, -9, -9, -9])
def steps(s, u):
    im, d, x, y, w, h = box(s.L, h=640); a, b, c = s.at("움직인"), s.at("상위는"), s.at("하위는"); T_(d, s.L.cx, y + 75, "움직인 횟수와 거리는 똑같다" if u < b - .6 else "한 번 움직일 때 놓친 시간", 66, GOLD, mw=w - 60)
    for i, (n, col, v, t0) in enumerate((("상위", GRN, .6, b), ("하위", RED, 1.1, c))):
        Y = y + 235 + i * 215; T_(d, x + 45, Y, n, 72, col, "lm")
        for j in range(8 if not s.v else 6):
            if u > a + j * .16: X = x + 260 + j * (62 if not s.v else 52); yy = Y + (-18 if j % 2 else 18); d.ellipse((X - 19, yy - 13, X + 13, yy + 13), fill=col); d.ellipse((X + 15, yy - 9, X + 27, yy + 9), fill=col)
        if u > t0: g = min(v, (u - t0) * 1.1); X = x + w - (430 if not s.v else 330); clock(d, X, Y, 78 if not s.v else 56, g / 1.2, col); T_(d, x + w - 35, Y, f"{g:.1f}초", 120 if not s.v else 88, WHT, "rm", 8)
    return im
def s24(s, u): return steps(s, u)
def s25(s, u):
    im, d, x, y, w, h = box(s.L, h=640); a, b = s.at("영점 오" if "영점 오" in s.t else "이 영점"), s.at("딜 차이"); a = min(a, .9) if s.v else .3; T_(d, s.L.cx, y + 72, "움직일 때마다 0.5초씩", 68, GOLD, mw=w - 60); n = 6; g = (w - 100) / n; p = (b - a) / n
    for i in range(n):
        f = ez((u - a - i * p) / .35)
        if f > 0: X = x + 50 + g * (i + .5); Y = y + 200 - 60 * (1 - f); d.rounded_rectangle((X - g / 2 + 8, Y - 48, X + g / 2 - 8, Y + 48), 16, fill=RED, outline=(0, 0, 0), width=4); T_(d, X, Y, "+0.5초", 52 if not s.v else 36, sw=4)
    k = sum(ez((u - a - i * p) / .35) for i in range(n)) / n
    for i, (nm, v, c) in enumerate((("상위", 958, GRN), ("하위", 958 - 178 * k, RED))): Y = y + 365 + i * 145; T_(d, x + 45, Y, nm, 62, c, "lm"); bx = x + 230; bar(d, bx, Y - 46, w - 230 - 250, 92, v / 1000, c); T_(d, x + w - 35, Y, f"{int(v)}", 88, WHT, "rm", 7)
    return im
def run(s, u, a, b, ab=("ab", "pyro")):
    im, d, x, y, w, h = box(s.L, h=640); mv = u < b; p = min(1, max(0, (u - .1) / max(.5, b - .1))); X = x + 110 + (w - 260) * .62 * p; Y = y + 330; T_(d, s.L.cx, y + 75, "움직이는 동안" if mv else "발이 멈추면 곧바로", 74, GOLD if mv else GRN); d.line((x + 60, Y + 85, x + w - 60, Y + 85), fill=(150, 155, 175), width=8)
    for j in range(10):
        q = x + 100 + (w - 260) * .62 * j / 9
        if q < X - 60: d.ellipse((q - 13, Y + 98, q + 13, Y + 114), fill=(200, 205, 220))
    ic(im, "classicon_mage", X, Y + (6 * np.sin(u * 16) if mv else 0), 130, 1, True, CY); f = ez((u - a) / .3)
    if f > 0: ic(im, "fb", X, Y - 145, 100, f if mv else .5); q = (u - a) * 1.6
    if f > 0 and mv: g = min(1, ((u - a) % 1.1) / .55); ex = X + 80 + (x + w - 90 - X - 80) * g; d.ellipse((ex - 26, Y - 26, ex + 26, Y + 26), fill=ORG, outline=(255, 235, 150), width=6)
    T_(d, x + w - 75, Y, "보스", 54, RED)
    if not mv:
        g = min(1, (u - b) / 1.5); bar(d, x + 60, y + 520, w - 120, 84, g, PUR); T_(d, s.L.cx, y + 562, f"{K[ab[0]][0]} 시전 {g * 1.5:.1f}초", 54, sw=5); ic(im, ab[0], x + w * .74, y + 200, 104, ez((u - b) / .3))
        if len(ab) > 1: ic(im, ab[1], x + w * .74 + 130, y + 200, 104, ez((u - s.at("불덩이")) / .3) if "불덩이" in s.t else 0)
    else: T_(d, s.L.cx, y + 562, "즉시 시전: 화염 작렬", 60, ORG)
    return im
def s26(s, u): return run(s, u, s.at("화염 작렬"), s.at("발이 멈추면"))
def s27(s, u):
    im, d, x, y, w, h = box(s.L, h=600); a, b, c = s.at("시전이 긴"), s.at("줄이고"), s.at("점멸은"); T_(d, s.L.cx, y + 72, "움직임이 많을 때", 68, GOLD)
    if u > a: ic(im, "wrath", x + 130, y + 215, 140, ez((u - a) / .3)); g = min(1, (u - a) / 3.5); bar(d, x + 240, y + 165, w - 300, 100, g, (120, 160, 255)); T_(d, x + 240 + (w - 300) / 2, y + 215, "비전 격노 시전 3.5초", 56, sw=5, mw=w - 330)
    if u > b: d.line((x + 75, y + 160, x + 185, y + 270), fill=RED, width=20); d.line((x + 185, y + 160, x + 75, y + 270), fill=RED, width=20)
    if u > c: ic(im, "blink", x + 130, y + 430, 140, ez((u - c) / .3), True, CY); T_(d, x + 240, y + 400, "점멸", 72, WHT, "lm"); T_(d, x + 240, y + 480, "이럴 때 쓰려고 아껴 두기", 56, CY, "lm", mw=w - 290)
    return im
def s28(s, u):
    im, d, x, y, w, h = box(s.L, h=600); b = s.at("얼마나"); f = ez((u - b) / .6); T_(d, s.L.cx, y + 130, "딜사이클", int(120 - 40 * f), WHT if f < .5 else GRY, sw=7, fam=serif)
    if f > 0: T_(d, s.L.cx, y + 250, "보다 중요한 건", 58, GRY, sw=5); T_(d, s.L.cx, y + 420, "움직이면서 넣는 딜", int(70 + 70 * f), GOLD, sw=11, fam=serif, mw=w - 60)
    return im
def s29(s, u):
    im, d, x, y, w, h = box(s.L, h=560); b = s.at("이동하면서도") if "이동하면서도" in s.t else s.at("손을"); T_(d, s.L.cx, y + 185, "손을 멈추지 마세요", int(150 * (1.15 - .15 * ez(u / .4))) if not s.v else 104, GOLD, sw=12, fam=serif, mw=w - 50)
    if u > b: T_(d, s.L.cx, y + 390, "이동하면서도 사이클 안에", 84, WHT, sw=8, mw=w - 60)
    return im
def s30(s, u):
    im, d, x, y, w, h = box(s.L, h=560)
    for i, k in enumerate(("fb", "blink", "am", "ab")): ic(im, k, x + w * (i + 1) / 5, y + 170 + 10 * np.sin(u * 3 + i), 130, ez((u - .2 - i * .2) / .3))
    T_(d, s.L.cx, y + 330, "피할 때 무엇을 누르시나요?", 86, WHT, sw=8, mw=w - 60)
    if u > s.at("댓글로"): R.pill(d, s.L.cx, y + 460, "댓글로 알려 주세요", font("Black", 64), (205, 35, 35))
    return im
def q31(s, u):
    im = cv(s.L); return R.thumb_like(im) if u < 1.0 else R.opencard(s.L, R.CL[6])
def q32(s, u): return vs(s, u, "비전 작렬 횟수 (1분)", ("상위", 11, GRN), ("하위", 10, RED), 13, .2, s.at("하위 법사"), "{}번", ex=("거의 같다", s.at("거의"), WHT))
def q33(s, u): return s20(s, u)
def q34(s, u): b = s.at("가장 큰"); return split(s, u, [s.at("사십육"), s.at("장비"), b - .6, b - .4, b - .2, s.at("도핑"), b])
def q36(s, u): return s25(s, u)
def q37(s, u):
    c = s.at("점멸은")
    if u < c: return run(s, u, s.at("화염 작렬"), s.at("발이 멈추면"), ("ab",))
    im, d, x, y, w, h = box(s.L, h=520); ic(im, "blink", s.L.cx, y + 220, 240, ez((u - c) / .3), True, CY); T_(d, s.L.cx, y + 420, "점멸은 이럴 때", 96, WHT, sw=8); return im
def q38(s, u):
    b = s.at("움직이면서도")
    if u < b: im, d, x, y, w, h = box(s.L, h=480); T_(d, s.L.cx, y + 160, "딜사이클보다", 110, WHT, sw=9, fam=serif, mw=w - 60); T_(d, s.L.cx, y + 320, "중요한 건", 110, GOLD, sw=9, fam=serif); return im
    return s29(s, u)
def q39(s, u): im = s2(s, u); R.pill(ImageDraw.Draw(im), s.L.cx, s.L.cy + 365, "전체 계산은 채널 영상에", font("Black", 58), (25, 110, 215)); return im
def thumb_like(im):
    d = ImageDraw.Draw(im); X = 510; icon(im, "classicon_mage", X, 430, 210, True, CY); d = ImageDraw.Draw(im); T_(d, X, 660, "비전 작렬 횟수는", 116, WHT, sw=13, mw=960); T_(d, X, 800, "비슷한데", 150, WHT, sw=14); T_(d, X, 985, "왜 딜이 낮지?", 150, GOLD, sw=15, mw=960); R.pill(d, X, 1160, "차이는 딱 한 가지", font("Black", 78), (205, 35, 35)); return im
R.thumb_like = thumb_like
LONG = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19, s20, s21, s22, s23, s24, s25, s26, s27, s28, s29, s30]; SHORT = [q31, q32, q33, q34, steps, q36, q37, q38, q39]
def chrome(L):
    im = cv(L)
    if L.v: icon(im, "classicon_mage", 510, 236, 108, True, CY); d = ImageDraw.Draw(im); d.rounded_rectangle((190, 304, 830, 414), 30, fill=(8, 10, 20, 205), outline=CY + (255,), width=5); T_(d, 510, 359, "비전 마법사 편", 74); return im
    a = Image.new("L", (1, L.h), 0); [a.putpixel((0, y), int(max(0, (y - 860) * .4))) for y in range(L.h)]; im.paste((5, 6, 14, 255), (0, 0), a.resize((L.w, L.h))); d = ImageDraw.Draw(im); d.rounded_rectangle((40, 36, 410, 128), 20, fill=(8, 10, 20, 220), outline=CY, width=4); icon(im, "classicon_mage", 90, 82, 60, True, CY); T_(ImageDraw.Draw(im), 134, 82, "비전 마법사", 46, a="lm", sw=0); return im
def plan(v):
    t = 0; o = []
    for i, n in enumerate(range(30, 39) if v else range(30)):
        vf = R.trim(f"{J}/voice/voice_{n + 1:02d}.wav"); q = f"/tmp/rt/v/mg_{n + 1:02d}.wav"
        if vf != q: os.replace(vf, q) if not os.path.exists(q) or os.path.getmtime(q) < os.path.getmtime(f"{J}/voice/voice_{n + 1:02d}.wav") else os.remove(vf)
        vd = R.dur(q); le = .1 if v or i == 0 else .4 if i in (3, 9, 15, 18, 23, 27) else .14; pad = (1.0 if v else 2.6) if n in (29, 38) else .18 if v else .3; k = round((le + vd + pad) * 30); o.append(dict(i=i, n=n, vf=q, vd=vd, le=le, k=k, t=t)); t += k / 30
    return o, t
def bgcmd(L, b, n):
    (f, x, y, w), ss = b; iw, ih = R.r.size(C + f)
    if L.v: ch = min(int(iw * w * 9 / 16 * 1.25), int(ih * .8)) // 2 * 2; cw = int(ch * 9 / 16) // 2 * 2; cx = int(iw * (x + w / 2) - cw / 2)
    else: cw = int(iw * w) // 2 * 2; ch = int(cw * 9 / 16) // 2 * 2; cx = int(iw * x)
    cy = min(int(ih * y), ih - ch); g = R.lift(C + f, ss, n, f"{cw}:{ch}:{cx}:{cy}"); g = min(2.8, g * 1.22)
    return ["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{ss:.2f}", "-t", f"{n / 30 + .4:.3f}", "-i", C + f, "-vf", f"crop={cw}:{ch}:{cx}:{cy},fps=30,tpad=stop_mode=clone:stop_duration=30,scale={L.w // 2}:{L.h // 2}:flags=bicubic,gblur=sigma=0.8,eq=gamma={g:.2f}:saturation={1.12 + (g - 1) * .3:.2f}:contrast={1.03 + (g - 1) * .15:.2f},scale={int(L.w * 1.06) // 2 * 2}:{int(L.h * 1.06) // 2 * 2}:flags=bilinear,crop={L.w}:{L.h}:'{L.w * .06:.0f}*min(t/8,1)':'{L.h * .03:.0f}'", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
def over(a, im):
    q = np.asarray(im); al = q[..., 3:4].astype(np.uint16); return ((a.astype(np.uint16) * (255 - al) + q[..., :3].astype(np.uint16) * al) // 255).astype(np.uint8)
def seg(a):
    v, p, only = a; s = S(p["n"], p["le"], p["vd"], v); L = s.L; fn = (SHORT if v else LONG)[p["i"]]; b = (BGS if v else BG)[p["i"]]; ch = chrome(L)
    if only is not None: raw = subprocess.run(bgcmd(L, (b[0], b[1] + only), 1), capture_output=True).stdout; fr = np.frombuffer(raw, np.uint8).reshape(L.h, L.w, 3); im = Image.new("RGBA", (L.w, L.h), (0, 0, 0, 0)); (v and p["i"] == 0 and only < 1) or im.alpha_composite(ch); im.alpha_composite(fn(s, only)); return Image.fromarray(over(fr, im))
    o = f"{OUT}/{'S' if v else 'L'}{p['i']:02d}.mp4"; r = subprocess.Popen(bgcmd(L, b, p["k"]), stdout=subprocess.PIPE, bufsize=1 << 24); w = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{L.w}x{L.h}", "-r", "30", "-i", "-", *R.ENC, o], stdin=subprocess.PIPE); last = None
    for j in range(p["k"]):
        q = r.stdout.read(L.w * L.h * 3); last = q if len(q) == L.w * L.h * 3 else last; fr = np.frombuffer(last, np.uint8).reshape(L.h, L.w, 3); im = Image.new("RGBA", (L.w, L.h), (0, 0, 0, 0)); u = j / 30
        if not (v and p["i"] == 0 and u < 1): im.alpha_composite(ch)
        g = fn(s, u); f = min(1, (j + 1) / 6)
        if f < 1 and not (v and p["i"] == 0): g.putalpha(g.getchannel("A").point(lambda z: int(z * f)))
        im.alpha_composite(g); w.stdin.write(over(fr, im).tobytes())
    w.stdin.close(); w.wait(); r.kill(); return o
def make(v, out):
    P, t = plan(v); print("길이", round(t, 1)); 
    with ProcessPoolExecutor(2) as ex: segs = list(ex.map(seg, [(v, p, None) for p in P]))
    ev = []
    for p in P: R.subs(ev, capt(LN[p["n"]]), p["t"] + p["le"], p["vd"], v)
    R.finish(Lay(1080, 1920) if v else Lay(1920, 1080), segs, [(p["vf"], p["t"] + p["le"]) for p in P], ev, t, out, "70,&HFFFFFF,&HFFFFFF,&H000000,&H80000000,0,0,0,0,100,100,0,0,1,6,2,8,40,100,1290" if v else "62,&HFFFFFF,&HFFFFFF,&H000000,&H80000000,0,0,0,0,100,100,0,0,1,5,2,2,60,60,52", 12 if v else 0)
def pv(v, sel=None):
    P, t = plan(v); print(round(t, 1), [round(p["vd"], 1) for p in P]); ims = []
    for p in P:
        if sel and p["i"] + 1 not in sel: continue
        for q in (.55, .97): ims.append(seg((v, p, (p["le"] + p["vd"]) * q)).resize((270, 480) if v else (480, 270)))
    c = 6 if v else 4; w, h = ims[0].size; o = Image.new("RGB", (w * c, h * -(-len(ims) // c)))
    for i, m in enumerate(ims): o.paste(m, (i % c * w, i // c * h))
    o.save(f"{OUT}/pv.jpg", quality=88)
if __name__ == "__main__":
    m = sys.argv[1]
    if m == "pv": pv(sys.argv[2] == "short", [int(q) for q in sys.argv[3:]])
    elif m in ("long", "short"): make(m == "short", sys.argv[2])
