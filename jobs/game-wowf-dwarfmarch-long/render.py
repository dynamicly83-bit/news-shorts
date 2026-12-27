#!/usr/bin/env python3
"""드워프 250명 행진 롱폼. 사용: python3 render.py <out.mp4>  (조각은 /tmp/dw/seg, 이어서 만들기 가능)"""
import hashlib, inspect, json, math, os, re, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
J = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, J + "/../game-wowf-eluvitor-long"); import render as r
from render import font, serif, sh, dur, C, GOLD, WHT, ENC, W, H, FPS
T = "/tmp/dw/seg"; os.makedirs(T, exist_ok=True); RED = (255, 80, 70); PINK = (255, 140, 205)
SRC = {"D": ("dm_march.mp4", 0, 0, 1), "D1": ("dm_march.mp4", .28, .12, .55), "D2": ("dm_march.mp4", .2, .25, .62), "D3": ("dm_march.mp4", .1, .1, .8), "DL": ("dm_march.mp4", 0, .2, .62),
 "G": ("G_jxPxyLiO4.mp4", .2, .07, .64), "P": ("p6Qe7zlQPgc.mp4", .1, .0, .74), "PZ": ("p6Qe7zlQPgc.mp4", .22, .08, .56), "E": ("ReoSdugH82I.mp4", .0, .0, .76), "ER": ("ReoSdugH82I.mp4", .24, .0, .68), "ON": ("OqyNpTiYqSw.mp4", .33, .06, .48), "EC": ("ReoSdugH82I.mp4", .17, .12, .55),
 "N": ("B1CIafZpmNM.mp4", .14, .08, .72), "NZ": ("B1CIafZpmNM.mp4", .27, .28, .46), "A": ("AMXWSM_CKyY.f298.mp4", .25, .04, .62), "AC": ("AMXWSM_CKyY.f298.mp4", .25, .1, .56), "W": ("w28SuGXt6aU.mp4", .27, .1, .62), "K": ("3-rCfi11jIM.mp4", .16, .1, .6)}
def ov(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))
def tx(d, x, y, s, f, c=WHT, sw=4, a="mm"): d.text((x, y), s, font=f, fill=c, anchor=a, stroke_width=sw, stroke_fill=(0, 0, 0))
def big(s, sub=None, c=GOLD, y=430, fs=210):
    def f():
        im = ov(); d = ImageDraw.Draw(im); tx(d, 960, y, s, serif("Black", fs), c, 7)
        if sub: tx(d, 960, y + fs * .86, sub, font("Black", 58), WHT, 5)
        return im
    f.key = ("big", s, sub, c, y, fs); return f
def tag(s, c=GOLD):
    def f():
        im = ov(); d = ImageDraw.Draw(im); g = font("Black", 50); w = d.textlength(s, font=g); d.rounded_rectangle((960 - w / 2 - 40, 60, 960 + w / 2 + 40, 152), 18, fill=(10, 12, 24, 215), outline=c, width=3); d.text((960, 105), s, font=g, fill=WHT, anchor="mm"); return im
    f.key = ("tag", s, c); return f
def tip():
    im = ov(); r.TIPS["lion"] = ("사자심장 투구", 4, "dm_ic_lionheart_jpg.jpg", [("사자심장 투구", r.Q[4]), ("아이템 레벨 61", GOLD), ("착용 시 귀속", WHT), ("머리|판금", WHT), ("방어도 565", WHT), ("힘 +18", WHT), ("내구도 100 / 100", WHT), ("요구 레벨 56", WHT), ("착용 효과: 적중률이 2.0%만큼 증가합니다.", r.GRN), ("착용 효과: 치명타 및 극대화율이 2.0%만큼 증가합니다.", r.GRN)])
    t = r.tooltip("lion"); im.alpha_composite(t, (int((W - t.width) / 2) - 60, 90)); return im
tip.key = ("tip",)
# ---------- 움직이는 그림: fn(k 0~1, i 프레임) → RGB 배열 ----------
def bgframe(src, ss, dim=.33, blur=22):
    f, x, y, w = SRC[src]; p = f"/tmp/dw/bg_{src}_{ss}.png"
    if not os.path.exists(p): sh(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-i", C + f, "-frames:v", "1", p])
    i = Image.open(p).convert("RGB"); cw = int(i.width * w); i = i.crop((int(i.width * x), int(i.height * y), int(i.width * x) + cw, int(i.height * y) + int(cw * 9 / 16))).resize((W, H), Image.LANCZOS)
    if blur: i = i.filter(ImageFilter.GaussianBlur(blur))
    return Image.fromarray((np.array(i) * dim).astype(np.uint8))
JOB = [("내 캐릭터", (199, 156, 110)), ("도적", (255, 245, 105)), ("마법사", (105, 204, 240)), ("흑마법사", (148, 130, 201)), ("사냥꾼", (171, 212, 115)), ("주술사", (0, 112, 222))]
def meter(mode):
    st = {}
    def f(k, i):
        if not st: st["b"] = bgframe("EC", 660, .6, 14 if mode != "old" else 26)
        im = st["b"].copy(); d = ImageDraw.Draw(im); e = 1 - (1 - k) ** 2
        if mode == "time":
            a = int(1100 - 780 * e); tx(d, 960, 300, "던전 기록", serif("Black", 90), GOLD); tx(d, 960, 500, f"{a // 60:02d}:{a % 60:02d}", font("Black", 280), WHT, 8); return np.array(im)
        n = 6; x0 = 380; tx(d, 960, 100, "피해량 순위", serif("Black", 84), GOLD)
        for j, (nm, c) in enumerate(JOB):
            v = (1 - j * .11) * (.25 + .75 * e) * (1 + .03 * math.sin(i / 5 + j * 2)); y = 190 + j * 112; fade = 1.0
            if mode == "old": fade = max(0, 1 - k * 1.25 + j * .05 - .05)
            if mode == "off": fade = max(0, 1 - k * 2.2)
            cc = tuple(int(q * .8 * fade) for q in c); d.rounded_rectangle((x0, y, x0 + 1160 * v, y + 92), 10, fill=cc); g = tuple(int(255 * fade) for _ in range(3))
            if fade > .03: tx(d, x0 + 26, y + 46, f"{j + 1}. {nm}", font("Black", 48), g, 3, "lm"); tx(d, x0 + 1140, y + 46, f"{int(1500 * v):,}", font("Black", 48), g, 3, "rm")
        if mode == "off": return (np.array(im) * max(0, 1 - k * 1.8)).astype(np.uint8)
        return np.array(im)
    f.key = ("meter4", mode); return f
def route(mp, pts, a, b, cx, cy, zm, col=(255, 70, 50), curve=0.0, more=()):
    """실제 게임 지도 위로 이동선이 그어진다"""
    st = {}
    def f(k, i):
        if not st:
            m = Image.open(C + mp + ".jpg").convert("RGB"); vw = m.width / zm; vh = vw * 9 / 16; x0 = min(max(cx - vw / 2, 0), m.width - vw); y0 = min(max(cy - vh / 2, 0), m.height - vh); st["im"] = m.crop((x0, y0, x0 + vw, y0 + vh)).resize((W, H), Image.BICUBIC).filter(ImageFilter.UnsharpMask(3, 60)); q = lambda p: ((p[0] - x0) / vw * W, (p[1] - y0) / vh * H); P = [q(p) for p in pts]; L = []
            for (x1, y1), (x2, y2) in zip(P, P[1:]):
                for s in range(60): t = s / 59; L.append((x1 + (x2 - x1) * t - (y2 - y1) * curve * math.sin(math.pi * t), y1 + (y2 - y1) * t + (x2 - x1) * curve * math.sin(math.pi * t)))
            st["L"] = L; st["more"] = [(q(p), s, c) for p, s, c in more]
        im = st["im"].copy(); d = ImageDraw.Draw(im); L = st["L"]; e = min(1, max(0, (k - .08) / .7)); n = max(2, int(len(L) * e))
        if len(pts) > 1: d.line(L[:n], fill=(30, 10, 5), width=20, joint="curve"); d.line(L[:n], fill=col, width=11, joint="curve")
        def pin(p, s, c=(255, 226, 120)):
            if not s: return
            d.ellipse((p[0] - 17, p[1] - 17, p[0] + 17, p[1] + 17), fill=col, outline=WHT, width=5); g = font("Black", 50); w = d.textlength(s, font=g); bx = min(max(p[0] - w / 2 - 20, 20), W - w - 60); by = p[1] - 100 if p[1] > 130 else p[1] + 34; d.rounded_rectangle((bx, by, bx + w + 40, by + 70), 14, fill=(12, 10, 8)); d.text((bx + 20, by + 2), s, font=g, fill=c)
        if len(pts) > 1:
            pin(L[0], a); x, y = L[n - 1]; d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=WHT, outline=col, width=6)
            if e > .9: pin(L[-1], b)
        for p, s, c in st["more"]: pin(p, s, c)
        return np.array(im)
    f.key = ("route5", mp, pts, a, b, cx, cy, zm, col, curve, more); return f
G0 = np.zeros((121, 121), np.float32); yy, xx = np.mgrid[-60:61, -60:61]; G0 = np.exp(-(xx ** 2 + yy ** 2) / 330.) + .9 * np.exp(-(xx ** 2 + yy ** 2) / 22.)
def torches(a, b, hold=0.0):
    """횃불 a개 → b개. 앞줄 다섯 명 뒤로 줄이 길어진다"""
    pos = []
    for n in range(260): row, col = divmod(n, 5); z = 1 + row * .16; pos.append((960 + (col - 2) * 250 / z + 520 * (1 - 1 / z) ** 2 * math.sin(row / 9), 200 + 600 / z, 1.5 / z ** .8))
    def f(k, i):
        e = max(0, (k - hold) / (1 - hold)) if hold < 1 else 0; m = a + (b - a) * (e ** 1.7 if b > a else e ** .6); im = np.zeros((H, W), np.float32)
        for n in range(min(250, int(math.ceil(m)))):
            x, y, s = pos[n]; al = min(1, m - n) if m - n < 1 else 1; al *= .82 + .18 * math.sin(i / 3.3 + n * 1.7); g = cv2.resize(G0, None, fx=s, fy=s) * al * min(1, .45 + s * .5); h, w = g.shape; x0, y0 = int(x - w / 2), int(y - h / 2)
            if x0 < 0 or y0 < 0 or x0 + w > W or y0 + h > H: continue
            im[y0:y0 + h, x0:x0 + w] += g
        o = np.stack([np.clip(im * 255, 0, 255), np.clip(im * 165, 0, 235), np.clip(im * 70, 0, 170)], -1); o += np.array([9, 10, 18], np.float32); return np.clip(o, 0, 255).astype(np.uint8)
    f.key = ("torch4", a, b, hold); return f
def count(a, b, sub="", c=WHT, unit="", src="G", ss=8, fs=330, pw=2.0):
    st = {}
    def f(k, i):
        if not st: st["b"] = bgframe(src, ss, .32, 20) if src else Image.new("RGB", (W, H), (5, 5, 9))
        im = st["b"].copy(); d = ImageDraw.Draw(im); e = 1 - (1 - min(1, k / .75)) ** pw; tx(d, 960, 420, f"{int(round(a + (b - a) * e)):,}{unit}", font("Black", fs), c, 8)
        if sub: tx(d, 960, 670, sub, font("Black", 60), GOLD, 5)
        return np.array(im)
    f.key = ("count2", a, b, sub, c, unit, src, ss, fs, pw); return f
def versus():
    st = {}
    def f(k, i):
        if not st:
            a = np.array(bgframe("D", 12, 1.15, 0)); b = np.array(bgframe("E", 90, .9, 0)); t = np.array([.62, .8, 1.35], np.float32), np.array([1.4, .62, .55], np.float32); o = np.clip(a * t[0], 0, 255); o[:, 960:] = np.clip(b[:, 480:1440] * t[1], 0, 255); st["b"] = Image.fromarray((o * .72).astype(np.uint8))
        im = st["b"].copy(); d = ImageDraw.Draw(im); e = 1 - (1 - min(1, k / .3)) ** 3; d.polygon([(945, 0), (985, 0), (975, H), (935, H)], fill=(235, 205, 120)); tx(d, 480 - 500 * (1 - e), 400, "250", font("Black", 300), WHT, 8); tx(d, 1440 + 500 * (1 - e), 400, "250", font("Black", 300), WHT, 8); tx(d, 480 - 500 * (1 - e), 620, "드워프", serif("Black", 100), (170, 205, 255), 5); tx(d, 1440 + 500 * (1 - e), 620, "호드", serif("Black", 100), (255, 165, 150), 5); return np.array(im)
    f.key = ("vs3",); return f
def clock():
    st = {}
    def f(k, i):
        if not st: st["b"] = bgframe("W", 86, .55, 6)
        im = st["b"].copy(); d = ImageDraw.Draw(im); cx, cy, R = 960, 400, 270; d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(14, 12, 20), outline=(225, 190, 110), width=12); a = 120 * min(1, k / .85); d.pieslice((cx - R + 26, cy - R + 26, cx + R - 26, cy + R - 26), -90, -90 + a, fill=(200, 60, 45))
        for q in range(12): t = math.radians(q * 30); d.line((cx + math.sin(t) * (R - 40), cy - math.cos(t) * (R - 40), cx + math.sin(t) * (R - 16), cy - math.cos(t) * (R - 16)), fill=(225, 190, 110), width=8)
        tx(d, cx, cy + 90, f"{int(round(20 * min(1, k / .85)))}분", font("Black", 130), WHT, 7); return np.array(im)
    f.key = ("clock2",); return f
def rumor():
    st = {}; Q = ["다음은 언더시티래", "언더시티로 온대!", "언더시티를 지켜!", "언더시티 방어 모집"]; X = [(330, 170), (1010, 270), (420, 440), (1080, 560)]
    def f(k, i):
        if not st: st["b"] = bgframe("G", 92, .75, 5)
        im = st["b"].copy(); d = ImageDraw.Draw(im); g = font("Black", 58)
        for j, (s, (x, y)) in enumerate(zip(Q, X)):
            if k > .08 + j * .19: w = d.textlength(s, font=g); d.rounded_rectangle((x, y, x + w + 70, y + 108), 30, fill=(245, 240, 225)); d.polygon([(x + 70, y + 104), (x + 130, y + 104), (x + 60, y + 150)], fill=(245, 240, 225)); d.text((x + 35, y + 12), s, font=g, fill=(60, 20, 20))
        return np.array(im)
    f.key = ("rumor2",); return f
def stamp(s, src, ss, c=RED):
    st = {}
    def f(k, i):
        if not st: st["b"] = bgframe(src, ss, .5, 4); t = Image.new("RGBA", (1300, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(t); d.rounded_rectangle((14, 14, 1286, 406), 30, outline=c + (255,), width=18); d.text((650, 205), s, font=font("Black", 210), fill=c + (255,), anchor="mm"); st["t"] = t.rotate(-9, Image.BICUBIC, expand=True)
        im = st["b"].copy().convert("RGBA"); q = min(1, k / .16)
        if k > .02: z = 1 + 1.3 * (1 - q) ** 2; t = st["t"].resize((int(st["t"].width * z * .8), int(st["t"].height * z * .8)), Image.BILINEAR); x, y = 960 - t.width // 2, 410 - t.height // 2; l, u = max(0, -x), max(0, -y); im.alpha_composite(t.crop((l, u, min(t.width, l + W), min(t.height, u + H))), (max(0, x), max(0, y)))
        return np.array(im.convert("RGB"))
    f.key = ("stamp2", s, src, ss, c); return f
def lagf(src, ss):
    st = {}
    def f(k, i):
        if not st: st["b"] = [np.array(bgframe(src, ss + q * .4, .95, 0)) for q in range(5)]
        a = st["b"][min(4, int(k * 5))].copy(); rng = np.random.default_rng(int(i / 7))
        for _ in range(int(3 + 12 * k)): y = rng.integers(0, H - 60); h = rng.integers(8, 55); a[y:y + h] = np.roll(a[y:y + h], int(rng.integers(-130, 130)), 1)
        im = Image.fromarray(a); d = ImageDraw.Draw(im)
        if k > .45: d.rounded_rectangle((520, 300, 1400, 520), 18, fill=(18, 14, 10), outline=(200, 165, 90), width=5); tx(d, 960, 410, "서버와의 연결이 끊어졌습니다", font("Black", 56), (255, 210, 90), 2)
        return np.array(im)
    f.key = ("lag2", src, ss); return f
def fadeNames():
    st = {}; N = ["전사", "사제", "도적", "마법사", "사냥꾼", "성기사", "드루이드", "주술사"]
    def f(k, i):
        if not st: st["b"] = bgframe("A", 677, .42, 14)
        im = st["b"].copy(); d = ImageDraw.Draw(im); tx(d, 960, 110, "길드원 목록", serif("Black", 84), GOLD)
        for j, s in enumerate(N):
            al = 1 - min(1, max(0, (k - .1 - (j * 5 % 8) * .085) / .16)) * .9; c = tuple(int(q * al) for q in (255, 255, 255)); x = 560 + (j % 2) * 800; y = 250 + j // 2 * 130; d.rounded_rectangle((x - 300, y - 50, x + 300, y + 50), 14, outline=tuple(int(q * al) for q in (200, 165, 90)), width=3); tx(d, x, y, s if al > .15 else "떠남", font("Black", 54), c if al > .15 else (120, 120, 130), 2)
        return np.array(im)
    f.key = ("names2",); return f
# ---------- 장면 ----------
V = lambda s, ss, w=1, o=None, br=1.0, sp=1.0: ("V", s, ss, w, o, br, sp); B = lambda s, ss, o, w=1: ("B", s, ss, w, o, 1.0, 1.0)
F = lambda fn, w=1: ("F", fn, 0, w, None); I = lambda n, cx, cy, zm, w=1, o=None, dz=.06: ("I", n, 0, w, o, cx, cy, zm, dz)
IF, SW, BL, BB, UC = (478, 372), (430, 500), (575, 545), (450, 622), (455, 170); wT, wO, wU, wI = (205, 358), (311, 290), (747, 200), (762, 345)
L = {1: [F(meter("time"))], 2: [F(meter("dps"))], 3: [F(meter("dps2"))], 4: [V("ON", 452, 1, None, 1.2), V("ON", 360, 1, None, 1.2)], 5: [F(meter("off"), .9), V("D2", 4, 1, None, 1.35)], 6: [V("D", 5.5, 1, None, 1.4)], 7: [I("dm_tb_dist", .5, .42, 1.12)],
 8: [V("D3", 9, 1, None, 1.4)], 9: [V("D1", 12, 1, tag("레벨 10도 이 줄에 있습니다"), 1.45)], 10: [B("D", 15, big("41", "드워프들의 평균 레벨"))], 11: [B("E", 90, big("60", "기다리는 호드", RED))], 12: [V("D2", 18, 1, None, 1.4)], 13: [V("D3", 21, 1, None, 1.35)],
 14: [B("N", 30, big("2005년", "작은 노움들의 항의"))], 15: [B("N", 100, big("전사", "직업이 약해졌다", (199, 156, 110)))], 16: [V("NZ", 18, 1, tag("레벨 1 노움"), 1.05)], 17: [F(route("dm_map_1_jpg", ((250, 480), (330, 440), (430, 350), (530, 235)), "출발", "아이언포지", 400, 340, 1.5))],
 18: [F(lagf("N", 60))], 19: [F(stamp("계정 정지", "N", 72))], 20: [V("N", 50, 1), I("dm_if_cine", .4, .45, 1.15)],
 21: [I("dm_kazzak_old", .5, .5, 1.05)], 22: [I("dm_kazzak_hs", .5, .3, 1.0, 1, tag("군주 카자크", RED), .1)], 23: [F(route("dm_map_ek", (BL, (515, 548), SW), "저주받은 땅", "스톰윈드", 500, 520, 2.6))], 24: [V("N", 178, 1), I("dm_kazzak_hs", .5, .27, 1.35, .9)], 25: [I("dm_kazzak_old", .5, .45, 1.3)],
 26: [V("NZ", 208, 1, tag("2010년 · 노움 달리기", PINK))], 27: [F(route("dm_map_ek", ((455, 368), (490, 395), (455, 480), (455, 545), BB), "출발", "무법항", 470, 490, 1.9, (255, 110, 190))), V("N", 462, 1)], 28: [F(count(150, 1000, "함께 달린 사람들", PINK, "명", "N", 250))], 29: [V("N", 186, 1, tag("공식 행사가 된 달리기", PINK))], 30: [V("N", 560, 1)], 31: [V("N", 628, 1)],
 32: [I("dm_if_gate", .45, .5, 1.05)], 33: [F(fadeNames())], 34: [I("dm_if_tcg", .6, .62, 1.0)], 35: [V("A", 1405, 1, None, 1.1)], 36: [B("AC", 146, big("브루노르 왕", "2009년, 클랜을 세운 사람", GOLD, 400, 180))], 37: [V("AC", 146, 1, tag("가입 조건 · 드워프만"))], 38: [V("G", 1, 1, tag("배틀해머 클랜"), 1.15)],
 39: [I("dm_if_kit", .28, .5, 1.0)], 40: [V("G", 5, 1, tag("실제 집결 장면 · 아이언포지"), 1.15)], 41: [F(route("dm_map_w1", (wI, wO), "아이언포지", "오그리마", 520, 330, 1.35, curve=-.16))], 42: [V("D", 23, 1, tag("2026년 12월"), 1.4)], 43: [I("dm_tb_tcg", .5, .42, 1.05), V("W", 86, 1, None, 1.45)], 44: [F(route("dm_map_215_jpg", ((700, 418), (505, 400), (430, 330), (405, 225)), "드워프", "썬더 블러프", 470, 320, 1.5))], 45: [F(versus())],
 46: [B("D", 30, big("접속 끊김", "전투 도중, 드워프의 왕", RED, 400, 190))], 47: [V("D2", 27, 1, None, 1.45)], 48: [V("D3", 33, 1, None, 1.4)], 49: [V("D1", 38, 1, None, 1.2)], 50: [F(lambda k, i: TITLE(k, "영광스러운 죽음"))],
 51: [V("P", 216, 1, None, 1.25)], 52: [V("P", 330, 1, None, 1.25)], 53: [B("P", 430, tip)], 54: [V("P", 772, 1, None, 1.25)], 55: [V("G", 14, 1, None, 1.15)], 56: [F(rumor())], 57: [F(route("dm_map_w1", (wU,), "", "", 720, 250, 1.9, more=((wU, "언더시티", (255, 130, 120)),)))], 58: [F(route("dm_map_w1", (wI, wT), "", "드워프", 500, 310, 1.35, (90, 160, 255), -.14, ((wU, "호드", (255, 130, 120)),)))],
 59: [V("W", 92, .9, None, 1.5), F(clock())], 60: [B("E", 84, big("60레벨 지원군", "20분 뒤", RED, 400, 170))], 61: [V("E", 88, 1, None, .95)], 62: [V("D3", 40, 1, None, 1.35)],
 63: [F(lambda k, i: TITLE(k, "길드원  ?"))], 64: [F(count(0, 967, "2026년 12월, 배틀해머 클랜", GOLD, "명", "G", 8))], 65: [F(count(967, 14, "", WHT, "", None, pw=1.15))], 66: [F(count(5, 5, "", (255, 170, 80), "", None, fs=420))], 67: [F(torches(5, 5))], 68: [I("dm_if_hs", .5, .45, 1.1)], 69: [F(torches(5, 5))], 70: [V("A", 1415, 1, None, 1.1)], 71: [V("A", 1450, 1, None, 1.1)],
 72: [F(torches(5, 60, .1))], 73: [F(torches(60, 250), .8), V("D", 5, 1, None, 1.4)], 74: [V("D3", 6, 1, None, 1.4)], 75: [V("D2", 36, 1, None, 1.4)], 76: [V("P", 250, 1, None, 1.25)], 77: [V("ER", 98, 1)], 78: [F(meter("dps3"))], 79: [F(meter("old"))], 80: [V("P", 800, 1, None, 1.25)],
 81: [V("ER", 6, 1)], 82: [V("E", 57, 1)], 83: [V("D", 9, 1, None, 1.35)]}
def TITLE(k, s):
    a = np.zeros((H, W, 3), np.uint8); im = Image.fromarray(a); d = ImageDraw.Draw(im); q = int(255 * min(1, k / .3)); d.text((960, 430), s, font=serif("Black", 190), fill=(q, int(q * .84), int(q * .5)), anchor="mm"); return np.array(im)
LEAD = {1: .7, 5: .5, 8: .4, 14: .5, 21: .5, 26: .5, 32: .7, 39: .7, 50: .7, 51: .7, 63: .7, 66: .8, 67: .5, 74: .8}; PAD = {5: .7, 7: .9, 13: .6, 20: .7, 25: .7, 31: 1.0, 38: .7, 50: 1.5, 54: .6, 61: .7, 62: .8, 66: 1.3, 71: .7, 73: 1.6, 75: .7, 77: 1.0, 80: .9, 81: .6, 83: 4.0}
DIP = [(5, 7), (50, 50), (65, 71)]
def run(fn, n, out):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", *ENC, out], stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(np.ascontiguousarray(fn(i / max(1, n - 1), i)).tobytes())
    p.stdin.close(); assert p.wait() == 0
def piece(s, n, out):
    if s[0] == "F": return run(s[1], n, out)
    if s[0] == "I":
        m = Image.open(C + s[1] + ".jpg").convert("RGB"); cw = min(m.width, m.height * 16 / 9) / s[7]; ch = cw * 9 / 16; x = min(max(m.width * s[5] - cw / 2, 0), m.width - cw); y = min(max(m.height * s[6] - ch / 2, 0), m.height - ch); im = m.crop((x, y, x + cw, y + ch)).resize((W, H), Image.LANCZOS)
        if cw < 900: im = im.filter(ImageFilter.UnsharpMask(3, 70))
        return r.still(im, n / FPS, out, s[8], s[4]() if s[4] else None)
    png = out[:-4] + ".png"; (s[4]() if s[4] else ov()).save(png); f, x, y, w = SRC[s[1]]; iw, ih = r.size(C + f); cw = int(iw * w) // 2 * 2; ch = int(cw * 9 / 16) // 2 * 2; ch = min(ch, ih); d = n / FPS
    vf = f"crop={cw}:{ch}:{int(iw * x)}:{min(int(ih * y), ih - ch)},scale={W}:{H}:flags=lanczos,fps={FPS}," + ("gblur=sigma=14,eq=brightness=-0.12:saturation=0.9" if s[0] == "B" else f"unsharp=5:5:0.6,eq=gamma={s[5]}")
    sh(["ffmpeg", "-v", "error", "-y", "-ss", str(s[2]), "-t", f"{d + .3:.3f}", "-i", C + f, "-loop", "1", "-framerate", "30", "-t", f"{d + .3:.3f}", "-i", png, "-filter_complex", f"[0:v]{vf},setsar=1,tpad=stop_mode=clone:stop_duration=2[v];[1:v]format=rgba,fade=t=in:st=0.05:d=0.35:alpha=1[o];[v][o]overlay=0:0:format=auto[z]", "-map", "[z]", "-an", "-frames:v", str(n), *ENC, out])
def kk(x): return getattr(x, "key", None) or (inspect.getsource(x) if callable(x) else x)
def main(out):
    lines = json.load(open(J + "/lines.json")); t = 0; segs = []; au = []; ev = []; tl = {}
    for n, l in enumerate(lines, 1):
        v = f"{J}/voice/voice_{n:02d}.wav"; vd = dur(v); le = LEAD.get(n, .15); d = round((le + vd + PAD.get(n, .38)) * FPS) / FPS; sc = L[n]; tw = sum(s[3] for s in sc); left = round(d * FPS)
        for i, s in enumerate(sc):
            k = left if i == len(sc) - 1 else round(d * FPS * s[3] / tw); left -= k; p = f"{T}/{n:02d}_{i}.mp4"; assert k >= 36, (n, i, k); key = hashlib.md5((repr([kk(x) for x in s]) + str(k) + str(SRC.get(s[1]) if isinstance(s[1], str) else "")).encode()).hexdigest()
            if not (os.path.exists(p) and os.path.exists(p + ".k") and open(p + ".k").read() == key): piece(s, k, p); open(p + ".k", "w").write(key); print(n, i, end=" ", flush=True)
            segs.append(p)
        au.append((v, t + le)); u = t + le
        if n not in (50, 66):
            cs = r.chunks(l["text"]); ln = [len(re.sub(r"[\s\\N]", "", c)) + 3 for c in cs]
            for c, q in zip(cs, ln): e = u + (vd + .15) * q / sum(ln); ev.append((u, e, c)); u = e
        tl[n] = (t, d); t += d
    json.dump(tl, open(J + "/timeline.json", "w"))
    ass = "[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\nWrapStyle: 2\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: D,Noto Sans CJK KR Black,64,&HFFFFFF,&HFFFFFF,&H000000,&H80000000,0,0,0,0,100,100,0,0,1,5,2,2,60,60,62,1\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n" + "".join(f"Dialogue: 0,{r.tc(a)},{r.tc(b)},D,,0,0,0,,{c}\n" for a, b, c in ev)
    # 화면 글자는 숫자로
    for a, b in (("이백오십", "250"), ("이백 명", "200명"), ("레벨 십이", "레벨 10이"), ("사십일", "41"), ("육십 레벨", "60레벨"), ("이십 년", "20년"), ("이천오년", "2005년"), ("레벨 일짜리", "레벨 1짜리"), ("이천십년", "2010년"), ("백오십 명", "150명"), ("삼 년", "3년"), ("천 명이 됐", "1,000명이 됐"), ("이천구년", "2009년"), ("십칠 년", "17년"), ("십이월", "12월"), ("이십 분", "20분"), ("구백 명", "900명"), ("이천이십이년", "2022년"), ("일흔을", "70세를"), ("250 명", "250명")): ass = ass.replace(a, b)
    open("/tmp/dw/s.ass", "w").write(ass); open("/tmp/dw/l.txt", "w").write("".join(f"file '{p}'\n" for p in segs)); mix = np.zeros(int((t + .1) * 48000), np.float32)
    for v, s in au: a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-f", "f32le", "-ac", "1", "-ar", "48000", "-"], capture_output=True).stdout, np.float32); i = int(s * 48000); mix[i:i + len(a)] += a
    mix.tofile("/tmp/dw/v.f32"); g = "1"
    for a, b in DIP: x, y = tl[a][0], sum(tl[b]); g += f"-0.45*clip((t-{x:.2f})/1.5,0,1)*clip(({y + 1.5:.2f}-t)/1.5,0,1)"
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "/tmp/dw/l.txt", "-f", "f32le", "-ar", "48000", "-ac", "1", "-i", "/tmp/dw/v.f32", "-i", r.MUS, "-filter_complex", f"[0:v]ass=/tmp/dw/s.ass,fade=t=in:d=0.6,fade=t=out:st={t - 1.8:.2f}:d=1.8[v];[1:a]loudnorm=I=-15:TP=-1.5:LRA=9,aresample=48000[a];[2:a]loudnorm=I=-28:TP=-6:LRA=7,aresample=48000,volume='{g}':eval=frame,afade=t=in:d=1.5,afade=t=out:st={t - 3.2:.2f}:d=3.2[m];[a][m]amix=inputs=2:duration=first:normalize=0[x]", "-map", "[v]", "-map", "[x]", "-t", f"{t:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]); print("\n완성", round(t / 60, 2), "분")
if __name__ == "__main__": main(sys.argv[1])
